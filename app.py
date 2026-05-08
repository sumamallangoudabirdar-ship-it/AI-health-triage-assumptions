from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
import os
import numpy as np
try:
    import tensorflow as tf
    from tensorflow.keras.preprocessing import image
    HAS_AI = True
except ImportError:
    HAS_AI = False
    print("WARNING: TensorFlow not found. Using mock AI for triage.")
from config import Config
from werkzeug.utils import secure_filename
import json

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)
app.config.from_object(Config)

@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'login.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory(app.static_folder, path)

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Load AI Model
model = None
if HAS_AI:
    try:
        model = tf.keras.models.load_model(app.config['MODEL_PATH'])
        print("Model loaded successfully.")
    except Exception as e:
        print(f"Error loading model: {e}. Run train.py first.")

import sqlite3

# Database helper
def get_db_connection():
    # Try MySQL first
    try:
        connection = mysql.connector.connect(
            host=app.config['MYSQL_HOST'],
            user=app.config['MYSQL_USER'],
            password=app.config['MYSQL_PASSWORD'],
            database=app.config['MYSQL_DB']
        )
        return connection, "%s"
    except (Error, Exception) as e:
        print(f"MySQL connection failed, falling back to SQLite: {e}")
        try:
            db_path = os.path.join(os.path.dirname(__file__), '..', 'database', 'triage_db.sqlite')
            connection = sqlite3.connect(db_path, check_same_thread=False)
            connection.row_factory = sqlite3.Row # To match dictionary=True
            return connection, "?"
        except Exception as se:
            print(f"SQLite connection failed: {se}")
            return None, None

# --- API ENDPOINTS ---

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    worker_id = data.get('worker_id')
    password = data.get('password')

    conn, qm = get_db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500
    
    if hasattr(conn, 'cursor'): # MySQL or SQLite
        if isinstance(conn, sqlite3.Connection):
            cursor = conn.cursor()
            cursor.execute(f"SELECT * FROM users WHERE worker_id = {qm} AND password = {qm}", (worker_id, password))
            user = cursor.fetchone()
            if user: user = dict(user)
        else:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(f"SELECT * FROM users WHERE worker_id = {qm} AND password = {qm}", (worker_id, password))
            user = cursor.fetchone()
    
    cursor.close()
    conn.close()

    if user:
        return jsonify({"message": "Login successful", "worker_id": worker_id}), 200
    else:
        return jsonify({"error": "Invalid credentials"}), 401

@app.route('/register', methods=['POST'])
def register():
    data = request.json
    worker_id = data.get('worker_id')
    password = data.get('password')

    if not worker_id or not password:
        return jsonify({"error": "Missing worker ID or password"}), 400

    conn, qm = get_db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500
    
    try:
        cursor = conn.cursor()
        query = f"INSERT INTO users (worker_id, password) VALUES ({qm}, {qm})"
        cursor.execute(query, (worker_id, password))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"message": "Registration successful"}), 201
    except Exception as e:
        if "UNIQUE" in str(e) or "Duplicate" in str(e):
            return jsonify({"error": "Worker ID already exists"}), 400
        return jsonify({"error": str(e)}), 500

@app.route('/patients', methods=['POST'])
def add_patient():
    data = request.json
    name = data.get('name')
    age = data.get('age')
    symptoms = data.get('symptoms')
    urgency = data.get('urgency')

    conn, qm = get_db_connection()
    cursor = conn.cursor()
    query = f"INSERT INTO patients (name, age, symptoms, urgency) VALUES ({qm}, {qm}, {qm}, {qm})"
    cursor.execute(query, (name, age, symptoms, urgency))
    patient_id = cursor.lastrowid
    conn.commit()
    
    cursor.close()
    conn.close()

    return jsonify({"message": "Patient added", "patient_id": patient_id}), 201

@app.route('/patients', methods=['GET'])
def get_patients():
    conn, qm = get_db_connection()
    if isinstance(conn, sqlite3.Connection):
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM patients ORDER BY created_at DESC")
        patients = [dict(row) for row in cursor.fetchall()]
    else:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM patients ORDER BY created_at DESC")
        patients = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(patients)

@app.route('/upload', methods=['POST'])
def upload_image():
    if 'image' not in request.files or 'patient_id' not in request.form:
        return jsonify({"error": "Missing data"}), 400
    
    file = request.files['image']
    patient_id = request.form['patient_id']
    
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    filename = secure_filename(f"p_{patient_id}_{file.filename}")
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)

    # AI Prediction
    if HAS_AI and model:
        img = image.load_img(filepath, target_size=app.config['IMG_SIZE'])
        img_array = image.img_to_array(img)
        img_array = np.expand_dims(img_array, axis=0) / 255.0
        
        predictions = model.predict(img_array)
        class_idx = np.argmax(predictions[0])
        confidence = float(np.max(predictions[0]))
        prediction_label = app.config['CLASSES'][class_idx]
    else:
        # Mock Prediction Logic
        import random
        prediction_label = random.choice(['RED', 'YELLOW', 'GREEN'])
        confidence = round(random.uniform(0.85, 0.99), 2)
        print(f"MOCK AI Prediction: {prediction_label} ({confidence})")

    # Save to DB
    conn, qm = get_db_connection()
    cursor = conn.cursor()
    query = f"INSERT INTO images (patient_id, image_path, prediction, confidence) VALUES ({qm}, {qm}, {qm}, {qm})"
    cursor.execute(query, (patient_id, filename, prediction_label, confidence))
    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({
        "prediction": prediction_label,
        "confidence": confidence,
        "image_url": f"/uploads/{filename}"
    })

@app.route('/results/<patient_id>', methods=['GET'])
def get_results(patient_id):
    conn, qm = get_db_connection()
    
    # Get patient and image data
    sql = f"""
        SELECT p.*, i.image_path, i.prediction, i.confidence 
        FROM patients p 
        LEFT JOIN images i ON p.id = i.patient_id 
        WHERE p.id = {qm}
    """
    
    if isinstance(conn, sqlite3.Connection):
        cursor = conn.cursor()
        cursor.execute(sql, (patient_id,))
        result = cursor.fetchone()
        if result: result = dict(result)
    else:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, (patient_id,))
        result = cursor.fetchone()
    
    cursor.close()
    conn.close()

    if not result:
        return jsonify({"error": "Result not found"}), 404
    
    return jsonify(result)

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    app.run(debug=True, port=5000)

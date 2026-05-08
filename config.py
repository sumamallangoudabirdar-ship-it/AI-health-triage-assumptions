import os

class Config:
    # Flask Settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'super-secret-key'
    UPLOAD_FOLDER = os.path.join(os.getcwd(), 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB limit

    # MySQL Settings
    MYSQL_HOST = 'localhost'
    MYSQL_USER = 'root'
    MYSQL_PASSWORD = '' # Update with your password
    MYSQL_DB = 'triage_db'

    # AI Model Settings
    MODEL_PATH = 'model.h5'
    IMG_SIZE = (224, 224)
    CLASSES = ['GREEN', 'RED', 'YELLOW'] # Sorted alphabetically for Keras

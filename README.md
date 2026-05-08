# AI-Powered Visual Triage System 🛡️🩺

A professional, full-stack medical triage application designed to assist healthcare workers in prioritizing patient care using AI-based visual analysis and automated clinical recommendations.

## 🚀 Key Features

- **Premium UI/UX**: Futuristic Glassmorphism design with a dark mode aesthetic, modern typography (Outfit), and smooth animations.
- **Worker Authentication**: Secure login and registration system for healthcare personnel.
- **Patient Intake**: Streamlined registration of patient data and manual triage assessment.
- **AI Visual Scan**: Real-time neural analysis of diagnostic imagery (X-rays, skin scans, etc.) using a CNN model.
- **Actionable Recommendations**: Automated clinical advice based on AI confidence levels and triage severity (RED, YELLOW, GREEN).
- **Dual Database Support**: Seamlessly works with both **MySQL** (production) and **SQLite** (local/testing).
- **Responsive Design**: Optimized for both desktop clinical stations and mobile tablet use.

## 🛠️ Technology Stack

- **Backend**: Python 3.x, Flask, Flask-CORS
- **Frontend**: Vanilla HTML5, CSS3 (Custom Design System), JavaScript (ES6+)
- **Database**: SQLite (default fallback) / MySQL
- **AI/ML**: TensorFlow/Keras (with mock fallback for environments without TF)
- **Aesthetics**: Glassmorphism, Google Fonts, Custom AI-generated assets

## 📁 Project Structure

```text
├── backend/
│   ├── app.py           # Main Flask server with API & static routing
│   ├── config.py        # Configuration for DB and AI models
│   ├── train.py         # AI model training script
│   └── uploads/         # Directory for uploaded medical scans
├── database/
│   ├── schema.sql       # Original MySQL database schema
│   ├── init_sqlite.py   # Utility to initialize local SQLite DB
│   └── triage_db.sqlite # Local database file
├── frontend/
│   ├── css/style.css    # Premium CSS design system
│   ├── js/main.js       # Frontend logic and API integration
│   ├── assets/          # Realistic medical branding and background assets
│   ├── login.html       # Auth portal (Login/Register)
│   ├── intake.html      # Patient registration form
│   ├── triage.html      # AI upload and scanning interface
│   └── result.html      # Clinical report and analysis dashboard
└── README.md            # You are here!
```

## 🚥 Quick Start

### 1. Prerequisites
- Python 3.8+
- `pip install flask flask-cors mysql-connector-python numpy requests`

### 2. Initialize Database
If you don't have a MySQL server running, the system will automatically use SQLite. Initialize it first:
```bash
python database/init_sqlite.py
```

### 3. Run the Application
Start the backend server (which also serves the frontend):
```bash
python backend/app.py
```

### 4. Access the System
Open your browser and navigate to:
**http://127.0.0.1:5000/**

### 5. Testing Credentials
- **Worker ID**: `worker001`
- **Password**: `password123`

## 🧠 AI Model
The system is designed to load a `model.h5` file. If the file is missing or TensorFlow is not installed, the application automatically switches to a **Mock AI Logic** to allow for full interface testing and workflow demonstration.

## 📄 License
This project is for clinical demonstration and research purposes.

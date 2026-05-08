-- AI-Powered Visual Triage System Database Schema
CREATE DATABASE IF NOT EXISTS triage_db;
USE triage_db;

-- Table for workers/users
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    worker_id VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL
);

-- Table for patient information
CREATE TABLE IF NOT EXISTS patients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    age INT NOT NULL,
    symptoms TEXT,
    urgency ENUM('RED', 'YELLOW', 'GREEN') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table for image triage results
CREATE TABLE IF NOT EXISTS images (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    image_path VARCHAR(255) NOT NULL,
    prediction ENUM('RED', 'YELLOW', 'GREEN') NOT NULL,
    confidence FLOAT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE
);

-- Insert a default worker for testing
-- Password 'password123' (In production, use hashed passwords)
INSERT IGNORE INTO users (worker_id, password) VALUES ('worker001', 'password123');

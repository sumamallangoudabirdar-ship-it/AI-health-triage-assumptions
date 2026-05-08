import sqlite3
import os

DB_PATH = 'triage_db.sqlite'
SCHEMA_PATH = 'schema.sql'

def init_db():
    # Change CWD to the directory of this script to find schema.sql
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    with open(SCHEMA_PATH, 'r') as f:
        sql = f.read()
    
    # Simple conversion from MySQL to SQLite
    sql = sql.replace('INT AUTO_INCREMENT PRIMARY KEY', 'INTEGER PRIMARY KEY AUTOINCREMENT')
    sql = sql.replace('ENUM(\'RED\', \'YELLOW\', \'GREEN\')', 'TEXT')
    sql = sql.replace('INSERT IGNORE', 'INSERT OR IGNORE')
    sql = sql.replace('CREATE DATABASE IF NOT EXISTS triage_db;', '')
    sql = sql.replace('USE triage_db;', '')
    
    # Split by semicolon and execute
    for statement in sql.split(';'):
        if statement.strip():
            cursor.execute(statement)
    
    conn.commit()
    conn.close()
    print(f"SQLite database initialized at {os.path.abspath(DB_PATH)}")

if __name__ == '__main__':
    init_db()

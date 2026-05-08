import mysql.connector
from config import Config

try:
    conn = mysql.connector.connect(
        host=Config.MYSQL_HOST,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        database=Config.MYSQL_DB
    )
    print("Database connection SUCCESSFUL")
    conn.close()
except Exception as e:
    print(f"Database connection FAILED: {e}")

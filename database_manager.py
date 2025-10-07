# In database_manager.py

import sqlite3
import datetime

DB_FILE = "complaints.db"

def init_db():
    """Initializes the database and creates the complaints table if it doesn't exist."""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        # Create table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            complaint_id TEXT NOT NULL,
            timestamp DATETIME NOT NULL,
            sender TEXT,
            subject TEXT,
            assigned_team TEXT,
            priority TEXT,
            extracted_user_id TEXT,
            extracted_order_id TEXT
        )
        ''')
        
        conn.commit()
        conn.close()
        print("Database initialized successfully.")
    except Exception as e:
        print(f"Error initializing database: {e}")

def insert_complaint(data):
    """Inserts a processed complaint record into the database."""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        cursor.execute('''
        INSERT INTO complaints (complaint_id, timestamp, sender, subject, assigned_team, priority, extracted_user_id, extracted_order_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data.get('complaint_id'),
            datetime.datetime.now(),
            data.get('sender'),
            data.get('subject'),
            data.get('assigned_team'),
            data.get('priority'),
            data.get('user_id'),
            data.get('order_id')
        ))
        
        conn.commit()
        conn.close()
        print(f"Successfully saved complaint {data.get('complaint_id')} to the database.")
    except Exception as e:
        print(f"Error inserting complaint into database: {e}")
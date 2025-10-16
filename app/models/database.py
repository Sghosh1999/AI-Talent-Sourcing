import sqlite3
import os
from config import DATABASE_PATH

def init_db():
    """Initialize SQLite database with documents table"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS documents (
            doc_id TEXT PRIMARY KEY,
            filename TEXT NOT NULL,
            upload_time TEXT NOT NULL,
            extraction_status TEXT NOT NULL DEFAULT 'pending',
            resume_summary TEXT
        )
    ''')
    
    conn.commit()
    conn.close()
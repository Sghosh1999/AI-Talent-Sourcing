import sqlite3
import os

def init_db():
    """Initialize SQLite database with documents table"""
    conn = sqlite3.connect('documents.db')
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
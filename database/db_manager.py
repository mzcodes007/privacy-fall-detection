import sqlite3
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_name="fall_incidents.db"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self._initialize_db()

    def _initialize_db(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS incidents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                frame_number INTEGER,
                max_velocity REAL,
                status TEXT
            )
        ''')
        self.conn.commit()

    def log_fall_event(self, frame_number, velocity):
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.cursor.execute('''
            INSERT INTO incidents (timestamp, frame_number, max_velocity, status)
            VALUES (?, ?, ?, ?)
        ''', (timestamp, frame_number, velocity, "CRITICAL FALL"))
        self.conn.commit()

    def close(self):
        self.conn.close()
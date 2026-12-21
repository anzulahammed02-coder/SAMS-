# FILE: utils/activity_logger.py
import sqlite3
from datetime import datetime, timedelta, timezone
import json

from utils.config import db_path as _cfg_db_path

class ActivityLogger:
    def __init__(self, db_path=None):
        self.db_path = str(db_path) if db_path else _cfg_db_path('main')  # audit M5: anchored path
        self._ensure_table_exists()
    
    def _ensure_table_exists(self):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS activity_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    action TEXT NOT NULL,
                    module TEXT NOT NULL,
                    details TEXT,
                    status TEXT DEFAULT 'success',
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error creating activity_logs table: {e}")
    
    def log_activity(self, user_id, action, module, details=None, status='success'):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            details_json = json.dumps(details) if details else None
            cursor.execute('''
                INSERT INTO activity_logs (user_id, action, module, details, status)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, action, module, details_json, status))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error logging activity: {e}")
    
    def get_user_activities(self, user_id, days=30, limit=100):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime('%Y-%m-%d %H:%M:%S')  # UTC, same clock as CURRENT_TIMESTAMP (audit H8)
            cursor.execute('''
                SELECT action, module, details, status, timestamp
                FROM activity_logs
                WHERE user_id = ? AND timestamp > ?
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (user_id, since, limit))
            results = cursor.fetchall()
            conn.close()
            return results
        except Exception as e:
            print(f"Error: {e}")
            return []

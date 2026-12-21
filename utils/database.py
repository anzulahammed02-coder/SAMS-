"""
Database Module for Smart Agriculture System
Handles all database operations, models, and data persistence
"""

import sqlite3
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import hashlib
import uuid
from typing import List, Dict, Any, Optional
import pandas as pd

from utils.config import db_path as _cfg_db_path

class DatabaseManager:
    """Main database manager class"""
    
    def __init__(self, db_path: str = None):
        self.db_path = str(db_path) if db_path else _cfg_db_path("main")   # audit M5
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self.init_database()
    
    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """Initialize database with all required tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Users table: NOT created here any more (audit M4).  The canonical `users` table
            # (user_id, email, role ...) is owned by utils.auth_enhanced.UserAuthManager; creating a
            # second, incompatible schema in the same file is what used to destroy user accounts.
            # The legacy user helpers below (create_user/authenticate_user/get_user/update_user)
            # target the old schema, are not used by any page and are DEPRECATED.
            from utils.auth_enhanced import UserAuthManager
            UserAuthManager(self.db_path)

            # Sensor Data table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sensor_data (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    sensor_type TEXT NOT NULL,
                    sensor_name TEXT,
                    temperature REAL,
                    humidity REAL,
                    soil_moisture REAL,
                    ph_level REAL,
                    nitrogen REAL,
                    phosphorus REAL,
                    potassium REAL,
                    ec_value REAL,
                    reading_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    location TEXT,
                    status TEXT DEFAULT 'normal',
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            ''')
            
            # Crop Records table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS crop_records (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    crop_name TEXT NOT NULL,
                    crop_type TEXT,
                    variety TEXT,
                    sowing_date DATE,
                    expected_harvest DATE,
                    actual_harvest DATE,
                    field_id TEXT,
                    area_size REAL,
                    location TEXT,
                    seed_rate REAL,
                    fertilizer_used TEXT,
                    pesticide_used TEXT,
                    expected_yield REAL,
                    actual_yield REAL,
                    yield_unit TEXT DEFAULT 'kg',
                    status TEXT DEFAULT 'growing',
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            ''')
            
            # Financial Data table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS financial_data (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    transaction_type TEXT NOT NULL,
                    category TEXT,
                    amount REAL NOT NULL,
                    description TEXT,
                    crop_id TEXT,
                    transaction_date DATE DEFAULT CURRENT_DATE,
                    payment_method TEXT,
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id),
                    FOREIGN KEY (crop_id) REFERENCES crop_records(id)
                )
            ''')
            
            # Task Management table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tasks (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    task_title TEXT NOT NULL,
                    task_description TEXT,
                    task_type TEXT,
                    priority TEXT DEFAULT 'medium',
                    status TEXT DEFAULT 'pending',
                    due_date DATE,
                    scheduled_date DATE,
                    category TEXT,
                    crop_id TEXT,
                    field_id TEXT,
                    estimated_hours REAL,
                    actual_hours REAL,
                    assigned_to TEXT,
                    created_by TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    completed_at TIMESTAMP,
                    notes TEXT,
                    FOREIGN KEY (user_id) REFERENCES users(id),
                    FOREIGN KEY (crop_id) REFERENCES crop_records(id)
                )
            ''')
            
            # Activity Logs table (for Admin Dashboard tracking)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS db_activity_logs (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    action TEXT NOT NULL,
                    entity_type TEXT,
                    entity_id TEXT,
                    details TEXT,
                    ip_address TEXT,
                    user_agent TEXT,
                    status TEXT DEFAULT 'success',
                    error_message TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            ''')
            
            # Disease Detection History table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS disease_records (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    crop_id TEXT,
                    disease_name TEXT NOT NULL,
                    severity TEXT,
                    confidence REAL,
                    image_path TEXT,
                    treatment_suggested TEXT,
                    detection_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    treated_date TIMESTAMP,
                    treatment_result TEXT,
                    notes TEXT,
                    FOREIGN KEY (user_id) REFERENCES users(id),
                    FOREIGN KEY (crop_id) REFERENCES crop_records(id)
                )
            ''')
            
            # Weather Data Cache table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS weather_cache (
                    id TEXT PRIMARY KEY,
                    location TEXT NOT NULL,
                    temperature REAL,
                    humidity REAL,
                    wind_speed REAL,
                    weather_condition TEXT,
                    forecast_data TEXT,
                    advisory TEXT,
                    cached_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    expires_at TIMESTAMP,
                    UNIQUE(location, cached_at)
                )
            ''')
            
            # Audit Trail table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS audit_trail (
                    id TEXT PRIMARY KEY,
                    user_id TEXT,
                    action TEXT NOT NULL,
                    entity_type TEXT,
                    entity_id TEXT,
                    before_state TEXT,
                    after_state TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            ''')
            
            # System Settings table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS system_settings (
                    id TEXT PRIMARY KEY,
                    setting_key TEXT UNIQUE NOT NULL,
                    setting_value TEXT,
                    description TEXT,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
            print("✅ Database initialized successfully")
        except Exception as e:
            print(f"❌ Database initialization error: {e}")
            conn.rollback()
        finally:
            conn.close()
    
    # USER MANAGEMENT METHODS
    
    def hash_password(self, password: str) -> str:
        """Hash password with salt"""
        salt = uuid.uuid4().hex
        hashed = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
        return f"{salt}${hashed.hex()}"
    
    def verify_password(self, password: str, hash_value: str) -> bool:
        """Verify password against hash"""
        try:
            salt, hashed = hash_value.split('$')
            new_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
            return new_hash.hex() == hashed
        except Exception:
            return False
    
    def create_user(self, username: str, email: str, password: str, full_name: str = "", **kwargs) -> bool:
        """Create new user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            user_id = str(uuid.uuid4())
            password_hash = self.hash_password(password)
            preferences = json.dumps(kwargs.get('preferences', {'language': 'en', 'theme': 'light'}))
            
            cursor.execute('''
                INSERT INTO users (id, username, email, password_hash, full_name, preferences)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (user_id, username, email, password_hash, full_name, preferences))
            
            conn.commit()
            
            # Log activity
            self.log_activity(user_id, f'User registration', 'user', user_id)
            
            return True
        except sqlite3.IntegrityError as e:
            print(f"❌ User creation error: {e}")
            return False
        finally:
            conn.close()
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict]:
        """Authenticate user and return user data"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
            user = cursor.fetchone()
            
            if user and self.verify_password(password, user['password_hash']):
                # Update last login
                cursor.execute(
                    'UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?',
                    (user['id'],)
                )
                conn.commit()
                
                # Log activity
                self.log_activity(user['id'], 'User login', 'user', user['id'])
                
                return dict(user)
            return None
        finally:
            conn.close()
    
    def get_user(self, user_id: str) -> Optional[Dict]:
        """Get user by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
            user = cursor.fetchone()
            return dict(user) if user else None
        finally:
            conn.close()
    
    def update_user(self, user_id: str, **kwargs) -> bool:
        """Update user information"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            allowed_fields = ['full_name', 'phone', 'farm_name', 'farm_size', 'location', 'country', 'preferences']
            updates = {k: v for k, v in kwargs.items() if k in allowed_fields}
            
            if not updates:
                return False
            
            updates['updated_at'] = datetime.now()
            
            set_clause = ', '.join([f"{k} = ?" for k in updates.keys()])
            query = f"UPDATE users SET {set_clause} WHERE id = ?"
            
            cursor.execute(query, list(updates.values()) + [user_id])
            conn.commit()
            
            self.log_activity(user_id, 'User profile updated', 'user', user_id)
            return True
        finally:
            conn.close()
    
    # SENSOR DATA METHODS
    
    def add_sensor_reading(self, user_id: str, sensor_type: str, sensor_data: Dict) -> bool:
        """Add sensor reading"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            reading_id = str(uuid.uuid4())
            
            cursor.execute('''
                INSERT INTO sensor_data 
                (id, user_id, sensor_type, sensor_name, temperature, humidity, 
                 soil_moisture, ph_level, nitrogen, phosphorus, potassium, ec_value, location, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                reading_id, user_id, sensor_type, 
                sensor_data.get('sensor_name'),
                sensor_data.get('temperature'),
                sensor_data.get('humidity'),
                sensor_data.get('soil_moisture'),
                sensor_data.get('ph_level'),
                sensor_data.get('nitrogen'),
                sensor_data.get('phosphorus'),
                sensor_data.get('potassium'),
                sensor_data.get('ec_value'),
                sensor_data.get('location'),
                sensor_data.get('status', 'normal')
            ))
            
            conn.commit()
            self.log_activity(user_id, f'Added {sensor_type} reading', 'sensor_data', reading_id)
            return True
        except Exception as e:
            print(f"❌ Error adding sensor reading: {e}")
            return False
        finally:
            conn.close()
    
    def get_sensor_readings(self, user_id: str, days: int = 7) -> List[Dict]:
        """Get recent sensor readings"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            cursor.execute('''
                SELECT * FROM sensor_data 
                WHERE user_id = ? AND reading_time >= ?
                ORDER BY reading_time DESC
            ''', (user_id, cutoff_date))
            
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()
    
    # CROP RECORD METHODS
    
    def add_crop_record(self, user_id: str, crop_data: Dict) -> str:
        """Add crop record"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            crop_id = str(uuid.uuid4())
            
            cursor.execute('''
                INSERT INTO crop_records 
                (id, user_id, crop_name, crop_type, variety, sowing_date, 
                 expected_harvest, field_id, area_size, location, status, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                crop_id, user_id, crop_data.get('crop_name'),
                crop_data.get('crop_type'), crop_data.get('variety'),
                crop_data.get('sowing_date'), crop_data.get('expected_harvest'),
                crop_data.get('field_id'), crop_data.get('area_size'),
                crop_data.get('location'), 'growing', crop_data.get('notes')
            ))
            
            conn.commit()
            self.log_activity(user_id, 'Added crop record', 'crop_records', crop_id)
            return crop_id
        except Exception as e:
            print(f"❌ Error adding crop record: {e}")
            return ""
        finally:
            conn.close()
    
    def get_user_crops(self, user_id: str, status: str = None) -> List[Dict]:
        """Get user's crops"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if status:
                cursor.execute(
                    'SELECT * FROM crop_records WHERE user_id = ? AND status = ? ORDER BY sowing_date DESC',
                    (user_id, status)
                )
            else:
                cursor.execute(
                    'SELECT * FROM crop_records WHERE user_id = ? ORDER BY sowing_date DESC',
                    (user_id,)
                )
            
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()
    
    # FINANCIAL DATA METHODS
    
    def add_financial_record(self, user_id: str, financial_data: Dict) -> bool:
        """Add financial transaction"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            record_id = str(uuid.uuid4())
            
            cursor.execute('''
                INSERT INTO financial_data 
                (id, user_id, transaction_type, category, amount, description, crop_id, payment_method, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                record_id, user_id, financial_data.get('transaction_type'),
                financial_data.get('category'), financial_data.get('amount'),
                financial_data.get('description'), financial_data.get('crop_id'),
                financial_data.get('payment_method'), financial_data.get('notes')
            ))
            
            conn.commit()
            self.log_activity(user_id, f"Added {financial_data.get('transaction_type')} record", 'financial_data', record_id)
            return True
        except Exception as e:
            print(f"❌ Error adding financial record: {e}")
            return False
        finally:
            conn.close()
    
    def get_financial_summary(self, user_id: str, period_days: int = 30) -> Dict:
        """Get financial summary"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cutoff_date = (datetime.now() - timedelta(days=period_days)).date()
            
            cursor.execute('''
                SELECT transaction_type, SUM(amount) as total 
                FROM financial_data 
                WHERE user_id = ? AND transaction_date >= ?
                GROUP BY transaction_type
            ''', (user_id, cutoff_date))
            
            results = cursor.fetchall()
            summary = {row['transaction_type']: row['total'] for row in results}
            
            income = summary.get('income', 0)
            expense = summary.get('expense', 0)
            
            return {
                'income': income,
                'expense': expense,
                'profit': income - expense,
                'period_days': period_days
            }
        finally:
            conn.close()
    
    # TASK MANAGEMENT METHODS
    
    def add_task(self, user_id: str, task_data: Dict) -> str:
        """Add new task"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            task_id = str(uuid.uuid4())
            
            cursor.execute('''
                INSERT INTO tasks 
                (id, user_id, task_title, task_description, task_type, priority, 
                 status, due_date, category, crop_id, estimated_hours, created_by, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                task_id, user_id, task_data.get('task_title'),
                task_data.get('task_description'), task_data.get('task_type'),
                task_data.get('priority', 'medium'), task_data.get('status', 'pending'),
                task_data.get('due_date'), task_data.get('category'),
                task_data.get('crop_id'), task_data.get('estimated_hours'),
                task_data.get('created_by', user_id), task_data.get('notes')
            ))
            
            conn.commit()
            self.log_activity(user_id, 'Added task', 'tasks', task_id)
            return task_id
        except Exception as e:
            print(f"❌ Error adding task: {e}")
            return ""
        finally:
            conn.close()
    
    def get_user_tasks(self, user_id: str, status: str = None) -> List[Dict]:
        """Get user's tasks"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if status:
                cursor.execute(
                    'SELECT * FROM tasks WHERE user_id = ? AND status = ? ORDER BY due_date ASC',
                    (user_id, status)
                )
            else:
                cursor.execute(
                    'SELECT * FROM tasks WHERE user_id = ? ORDER BY due_date ASC',
                    (user_id,)
                )
            
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()
    
    def update_task_status(self, task_id: str, status: str) -> bool:
        """Update task status"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            completed_at = datetime.now() if status == 'completed' else None
            
            cursor.execute(
                'UPDATE tasks SET status = ?, updated_at = ?, completed_at = ? WHERE id = ?',
                (status, datetime.now(), completed_at, task_id)
            )
            
            conn.commit()
            return True
        finally:
            conn.close()
    
    # ACTIVITY LOGGING METHODS
    
    def log_activity(self, user_id: str, action: str, entity_type: str = None, 
                    entity_id: str = None, details: str = None) -> bool:
        """Log user activity"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            log_id = str(uuid.uuid4())
            
            cursor.execute('''
                INSERT INTO db_activity_logs 
                (id, user_id, action, entity_type, entity_id, details, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                log_id, user_id, action, entity_type, entity_id, details, 'success'
            ))
            
            conn.commit()
            return True
        except Exception:
            return False
        finally:
            conn.close()
    
    def get_activity_logs(self, user_id: str = None, days: int = 30) -> List[Dict]:
        """Get activity logs"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            if user_id:
                cursor.execute('''
                    SELECT * FROM db_activity_logs 
                    WHERE user_id = ? AND timestamp >= ?
                    ORDER BY timestamp DESC
                ''', (user_id, cutoff_date))
            else:
                cursor.execute('''
                    SELECT * FROM db_activity_logs 
                    WHERE timestamp >= ?
                    ORDER BY timestamp DESC
                ''', (cutoff_date,))
            
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()
    
    # STATISTICS METHODS
    
    def get_user_statistics(self, user_id: str) -> Dict:
        """Get user statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Total crops
            cursor.execute('SELECT COUNT(*) as count FROM crop_records WHERE user_id = ?', (user_id,))
            total_crops = cursor.fetchone()['count']
            
            # Active tasks
            cursor.execute('SELECT COUNT(*) as count FROM tasks WHERE user_id = ? AND status != ?', 
                          (user_id, 'completed'))
            active_tasks = cursor.fetchone()['count']
            
            # Total sensors
            cursor.execute('SELECT COUNT(DISTINCT sensor_name) as count FROM sensor_data WHERE user_id = ?', 
                          (user_id,))
            total_sensors = cursor.fetchone()['count']
            
            # Recent activity
            cursor.execute('SELECT COUNT(*) as count FROM db_activity_logs WHERE user_id = ? AND timestamp >= ?',
                          (user_id, datetime.now() - timedelta(days=1)))
            recent_activity = cursor.fetchone()['count']
            
            return {
                'total_crops': total_crops,
                'active_tasks': active_tasks,
                'total_sensors': total_sensors,
                'recent_activity': recent_activity
            }
        finally:
            conn.close()
    
    def get_dashboard_statistics(self) -> Dict:
        """Get system-wide dashboard statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Total users
            cursor.execute('SELECT COUNT(*) as count FROM users')
            total_users = cursor.fetchone()['count']
            
            # Active users (logged in last 7 days)
            cutoff = (datetime.now(timezone.utc) - timedelta(days=7)).strftime('%Y-%m-%d %H:%M:%S')  # UTC, same clock as CURRENT_TIMESTAMP (audit H8)
            cursor.execute('SELECT COUNT(*) as count FROM users WHERE last_login >= ?', (cutoff,))
            active_users = cursor.fetchone()['count']
            
            # Total tasks
            cursor.execute('SELECT COUNT(*) as count FROM tasks')
            total_tasks = cursor.fetchone()['count']
            
            # Pending tasks
            cursor.execute('SELECT COUNT(*) as count FROM tasks WHERE status = ?', ('pending',))
            pending_tasks = cursor.fetchone()['count']
            
            # Total crops
            cursor.execute('SELECT COUNT(*) as count FROM crop_records')
            total_crops = cursor.fetchone()['count']
            
            return {
                'total_users': total_users,
                'active_users': active_users,
                'total_tasks': total_tasks,
                'pending_tasks': pending_tasks,
                'total_crops': total_crops
            }
        finally:
            conn.close()

_db_instance = None


def get_db():
    """Lazily create the shared DatabaseManager (importing this module no longer touches the database)."""
    global _db_instance
    if _db_instance is None:
        _db_instance = DatabaseManager()
    return _db_instance

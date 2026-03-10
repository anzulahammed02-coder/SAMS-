# =============================================================================
# FILE: utils/database_manager.py
# PURPOSE: Complete SQLite database schema for MCA project
# ACADEMIC NOTE: Production-ready schema with proper normalization
# =============================================================================

import sqlite3
import hashlib
import os
from datetime import datetime
from pathlib import Path

class DatabaseManager:
    """
    Centralized database manager for Smart Agriculture Assistant
    
    ACADEMIC NOTES:
    - Uses SQLite for simplicity (industry standard for small-medium apps)
    - Follows 3NF normalization principles
    - Implements proper foreign key constraints
    - Includes audit trails for academic evaluation
    """
    
    def __init__(self, db_path='data/smart_agriculture.db'):
        """Initialize database with complete schema"""
        self.db_path = db_path
        
        # Ensure data directory exists
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Initialize all tables
        self._create_tables()
        self._create_default_admin()
    
    def _create_tables(self):
        """Create all required tables with proper relationships"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # =====================================================================
        # USERS TABLE - Core authentication
        # =====================================================================
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                full_name TEXT,
                role TEXT DEFAULT 'farmer' CHECK(role IN ('admin', 'farmer', 'viewer')),
                phone TEXT,
                location TEXT,
                farm_size REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                is_active BOOLEAN DEFAULT 1,
                preferences TEXT DEFAULT '{}',
                CONSTRAINT username_length CHECK(length(username) >= 3),
                CONSTRAINT email_format CHECK(email LIKE '%@%.%')
            )
        ''')
        
        # =====================================================================
        # ACTIVITY LOGS - User action tracking for admin dashboard
        # =====================================================================
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                action TEXT NOT NULL,
                module TEXT NOT NULL,
                details TEXT,
                status TEXT DEFAULT 'success',
                ip_address TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        
        # =====================================================================
        # CROPS TABLE - Crop management
        # =====================================================================
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS crops (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                crop_name TEXT NOT NULL,
                crop_type TEXT,
                planting_date DATE,
                expected_harvest DATE,
                area_planted REAL,
                status TEXT DEFAULT 'active' CHECK(status IN ('active', 'harvested', 'failed')),
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        
        # =====================================================================
        # SENSOR DATA - IoT sensor readings (simulated for demo)
        # =====================================================================
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sensor_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                sensor_type TEXT NOT NULL,
                value REAL NOT NULL,
                unit TEXT,
                location TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        
        # =====================================================================
        # WEATHER DATA - Cached weather information
        # =====================================================================
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS weather_cache (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                location TEXT NOT NULL,
                temperature REAL,
                humidity REAL,
                precipitation REAL,
                wind_speed REAL,
                conditions TEXT,
                forecast_data TEXT,
                cached_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP
            )
        ''')
        
        # =====================================================================
        # DISEASE DETECTIONS - AI disease detection history
        # =====================================================================
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS disease_detections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                crop_name TEXT,
                disease_name TEXT,
                confidence REAL,
                image_path TEXT,
                recommendations TEXT,
                severity TEXT,
                detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        
        # =====================================================================
        # FINANCIAL RECORDS - Profit/Cost tracking
        # =====================================================================
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS financial_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                record_type TEXT CHECK(record_type IN ('income', 'expense')),
                category TEXT NOT NULL,
                amount REAL NOT NULL,
                description TEXT,
                date DATE NOT NULL,
                crop_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY(crop_id) REFERENCES crops(id) ON DELETE SET NULL
            )
        ''')
        
        # =====================================================================
        # TASKS - Task scheduler data
        # =====================================================================
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                priority TEXT DEFAULT 'medium' CHECK(priority IN ('low', 'medium', 'high')),
                status TEXT DEFAULT 'pending' CHECK(status IN ('pending', 'in_progress', 'completed', 'cancelled')),
                due_date DATE,
                completed_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        
        # =====================================================================
        # NOTIFICATIONS - Alert system
        # =====================================================================
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                message TEXT NOT NULL,
                type TEXT DEFAULT 'info' CHECK(type IN ('info', 'warning', 'error', 'success')),
                is_read BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        
        # =====================================================================
        # CHAT HISTORY - AI assistant conversations
        # =====================================================================
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                message TEXT NOT NULL,
                response TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        
        # =====================================================================
        # INDICES for performance (academic best practice)
        # =====================================================================
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_activity_user ON activity_logs(user_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_crops_user ON crops(user_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_sensor_user ON sensor_data(user_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_tasks_user ON tasks(user_id)')
        
        conn.commit()
        conn.close()
    
    def _create_default_admin(self):
        """
        Create default admin account for first-time setup
        
        ACADEMIC NOTE: In production, this would be done via secure setup wizard
        Default credentials are ONLY for academic demonstration
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check if admin exists
            cursor.execute("SELECT id FROM users WHERE role = 'admin' LIMIT 1")
            if cursor.fetchone() is None:
                # Create default admin
                admin_password = self._hash_password('admin123')
                cursor.execute('''
                    INSERT INTO users (username, email, password_hash, full_name, role)
                    VALUES (?, ?, ?, ?, ?)
                ''', ('admin', 'admin@smartagri.com', admin_password, 'System Administrator', 'admin'))
                
                # Create demo farmer
                farmer_password = self._hash_password('farmer123')
                cursor.execute('''
                    INSERT INTO users (username, email, password_hash, full_name, role, location, farm_size)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', ('demo_farmer', 'farmer@demo.com', farmer_password, 'Demo Farmer', 'farmer', 'Kerala, India', 5.5))
                
                conn.commit()
            
            conn.close()
        except Exception as e:
            print(f"Note: Default users may already exist ({e})")
    
    @staticmethod
    def _hash_password(password):
        """
        Secure password hashing using SHA-256
        
        ACADEMIC NOTE: In production, use bcrypt or Argon2
        SHA-256 used here for simplicity without external dependencies
        """
        return hashlib.sha256(password.encode()).hexdigest()
    
    # =========================================================================
    # USER AUTHENTICATION METHODS
    # =========================================================================
    
    def authenticate_user(self, username, password):
        """
        Authenticate user credentials
        Returns: dict with user info or None
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            password_hash = self._hash_password(password)
            
            cursor.execute('''
                SELECT id, username, email, full_name, role, location, farm_size
                FROM users
                WHERE username = ? AND password_hash = ? AND is_active = 1
            ''', (username, password_hash))
            
            result = cursor.fetchone()
            
            if result:
                # Update last login
                cursor.execute('''
                    UPDATE users SET last_login = ? WHERE id = ?
                ''', (datetime.now(), result[0]))
                conn.commit()
                
                conn.close()
                
                return {
                    'id': result[0],
                    'username': result[1],
                    'email': result[2],
                    'full_name': result[3],
                    'role': result[4],
                    'location': result[5],
                    'farm_size': result[6]
                }
            
            conn.close()
            return None
            
        except Exception as e:
            print(f"Authentication error: {e}")
            return None
    
    def register_user(self, username, email, password, full_name=None, role='farmer'):
        """
        Register new user
        Returns: (success: bool, message: str)
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check if user exists
            cursor.execute('SELECT id FROM users WHERE username = ? OR email = ?', (username, email))
            if cursor.fetchone():
                conn.close()
                return False, "Username or email already exists"
            
            # Insert user
            password_hash = self._hash_password(password)
            cursor.execute('''
                INSERT INTO users (username, email, password_hash, full_name, role)
                VALUES (?, ?, ?, ?, ?)
            ''', (username, email, password_hash, full_name or username, role))
            
            user_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return True, f"User registered successfully with ID: {user_id}"
            
        except Exception as e:
            return False, f"Registration failed: {str(e)}"
    
    # =========================================================================
    # ACTIVITY LOGGING
    # =========================================================================
    
    def log_activity(self, user_id, action, module, details=None, status='success'):
        """Log user activity for audit trail"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO activity_logs (user_id, action, module, details, status)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, action, module, details, status))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Activity logging failed: {e}")
    
    # =========================================================================
    # DATA RETRIEVAL HELPERS
    # =========================================================================
    
    def get_user_stats(self, user_id):
        """Get user statistics for dashboard"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            stats = {}
            
            # Active crops
            cursor.execute("SELECT COUNT(*) FROM crops WHERE user_id = ? AND status = 'active'", (user_id,))
            stats['active_crops'] = cursor.fetchone()[0]
            
            # Total tasks
            cursor.execute("SELECT COUNT(*) FROM tasks WHERE user_id = ? AND status != 'completed'", (user_id,))
            stats['pending_tasks'] = cursor.fetchone()[0]
            
            # Unread notifications
            cursor.execute("SELECT COUNT(*) FROM notifications WHERE user_id = ? AND is_read = 0", (user_id,))
            stats['unread_notifications'] = cursor.fetchone()[0]
            
            conn.close()
            return stats
            
        except Exception as e:
            print(f"Stats retrieval error: {e}")
            return {'active_crops': 0, 'pending_tasks': 0, 'unread_notifications': 0}
    
    def get_recent_activities(self, user_id, limit=10):
        """Get recent user activities"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                SELECT action, module, timestamp
                FROM activity_logs
                WHERE user_id = ?
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (user_id, limit))
            results = cursor.fetchall()
            conn.close()
            return results
        except Exception as e:
            print(f"Activity retrieval error: {e}")
            return []

# =============================================================================
# GLOBAL INSTANCE
# =============================================================================

# Create singleton instance for use across the application
db_manager = DatabaseManager()

# =============================================================================
# USAGE EXAMPLE IN STREAMLIT PAGES:
# 
# from utils.database_manager import db_manager
# 
# # Authentication
# user = db_manager.authenticate_user(username, password)
# if user:
#     st.session_state.user_id = user['id']
#     st.session_state.user_name = user['username']
#     st.session_state.authenticated = True
# 
# # Activity logging
# db_manager.log_activity(user_id, 'page_view', 'weather_dashboard')
# 
# # Get stats
# stats = db_manager.get_user_stats(user_id)
# =============================================================================

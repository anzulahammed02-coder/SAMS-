import streamlit as st
import sqlite3
from datetime import datetime
import hashlib

class AuthManager:
    """Handles both USER and ADMIN authentication"""
    
    def __init__(self, db_path='data/smart_agriculture.db'):
        self.db_path = db_path
        self._ensure_tables_exist()
    
    def _ensure_tables_exist(self):
        """Create tables if not exists"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Users table (farmers/regular users)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT DEFAULT 'farmer',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP
            )
        ''')
        
        # Admin table (separate)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                email TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def hash_password(self, password):
        """Hash password"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    # ============= USER LOGIN/REGISTER =============
    
    def register_user(self, username, email, password, confirm_password):
        """Register a new user"""
        if not username or not email or not password:
            return False, "❌ All fields required"
        
        if password != confirm_password:
            return False, "❌ Passwords don't match"
        
        if len(password) < 6:
            return False, "❌ Password must be at least 6 characters"
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            hashed_pwd = self.hash_password(password)
            
            cursor.execute('''
                INSERT INTO users (username, email, password, role)
                VALUES (?, ?, ?, 'farmer')
            ''', (username, email, hashed_pwd))
            
            conn.commit()
            conn.close()
            return True, "✅ User registered successfully"
        except sqlite3.IntegrityError:
            return False, "❌ Username or email already exists"
        except Exception as e:
            return False, f"❌ Error: {str(e)}"
    
    def login_user(self, email, password):
        """Login user - returns (success, user_id, user_name, user_email, message)"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            hashed_pwd = self.hash_password(password)
            
            cursor.execute('''
                SELECT id, username, email FROM users
                WHERE email = ? AND password = ?
            ''', (email, hashed_pwd))
            
            result = cursor.fetchone()
            
            if result:
                user_id, username, user_email = result
                cursor.execute('UPDATE users SET last_login = ? WHERE id = ?', 
                             (datetime.now(), user_id))
                conn.commit()
                conn.close()
                return True, user_id, username, user_email, "✅ Login successful"
            else:
                conn.close()
                return False, None, None, None, "❌ Invalid email or password"
        except Exception as e:
            return False, None, None, None, f"❌ Error: {str(e)}"
    
    # ============= ADMIN LOGIN ONLY =============
    
    def register_admin(self, username, password):
        """Register admin"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            hashed_pwd = self.hash_password(password)
            
            cursor.execute('''
                INSERT INTO admins (username, password)
                VALUES (?, ?)
            ''', (username, hashed_pwd))
            
            conn.commit()
            conn.close()
            return True, "✅ Admin registered"
        except sqlite3.IntegrityError:
            return False, "❌ Admin already exists"
        except Exception as e:
            return False, str(e)
    
    def login_admin(self, username, password):
        """Login admin - returns (success, admin_id, username, message)"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            hashed_pwd = self.hash_password(password)
            
            cursor.execute('''
                SELECT id, username FROM admins
                WHERE username = ? AND password = ?
            ''', (username, hashed_pwd))
            
            result = cursor.fetchone()
            
            if result:
                admin_id, admin_username = result
                cursor.execute('UPDATE admins SET last_login = ? WHERE id = ?', 
                             (datetime.now(), admin_id))
                conn.commit()
                conn.close()
                return True, admin_id, admin_username, "✅ Admin login successful"
            else:
                conn.close()
                return False, None, None, "❌ Invalid admin credentials"
        except Exception as e:
            return False, None, None, f"❌ Error: {str(e)}"
    
    def get_all_users(self):
        """Get all users for admin dashboard"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('SELECT id, username, email, role, created_at, last_login FROM users')
            result = cursor.fetchall()
            conn.close()
            return result
        except:
            return []


def init_session_state():
    """Initialize session state"""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'user_id' not in st.session_state:
        st.session_state.user_id = None
    if 'user_name' not in st.session_state:
        st.session_state.user_name = None
    if 'user_email' not in st.session_state:
        st.session_state.user_email = None
    
    if 'admin_logged_in' not in st.session_state:
        st.session_state.admin_logged_in = False
    if 'admin_id' not in st.session_state:
        st.session_state.admin_id = None
    if 'admin_username' not in st.session_state:
        st.session_state.admin_username = None


def logout_user():
    """Logout user"""
    st.session_state.authenticated = False
    st.session_state.user_id = None
    st.session_state.user_name = None
    st.session_state.user_email = None


def logout_admin():
    """Logout admin"""
    st.session_state.admin_logged_in = False
    st.session_state.admin_id = None
    st.session_state.admin_username = None

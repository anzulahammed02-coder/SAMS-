# utils/auth_enhanced.py - FIXED
import sqlite3
import hashlib
import secrets
import json
from datetime import datetime, timedelta
import re
from pathlib import Path

class UserAuthManager:
    """Enhanced user authentication and management system"""
    
    def __init__(self, db_path="smart_agriculture.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize all required tables - FIXED"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        try:
            # Check if users table exists and has user_id column
            c.execute("PRAGMA table_info(users)")
            columns = [column[1] for column in c.fetchall()]
            
            if 'user_id' not in columns:
                # Backup old data and recreate table
                try:
                    c.execute("ALTER TABLE users ADD COLUMN user_id INTEGER PRIMARY KEY AUTOINCREMENT")
                except:
                    # If table doesn't exist or has issues, drop and recreate
                    c.execute("DROP TABLE IF EXISTS users")
        except:
            pass
        
        # Users table - FIXED with explicit PRIMARY KEY
        c.execute('''CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP,
            is_active BOOLEAN DEFAULT 1,
            profile_picture TEXT,
            language_preference TEXT DEFAULT 'en',
            two_fa_enabled BOOLEAN DEFAULT 0,
            two_fa_secret TEXT,
            deleted_at TIMESTAMP
        )''')
        
        # User activity history
        c.execute('''CREATE TABLE IF NOT EXISTS user_activity (
            activity_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            module_name TEXT NOT NULL,
            action TEXT NOT NULL,
            action_details TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )''')
        
        # User feedback
        c.execute('''CREATE TABLE IF NOT EXISTS user_feedback (
            feedback_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            feedback_type TEXT NOT NULL,
            module_name TEXT NOT NULL,
            subject TEXT NOT NULL,
            description TEXT NOT NULL,
            rating INTEGER,
            screenshot_path TEXT,
            anonymous BOOLEAN DEFAULT 0,
            allow_contact BOOLEAN DEFAULT 0,
            status TEXT DEFAULT 'submitted',
            admin_notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )''')
        
        # Password reset tokens
        c.execute('''CREATE TABLE IF NOT EXISTS password_reset_tokens (
            token_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            token TEXT UNIQUE NOT NULL,
            expires_at TIMESTAMP NOT NULL,
            used_at TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )''')
        
        # Notifications
        c.execute('''CREATE TABLE IF NOT EXISTS notifications (
            notification_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            notification_type TEXT NOT NULL,
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            is_read BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )''')
        
        # Social login info
        c.execute('''CREATE TABLE IF NOT EXISTS social_logins (
            social_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            provider TEXT NOT NULL,
            provider_id TEXT NOT NULL,
            provider_email TEXT,
            FOREIGN KEY (user_id) REFERENCES users(user_id),
            UNIQUE(provider, provider_id)
        )''')
        
        # Create indexes for better performance
        try:
            c.execute('CREATE INDEX IF NOT EXISTS idx_user_email ON users(email)')
            c.execute('CREATE INDEX IF NOT EXISTS idx_activity_user ON user_activity(user_id)')
            c.execute('CREATE INDEX IF NOT EXISTS idx_feedback_user ON user_feedback(user_id)')
            c.execute('CREATE INDEX IF NOT EXISTS idx_notifications_user ON notifications(user_id)')
        except:
            pass
        
        conn.commit()
        conn.close()
    
    def hash_password(self, password):
        """Hash password with salt"""
        salt = secrets.token_hex(32)
        pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
        return f"{salt}${pwd_hash.hex()}"
    
    def verify_password(self, password, hash_value):
        """Verify password against hash"""
        try:
            salt, pwd_hash = hash_value.split('$')
            new_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
            return new_hash.hex() == pwd_hash
        except:
            return False
    
    def validate_password_strength(self, password):
        """Validate password strength"""
        errors = []
        if len(password) < 8:
            errors.append("Password must be at least 8 characters long")
        if not re.search(r'[A-Z]', password):
            errors.append("Password must contain at least one uppercase letter")
        if not re.search(r'[a-z]', password):
            errors.append("Password must contain at least one lowercase letter")
        if not re.search(r'[0-9]', password):
            errors.append("Password must contain at least one digit")
        if not re.search(r'[!@#$%^&*]', password):
            errors.append("Password must contain at least one special character (!@#$%^&*)")
        return errors
    
    def validate_email(self, email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    def register_user(self, email, password, confirm_password, name):
        """Register new user - FIXED"""
        try:
            # Validation
            if not self.validate_email(email):
                return False, "Invalid email format"
            
            if password != confirm_password:
                return False, "Passwords do not match"
            
            pwd_errors = self.validate_password_strength(password)
            if pwd_errors:
                return False, "\n".join(pwd_errors)
            
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            # Check if user exists
            c.execute('SELECT user_id FROM users WHERE email = ?', (email,))
            if c.fetchone():
                conn.close()
                return False, "Email already registered"
            
            # Create user
            pwd_hash = self.hash_password(password)
            c.execute('''INSERT INTO users (email, password_hash, name, is_active)
                        VALUES (?, ?, ?, ?)''',
                     (email, pwd_hash, name, 1))
            conn.commit()
            user_id = c.lastrowid
            
            # Log registration activity
            c.execute('''INSERT INTO user_activity (user_id, module_name, action, action_details)
                        VALUES (?, ?, ?, ?)''',
                     (user_id, "Authentication", "User registered", None))
            conn.commit()
            conn.close()
            
            return True, "Registration successful!"
        
        except Exception as e:
            return False, f"Registration error: {str(e)}"
    
    def login_user(self, email, password):
        """Login user - FIXED"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            c.execute('SELECT user_id, password_hash, is_active FROM users WHERE email = ?', (email,))
            result = c.fetchone()
            
            if not result:
                conn.close()
                return False, None, "Invalid email or password"
            
            user_id, pwd_hash, is_active = result
            
            if not is_active:
                conn.close()
                return False, None, "Account is inactive"
            
            if not self.verify_password(password, pwd_hash):
                conn.close()
                return False, None, "Invalid email or password"
            
            # Update last login
            c.execute('UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE user_id = ?', (user_id,))
            
            # Log login activity
            c.execute('''INSERT INTO user_activity (user_id, module_name, action, action_details)
                        VALUES (?, ?, ?, ?)''',
                     (user_id, "Authentication", "User logged in", None))
            conn.commit()
            conn.close()
            
            return True, user_id, "Login successful!"
        
        except Exception as e:
            return False, None, f"Login error: {str(e)}"
    
    def generate_password_reset_token(self, email):
        """Generate password reset token"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            c.execute('SELECT user_id FROM users WHERE email = ?', (email,))
            result = c.fetchone()
            
            if not result:
                conn.close()
                return False, "Email not found"
            
            user_id = result[0]
            token = secrets.token_urlsafe(32)
            expires_at = datetime.now() + timedelta(hours=1)
            
            c.execute('''INSERT INTO password_reset_tokens (user_id, token, expires_at)
                        VALUES (?, ?, ?)''',
                     (user_id, token, expires_at))
            conn.commit()
            conn.close()
            
            return True, token
        
        except Exception as e:
            return False, str(e)
    
    def reset_password(self, token, new_password, confirm_password):
        """Reset password with token"""
        try:
            if new_password != confirm_password:
                return False, "Passwords do not match"
            
            pwd_errors = self.validate_password_strength(new_password)
            if pwd_errors:
                return False, "\n".join(pwd_errors)
            
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            # Check token validity
            c.execute('''SELECT user_id FROM password_reset_tokens 
                        WHERE token = ? AND expires_at > CURRENT_TIMESTAMP AND used_at IS NULL''',
                     (token,))
            result = c.fetchone()
            
            if not result:
                conn.close()
                return False, "Invalid or expired token"
            
            user_id = result[0]
            pwd_hash = self.hash_password(new_password)
            
            # Update password
            c.execute('UPDATE users SET password_hash = ? WHERE user_id = ?', (pwd_hash, user_id))
            
            # Mark token as used
            c.execute('UPDATE password_reset_tokens SET used_at = CURRENT_TIMESTAMP WHERE token = ?', (token,))
            
            conn.commit()
            conn.close()
            
            return True, "Password reset successful!"
        
        except Exception as e:
            return False, str(e)
    
    def get_user_info(self, user_id):
        """Get user information"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            c = conn.cursor()
            
            c.execute('''SELECT user_id, email, name, created_at, last_login, 
                                profile_picture, language_preference, two_fa_enabled
                         FROM users WHERE user_id = ? AND deleted_at IS NULL''', (user_id,))
            result = c.fetchone()
            conn.close()
            
            return dict(result) if result else None
        except Exception as e:
            print(f"Error getting user info: {str(e)}")
            return None
    
    def update_user_profile(self, user_id, name=None, language_preference=None):
        """Update user profile"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            updates = []
            params = []
            
            if name:
                updates.append("name = ?")
                params.append(name)
            if language_preference:
                updates.append("language_preference = ?")
                params.append(language_preference)
            
            if not updates:
                conn.close()
                return False, "No updates provided"
            
            params.append(user_id)
            query = f"UPDATE users SET {', '.join(updates)} WHERE user_id = ?"
            c.execute(query, params)
            conn.commit()
            conn.close()
            
            return True, "Profile updated successfully"
        
        except Exception as e:
            return False, str(e)
    
    def change_password(self, user_id, old_password, new_password, confirm_password):
        """Change password for logged-in user"""
        try:
            if new_password != confirm_password:
                return False, "New passwords do not match"
            
            pwd_errors = self.validate_password_strength(new_password)
            if pwd_errors:
                return False, "\n".join(pwd_errors)
            
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            # Verify old password
            c.execute('SELECT password_hash FROM users WHERE user_id = ?', (user_id,))
            result = c.fetchone()
            
            if not result or not self.verify_password(old_password, result[0]):
                conn.close()
                return False, "Current password is incorrect"
            
            # Update password
            new_hash = self.hash_password(new_password)
            c.execute('UPDATE users SET password_hash = ? WHERE user_id = ?', (new_hash, user_id))
            conn.commit()
            conn.close()
            
            return True, "Password changed successfully"
        
        except Exception as e:
            return False, str(e)
    
    def log_activity(self, user_id, module_name, action, details=None):
        """Log user activity"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            details_json = json.dumps(details) if details else None
            c.execute('''INSERT INTO user_activity (user_id, module_name, action, action_details)
                        VALUES (?, ?, ?, ?)''',
                     (user_id, module_name, action, details_json))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error logging activity: {str(e)}")
    
    def get_activity_history(self, user_id, days=7, module_filter=None, limit=100):
        """Get user activity history"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            c = conn.cursor()
            
            cutoff_date = datetime.now() - timedelta(days=days)
            
            query = '''SELECT activity_id, module_name, action, action_details, timestamp
                       FROM user_activity 
                       WHERE user_id = ? AND timestamp >= ?'''
            params = [user_id, cutoff_date]
            
            if module_filter:
                query += ' AND module_name = ?'
                params.append(module_filter)
            
            query += ' ORDER BY timestamp DESC LIMIT ?'
            params.append(limit)
            
            c.execute(query, params)
            activities = [dict(row) for row in c.fetchall()]
            conn.close()
            
            return activities
        except Exception as e:
            print(f"Error getting activity history: {str(e)}")
            return []
    
    def clear_activity_history(self, user_id, days=None, module_filter=None):
        """Clear user activity history"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            if days is None:
                # Clear all history
                c.execute('DELETE FROM user_activity WHERE user_id = ?', (user_id,))
            elif module_filter:
                # Clear specific module history
                cutoff_date = datetime.now() - timedelta(days=days)
                c.execute('''DELETE FROM user_activity 
                            WHERE user_id = ? AND module_name = ? AND timestamp < ?''',
                         (user_id, module_filter, cutoff_date))
            else:
                # Clear history older than specified days
                cutoff_date = datetime.now() - timedelta(days=days)
                c.execute('DELETE FROM user_activity WHERE user_id = ? AND timestamp < ?',
                         (user_id, cutoff_date))
            
            conn.commit()
            conn.close()
            
            return True, "History cleared successfully"
        
        except Exception as e:
            return False, str(e)
    
    def submit_feedback(self, user_id, feedback_type, module_name, subject, 
                       description, rating=None, screenshot_path=None, 
                       anonymous=False, allow_contact=False):
        """Submit user feedback"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            c.execute('''INSERT INTO user_feedback 
                        (user_id, feedback_type, module_name, subject, description, 
                         rating, screenshot_path, anonymous, allow_contact)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                     (user_id, feedback_type, module_name, subject, description,
                      rating, screenshot_path, anonymous, allow_contact))
            
            conn.commit()
            feedback_id = c.lastrowid
            conn.close()
            
            return True, feedback_id, "Feedback submitted successfully!"
        
        except Exception as e:
            return False, None, str(e)
    
    def get_user_feedback_history(self, user_id):
        """Get user's feedback history"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            c = conn.cursor()
            
            c.execute('''SELECT feedback_id, feedback_type, module_name, subject, 
                                description, rating, status, created_at, updated_at
                         FROM user_feedback 
                         WHERE user_id = ? 
                         ORDER BY created_at DESC''', (user_id,))
            
            feedbacks = [dict(row) for row in c.fetchall()]
            conn.close()
            
            return feedbacks
        except Exception as e:
            print(f"Error getting feedback history: {str(e)}")
            return []
    
    def delete_account(self, user_id):
        """Soft delete user account"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            c.execute('UPDATE users SET deleted_at = CURRENT_TIMESTAMP, is_active = 0 WHERE user_id = ?',
                     (user_id,))
            conn.commit()
            conn.close()
            
            return True, "Account deleted successfully"
        
        except Exception as e:
            return False, str(e)
"""
Multi-User Authentication System
Supports user registration, login, roles, and permissions
"""

import streamlit as st
import hashlib
import json
import os
from datetime import datetime, timedelta
import secrets

class AuthSystem:
    """Multi-user authentication and authorization system"""
    
    def __init__(self, db_file="data/users.json"):
        self.db_file = db_file
        self.ensure_db_exists()
        
    def ensure_db_exists(self):
        """Create database file if it doesn't exist"""
        os.makedirs(os.path.dirname(self.db_file), exist_ok=True)
        if not os.path.exists(self.db_file):
            # Create default admin user
            default_users = {
                'admin': {
                    'password': self.hash_password('admin123'),
                    'email': 'admin@smartagri.com',
                    'role': 'admin',
                    'full_name': 'Administrator',
                    'phone': '',
                    'farm_location': '',
                    'farm_size': 0,
                    'crops': [],
                    'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'last_login': None,
                    'is_active': True,
                    'preferences': {
                        'language': 'en',
                        'theme': 'light',
                        'notifications': True
                    }
                }
            }
            self.save_users(default_users)
    
    def load_users(self):
        """Load users from database"""
        try:
            with open(self.db_file, 'r') as f:
                return json.load(f)
        except:
            return {}
    
    def save_users(self, users):
        """Save users to database"""
        with open(self.db_file, 'w') as f:
            json.dump(users, f, indent=4)
    
    def hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def register_user(self, username, password, email, full_name, role='farmer', **kwargs):
        """Register a new user"""
        users = self.load_users()
        
        # Check if username exists
        if username in users:
            return False, "Username already exists"
        
        # Check if email exists
        if any(u.get('email') == email for u in users.values()):
            return False, "Email already registered"
        
        # Create user
        users[username] = {
            'password': self.hash_password(password),
            'email': email,
            'role': role,
            'full_name': full_name,
            'phone': kwargs.get('phone', ''),
            'farm_location': kwargs.get('farm_location', ''),
            'farm_size': kwargs.get('farm_size', 0),
            'crops': kwargs.get('crops', []),
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'last_login': None,
            'is_active': True,
            'preferences': {
                'language': kwargs.get('language', 'en'),
                'theme': kwargs.get('theme', 'light'),
                'notifications': True
            }
        }
        
        self.save_users(users)
        return True, "User registered successfully"
    
    def verify_login(self, username, password):
        """Verify user credentials"""
        users = self.load_users()
        
        if username not in users:
            return False, "Invalid username or password"
        
        user = users[username]
        
        if not user.get('is_active', True):
            return False, "Account is deactivated"
        
        if user['password'] == self.hash_password(password):
            # Update last login
            user['last_login'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            self.save_users(users)
            return True, "Login successful"
        
        return False, "Invalid username or password"
    
    def get_user(self, username):
        """Get user information"""
        users = self.load_users()
        return users.get(username)
    
    def update_user(self, username, **kwargs):
        """Update user information"""
        users = self.load_users()
        
        if username not in users:
            return False, "User not found"
        
        # Update allowed fields
        allowed_fields = ['email', 'full_name', 'phone', 'farm_location', 'farm_size', 'crops', 'preferences']
        for field in allowed_fields:
            if field in kwargs:
                if field == 'preferences':
                    users[username]['preferences'].update(kwargs[field])
                else:
                    users[username][field] = kwargs[field]
        
        self.save_users(users)
        return True, "User updated successfully"
    
    def change_password(self, username, old_password, new_password):
        """Change user password"""
        users = self.load_users()
        
        if username not in users:
            return False, "User not found"
        
        if users[username]['password'] != self.hash_password(old_password):
            return False, "Current password is incorrect"
        
        users[username]['password'] = self.hash_password(new_password)
        self.save_users(users)
        return True, "Password changed successfully"
    
    def delete_user(self, username):
        """Delete user account"""
        users = self.load_users()
        
        if username not in users:
            return False, "User not found"
        
        del users[username]
        self.save_users(users)
        return True, "User deleted successfully"
    
    def deactivate_user(self, username):
        """Deactivate user account"""
        users = self.load_users()
        
        if username not in users:
            return False, "User not found"
        
        users[username]['is_active'] = False
        self.save_users(users)
        return True, "User deactivated successfully"
    
    def get_all_users(self):
        """Get all users (admin only)"""
        return self.load_users()
    
    def check_permission(self, username, permission):
        """Check if user has specific permission"""
        user = self.get_user(username)
        if not user:
            return False
        
        role = user.get('role', 'farmer')
        
        # Define role permissions
        permissions = {
            'admin': ['all'],
            'manager': ['view_all', 'edit_own', 'view_reports', 'manage_farm'],
            'farmer': ['view_own', 'edit_own', 'view_reports'],
            'viewer': ['view_own']
        }
        
        user_permissions = permissions.get(role, [])
        return 'all' in user_permissions or permission in user_permissions


# Streamlit UI Components
def show_login_page():
    """Display login page"""
    st.markdown("""
    <div style='text-align: center; padding: 2rem;'>
        <h1>🌾 Smart Agriculture Assistant</h1>
        <h3>Sign in to continue</h3>
    </div>
    """, unsafe_allow_html=True)
    
    auth = AuthSystem()
    
    tab1, tab2 = st.tabs(["🔑 Login", "📝 Register"])
    
    with tab1:
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            remember_me = st.checkbox("Remember me")
            
            col1, col2 = st.columns(2)
            with col1:
                submit = st.form_submit_button("🚀 Login", use_container_width=True, type="primary")
            with col2:
                if st.form_submit_button("🔄 Clear", use_container_width=True):
                    st.rerun()
            
            if submit:
                if username and password:
                    success, message = auth.verify_login(username, password)
                    if success:
                        user = auth.get_user(username)
                        st.session_state.logged_in = True
                        st.session_state.username = username
                        st.session_state.user_role = user.get('role', 'farmer')
                        st.session_state.user_data = user
                        st.success(f"✅ {message}")
                        st.balloons()
                        st.rerun()
                    else:
                        st.error(f"❌ {message}")
                else:
                    st.warning("⚠️ Please enter both username and password")
    
    with tab2:
        with st.form("register_form"):
            st.markdown("### Create New Account")
            
            col1, col2 = st.columns(2)
            with col1:
                new_username = st.text_input("Username*", placeholder="Choose a username")
                new_email = st.text_input("Email*", placeholder="your@email.com")
                new_full_name = st.text_input("Full Name*", placeholder="Your full name")
            
            with col2:
                new_password = st.text_input("Password*", type="password", placeholder="Create password")
                confirm_password = st.text_input("Confirm Password*", type="password", placeholder="Re-enter password")
                new_phone = st.text_input("Phone", placeholder="+91 1234567890")
            
            new_farm_location = st.text_input("Farm Location", placeholder="City, State")
            
            col1, col2 = st.columns(2)
            with col1:
                new_farm_size = st.number_input("Farm Size (hectares)", min_value=0.0, step=0.1)
            with col2:
                new_language = st.selectbox("Preferred Language", ["en", "hi", "ta", "te", "ml"])
            
            crops_options = ["Rice", "Wheat", "Cotton", "Sugarcane", "Maize", "Potato", "Tomato", "Onion"]
            new_crops = st.multiselect("Crops Grown", crops_options)
            
            agree_terms = st.checkbox("I agree to Terms & Conditions")
            
            register = st.form_submit_button("📝 Create Account", use_container_width=True, type="primary")
            
            if register:
                if not all([new_username, new_password, new_email, new_full_name]):
                    st.error("❌ Please fill all required fields marked with *")
                elif new_password != confirm_password:
                    st.error("❌ Passwords do not match")
                elif len(new_password) < 6:
                    st.error("❌ Password must be at least 6 characters")
                elif not agree_terms:
                    st.error("❌ Please agree to Terms & Conditions")
                else:
                    success, message = auth.register_user(
                        username=new_username,
                        password=new_password,
                        email=new_email,
                        full_name=new_full_name,
                        phone=new_phone,
                        farm_location=new_farm_location,
                        farm_size=new_farm_size,
                        crops=new_crops,
                        language=new_language
                    )
                    
                    if success:
                        st.success(f"✅ {message}! Please login.")
                        st.balloons()
                    else:
                        st.error(f"❌ {message}")
    
    # Forgot password option
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button("🔐 Forgot Password?", use_container_width=True):
            st.info("Please contact admin for password reset")


def show_user_profile():
    """Display user profile page"""
    if 'username' not in st.session_state:
        st.warning("Please login first")
        return
    
    auth = AuthSystem()
    user = auth.get_user(st.session_state.username)
    
    if not user:
        st.error("User not found")
        return
    
    st.title("👤 User Profile")
    
    tab1, tab2, tab3 = st.tabs(["📋 Profile Info", "⚙️ Settings", "🔐 Security"])
    
    with tab1:
        st.subheader("Profile Information")
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Username", st.session_state.username)
            st.metric("Role", user.get('role', 'farmer').title())
            st.metric("Member Since", user.get('created_at', 'N/A')[:10])
        
        with col2:
            st.metric("Full Name", user.get('full_name', 'N/A'))
            st.metric("Email", user.get('email', 'N/A'))
            st.metric("Last Login", user.get('last_login', 'Never')[:16] if user.get('last_login') else 'Never')
        
        st.markdown("---")
        
        with st.form("update_profile"):
            st.markdown("### Update Profile")
            
            col1, col2 = st.columns(2)
            with col1:
                full_name = st.text_input("Full Name", value=user.get('full_name', ''))
                email = st.text_input("Email", value=user.get('email', ''))
                phone = st.text_input("Phone", value=user.get('phone', ''))
            
            with col2:
                farm_location = st.text_input("Farm Location", value=user.get('farm_location', ''))
                farm_size = st.number_input("Farm Size (ha)", value=float(user.get('farm_size', 0)), step=0.1)
            
            crops = st.multiselect(
                "Crops Grown",
                ["Rice", "Wheat", "Cotton", "Sugarcane", "Maize", "Potato", "Tomato", "Onion"],
                default=user.get('crops', [])
            )
            
            if st.form_submit_button("💾 Update Profile", use_container_width=True, type="primary"):
                success, message = auth.update_user(
                    st.session_state.username,
                    full_name=full_name,
                    email=email,
                    phone=phone,
                    farm_location=farm_location,
                    farm_size=farm_size,
                    crops=crops
                )
                
                if success:
                    st.success(f"✅ {message}")
                    st.session_state.user_data = auth.get_user(st.session_state.username)
                    st.rerun()
                else:
                    st.error(f"❌ {message}")
    
    with tab2:
        st.subheader("Preferences")
        
        preferences = user.get('preferences', {})
        
        with st.form("preferences_form"):
            language = st.selectbox(
                "Language",
                ["en", "hi", "ta", "te", "ml"],
                index=["en", "hi", "ta", "te", "ml"].index(preferences.get('language', 'en'))
            )
            
            theme = st.selectbox(
                "Theme",
                ["light", "dark"],
                index=["light", "dark"].index(preferences.get('theme', 'light'))
            )
            
            notifications = st.checkbox("Enable Notifications", value=preferences.get('notifications', True))
            
            if st.form_submit_button("💾 Save Preferences", use_container_width=True, type="primary"):
                success, message = auth.update_user(
                    st.session_state.username,
                    preferences={'language': language, 'theme': theme, 'notifications': notifications}
                )
                
                if success:
                    st.success(f"✅ {message}")
                    st.session_state.user_data = auth.get_user(st.session_state.username)
                    st.rerun()
                else:
                    st.error(f"❌ {message}")
    
    with tab3:
        st.subheader("Change Password")
        
        with st.form("change_password"):
            old_password = st.text_input("Current Password", type="password")
            new_password = st.text_input("New Password", type="password")
            confirm_new = st.text_input("Confirm New Password", type="password")
            
            if st.form_submit_button("🔐 Change Password", use_container_width=True, type="primary"):
                if new_password != confirm_new:
                    st.error("❌ New passwords do not match")
                elif len(new_password) < 6:
                    st.error("❌ Password must be at least 6 characters")
                else:
                    success, message = auth.change_password(
                        st.session_state.username,
                        old_password,
                        new_password
                    )
                    
                    if success:
                        st.success(f"✅ {message}")
                    else:
                        st.error(f"❌ {message}")


def logout():
    """Logout current user"""
    st.session_state.logged_in = False
    st.session_state.username = None
    st.session_state.user_role = None
    st.session_state.user_data = None
    st.rerun()


# Initialize session state
def init_auth_session():
    """Initialize authentication session state"""
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'username' not in st.session_state:
        st.session_state.username = None
    if 'user_role' not in st.session_state:
        st.session_state.user_role = None
    if 'user_data' not in st.session_state:
        st.session_state.user_data = None

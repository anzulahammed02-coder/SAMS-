# =============================================================================
# FILE: utils/auth_helpers.py
# PURPOSE: Authentication utilities for Streamlit pages
# ACADEMIC NOTE: Session management and secure authentication patterns
# =============================================================================

import streamlit as st
from functools import wraps
import datetime

def init_session_state():
    """
    Initialize all required session state variables
    
    ACADEMIC NOTE: Centralized session state management prevents errors
    and ensures consistency across all pages
    """
    defaults = {
        'authenticated': False,
        'user_id': None,
        'user_name': None,
        'user_email': None,
        'user_role': 'viewer',
        'language': 'en',
        'theme': 'dark',
        'login_attempts': 0,
        'last_activity': None,
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

def require_auth(redirect_page='pages/0_Authentication.py'):
    """
    Decorator to require authentication for a page
    
    Usage:
    ```python
    from utils.auth_helpers import require_auth
    
    @require_auth()
    def main():
        st.write("Protected content")
    
    main()
    ```
    
    ACADEMIC NOTE: Decorator pattern for code reusability
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            init_session_state()
            
            if not st.session_state.get('authenticated', False):
                st.error("🔒 Please login to access this page")
                st.info("👉 Redirecting to login...")
                
                if st.button("Go to Login", use_container_width=True):
                    st.switch_page(redirect_page)
                
                st.stop()
            
            return func(*args, **kwargs)
        return wrapper
    return decorator

def require_role(allowed_roles):
    """
    Decorator to require specific user role
    
    Usage:
    ```python
    from utils.auth_helpers import require_role
    
    @require_role(['admin'])
    def admin_only_function():
        st.write("Admin content")
    ```
    
    ACADEMIC NOTE: Role-Based Access Control (RBAC) implementation
    """
    if isinstance(allowed_roles, str):
        allowed_roles = [allowed_roles]
    
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            init_session_state()
            
            if not st.session_state.get('authenticated', False):
                st.error("🔒 Authentication required")
                st.stop()
            
            user_role = st.session_state.get('user_role', 'viewer')
            
            if user_role not in allowed_roles:
                st.error(f"❌ Access Denied")
                st.warning(f"Required role: {', '.join(allowed_roles)}")
                st.info(f"Your role: {user_role}")
                st.stop()
            
            return func(*args, **kwargs)
        return wrapper
    return decorator

def get_current_user():
    """
    Get current authenticated user info
    
    Returns: dict or None
    """
    init_session_state()
    
    if not st.session_state.get('authenticated', False):
        return None
    
    return {
        'id': st.session_state.get('user_id'),
        'name': st.session_state.get('user_name'),
        'email': st.session_state.get('user_email'),
        'role': st.session_state.get('user_role'),
    }

def login_user(user_data):
    """
    Set session state for logged-in user
    
    Args:
        user_data (dict): User information from database
    """
    st.session_state.authenticated = True
    st.session_state.user_id = user_data.get('id')
    st.session_state.user_name = user_data.get('username') or user_data.get('full_name')
    st.session_state.user_email = user_data.get('email')
    st.session_state.user_role = user_data.get('role', 'farmer')
    st.session_state.login_attempts = 0

def logout_user():
    """Clear session state and logout user"""
    st.session_state.authenticated = False
    st.session_state.user_id = None
    st.session_state.user_name = None
    st.session_state.user_email = None
    st.session_state.user_role = 'viewer'
    st.session_state.login_attempts = 0

def check_session_timeout(timeout_minutes=30):
    """
    Check if user session has timed out
    
    ACADEMIC NOTE: Security best practice to prevent unauthorized access
    from abandoned sessions
    """
    if not st.session_state.get('authenticated', False):
        return
    
    last_activity = st.session_state.get('last_activity')
    
    if last_activity:
        elapsed = datetime.datetime.now() - last_activity
        if elapsed.total_seconds() > (timeout_minutes * 60):
            logout_user()
            st.warning("⏰ Session expired. Please login again.")
            st.stop()
    
    st.session_state.last_activity = datetime.datetime.now()

def validate_password_strength(password):
    """
    Validate password strength
    
    Returns: (is_valid: bool, message: str)
    
    ACADEMIC NOTE: Basic password policy enforcement
    Production systems would use more complex rules
    """
    if len(password) < 6:
        return False, "Password must be at least 6 characters"
    
    if not any(c.isdigit() for c in password):
        return False, "Password must contain at least one number"
    
    if not any(c.isalpha() for c in password):
        return False, "Password must contain at least one letter"
    
    return True, "Password meets requirements"

def sanitize_input(text, max_length=200):
    """
    Basic input sanitization
    
    ACADEMIC NOTE: Prevents SQL injection and XSS attacks
    """
    if not text:
        return ""
    
    # Remove potentially dangerous characters
    dangerous_chars = ['<', '>', '"', "'", '\\', ';', '--']
    sanitized = text
    
    for char in dangerous_chars:
        sanitized = sanitized.replace(char, '')
    
    return sanitized[:max_length].strip()

# =============================================================================
# USAGE EXAMPLE:
# 
# # In any Streamlit page:
# from utils.auth_helpers import require_auth, get_current_user
# 
# @require_auth()
# def main():
#     user = get_current_user()
#     st.write(f"Welcome, {user['name']}!")
# 
# if __name__ == "__main__":
#     main()
# =============================================================================

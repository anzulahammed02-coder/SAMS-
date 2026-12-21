# FILE 1: utils/decorators.py
# =============================================================================
import streamlit as st
from functools import wraps

def require_login(func):
    """Require user to be logged in"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not st.session_state.get('authenticated', False):
            st.error("❌ Please login first")
            st.switch_page('pages/0_Authentication.py')
            st.stop()
        return func(*args, **kwargs)
    return wrapper

def require_role(*allowed_roles):
    """Require user to have specific role"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            user_role = st.session_state.get('user_role', 'viewer')
            if user_role not in allowed_roles:
                st.error(f"❌ Access Denied!\nRequired role: {', '.join(allowed_roles)}\nYour role: {user_role}")
                st.stop()
            return func(*args, **kwargs)
        return wrapper
    return decorator

def require_admin(func):
    """Shorthand for admin-only"""
    return require_role('admin')(func)

# =============================================================================

# FILE 2: config/colors.py
# =============================================================================
DARK_THEME = {
    'bg_primary': '#0f172a',
    'bg_secondary': '#1e293b',
    'bg_tertiary': '#0f4c3a',
    'text_primary': '#f0fdf4',      # Light text (IMPORTANT!)
    'text_secondary': '#cbd5e1',
    'text_tertiary': '#94a3b8',
    'accent_primary': '#22c55e',
    'accent_secondary': '#06b6d4',
    'error': '#ef4444',
    'warning': '#f59e0b',
    'success': '#10b981',
    'info': '#3b82f6',
}

LIGHT_THEME = {
    'bg_primary': '#ffffff',
    'bg_secondary': '#f8fafc',
    'text_primary': '#0f172a',      # Dark text
    'text_secondary': '#475569',
    'accent_primary': '#16a34a',
}

def get_theme_css(theme='dark', language='en'):
    """Generate CSS with proper contrast and RTL support"""
    direction = 'rtl' if language == 'ar' else 'ltr'
    colors = DARK_THEME if theme == 'dark' else LIGHT_THEME
    
    css = f"""
    <style>
        :root {{
            --text-primary: {colors['text_primary']};
            --text-secondary: {colors['text_secondary']};
            --bg-primary: {colors['bg_primary']};
            --bg-secondary: {colors['bg_secondary']};
            --accent: {colors['accent_primary']};
            --error: {colors['error']};
        }}
        
        html, body {{
            direction: {direction};
            text-align: {'right' if direction == 'rtl' else 'left'};
        }}
        
        [data-testid="stAppViewContainer"] {{
            direction: {direction};
            background: linear-gradient(135deg, {colors['bg_primary']} 0%, {colors['bg_secondary']} 100%);
            color: {colors['text_primary']};
        }}
        
        /* Cards - Readable text on dark background */
        .feature-card, .module-card, .stat-box {{
            background: rgba(30, 41, 59, 0.8);
            color: {colors['text_primary']};
            border: 2px solid rgba(34, 197, 94, 0.3);
            border-radius: 15px;
            padding: 20px;
            transition: all 0.3s ease;
        }}
        
        .feature-card:hover, .module-card:hover {{
            transform: translateY(-5px);
            border-color: {colors['accent_primary']};
            cursor: pointer;
        }}
        
        /* Text elements */
        h1, h2, h3, h4, h5, h6 {{
            color: {colors['text_primary']} !important;
        }}
        
        p, span, div {{
            color: {colors['text_primary']};
        }}
        
        .stButton > button {{
            background: linear-gradient(135deg, {colors['accent_primary']}, #16a34a) !important;
            color: white !important;
            border: none !important;
            border-radius: 10px !important;
        }}
        
        .stTextInput > div > div > input,
        .stTextArea > div > div > textarea {{
            background: rgba(15, 23, 42, 0.95) !important;
            color: {colors['text_primary']} !important;
            border: 2px solid rgba(34, 197, 94, 0.5) !important;
        }}
        
        /* RTL adjustments */
        {f'[data-testid="stSidebar"] {{ margin-left: auto; }}' if direction == 'rtl' else ''}
    </style>
    """
    return css

# =============================================================================

# FILE 3: utils/activity_logger.py
# =============================================================================
import sqlite3
from datetime import datetime, timedelta
import json

class ActivityLogger:
    """Log user activities for admin dashboard"""
    
    def __init__(self, db_path='data/smart_agriculture.db'):
        self.db_path = db_path
        self._ensure_table_exists()
    
    def _ensure_table_exists(self):
        """Create activity_logs table if not exists"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL,
                action TEXT NOT NULL,
                module TEXT NOT NULL,
                details TEXT,
                status TEXT DEFAULT 'success',
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        ''')
        conn.commit()
        conn.close()
    
    def log_activity(self, user_id, action, module, details=None, status='success'):
        """Log a user activity"""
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
        """Get user activities"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            since = datetime.now() - timedelta(days=days)
            cursor.execute('''
                SELECT action, module, details, status, timestamp
                FROM activity_logs
                WHERE user_id = ? AND timestamp > ?
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (user_id, since, limit))
            return cursor.fetchall()
        except Exception as e:
            print(f"Error fetching activities: {e}")
            return []
    
    def get_module_usage(self, module, days=30):
        """Get module usage count"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            since = datetime.now() - timedelta(days=days)
            cursor.execute('''
                SELECT COUNT(*) FROM activity_logs
                WHERE module = ? AND timestamp > ?
            ''', (module, since))
            result = cursor.fetchone()
            return result[0] if result else 0
        except Exception as e:
            print(f"Error: {e}")
            return 0
    
    def get_feature_popularity(self, days=30):
        """Get most used features"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            since = datetime.now() - timedelta(days=days)
            cursor.execute('''
                SELECT module, COUNT(*) as count
                FROM activity_logs
                WHERE timestamp > ?
                GROUP BY module
                ORDER BY count DESC
                LIMIT 10
            ''', (since,))
            return cursor.fetchall()
        except Exception as e:
            print(f"Error: {e}")
            return []

# =============================================================================

# FILE 4: utils/sidebar_manager.py
# =============================================================================
import streamlit as st
from utils.i18n import get_translator

def render_sidebar():
    """Render global sidebar on all pages"""
    with st.sidebar:
        # User info section
        if st.session_state.get('authenticated'):
            user_name = st.session_state.get('user_name', 'User')
            user_role = st.session_state.get('user_role', 'farmer')
            
            st.markdown(f"### 👤 {user_name}")
            st.caption(f"🎭 {user_role.capitalize()}")
            st.divider()
            
            # Language selector
            show_language_selector()
            st.divider()
            
            # Navigation menu
            show_navigation_menu()
            st.divider()
            
            # Quick stats
            show_quick_stats()
            st.divider()
            
            # Logout
            if st.button("🚪 Logout", use_container_width=True):
                st.session_state.authenticated = False
                st.session_state.user_id = None
                st.session_state.user_name = None
                st.session_state.user_role = None
                st.success("✅ Logged out!")
                st.rerun()
        else:
            # Public sidebar
            st.markdown("### 🌾 Smart Agriculture")
            st.write("Welcome! Please login to access features.")
            if st.button("🔓 Login", use_container_width=True):
                st.switch_page('pages/0_Authentication.py')

def show_language_selector():
    """Language selector with i18n"""
    i18n = get_translator()
    languages = i18n.get_available_languages()
    
    current_lang = st.session_state.get('language', 'en')
    lang_names = list(languages.values())
    lang_codes = list(languages.keys())
    
    try:
        current_index = lang_codes.index(current_lang)
    except ValueError:
        current_index = 0
    
    selected = st.selectbox(
        "🌍 Language",
        lang_names,
        index=current_index,
        key="sidebar_language_selector"
    )
    
    selected_code = lang_codes[lang_names.index(selected)]
    
    if selected_code != current_lang:
        st.session_state.language = selected_code
        i18n.set_language(selected_code)
        st.rerun()

def show_navigation_menu():
    """Navigation menu based on user role"""
    user_role = st.session_state.get('user_role', 'viewer')
    
    st.markdown("**📍 Navigation**")
    
    menu_items = {
        'admin': [
            ('📊', 'Dashboard', 'pages/1_Dashboard.py'),
            ('👥', 'Users', 'pages/15_User_Management.py'),
            ('📈', 'Analytics', 'pages/16_Admin_Analytics.py'),
            ('⚙️', 'Admin Panel', 'pages/12_Admin_Dashboard.py'),
        ],
        'farmer': [
            ('📊', 'Dashboard', 'pages/1_Dashboard.py'),
            ('🌤️', 'Weather', 'pages/2_Weather_Dashboard.py'),
            ('🌱', 'Crops', 'pages/3_Crop_Recommendation.py'),
            ('🔬', 'Diseases', 'pages/4_Disease_Detection.py'),
            ('📈', 'Analytics', 'pages/5_Insights_Analytics.py'),
        ],
    }
    
    for emoji, label, page in menu_items.get(user_role, []):
        if st.button(f"{emoji} {label}", use_container_width=True, use_container_width=True):
            st.switch_page(page)

def show_quick_stats():
    """Show quick statistics in sidebar"""
    st.markdown("**📊 Quick Stats**")
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Activities", "42")
    with col2:
        st.metric("Features", "25")

# =============================================================================

# FILE 5: templates/base_page.py
# =============================================================================
import streamlit as st
from utils.decorators import require_login, require_role
from utils.sidebar_manager import render_sidebar
from utils.activity_logger import ActivityLogger
from config.colors import get_theme_css
from utils.i18n import get_translator

def create_secure_page(
    page_title,
    page_icon='📄',
    required_role=None,
    module_name=None,
    enable_tracking=True
):
    """
    Create a secure page with all standards applied
    
    Usage:
    ```
    from templates.base_page import create_secure_page
    
    context = create_secure_page(
        page_title="Weather Dashboard",
        page_icon="🌤️",
        required_role=['farmer', 'admin'],
        module_name='weather',
        enable_tracking=True
    )
    ```
    """
    
    # 1. Check authentication
    if not st.session_state.get('authenticated', False):
        st.error("❌ Please login first")
        st.switch_page('pages/0_Authentication.py')
        st.stop()
    
    # 2. Check role
    if required_role:
        user_role = st.session_state.get('user_role', 'viewer')
        if user_role not in required_role:
            st.error(f"❌ Access Denied! Required role: {required_role}")
            st.stop()
    
    # 3. Page config
    st.set_page_config(
        page_title=page_title,
        page_icon=page_icon,
        layout="wide"
    )
    
    # 4. Apply theme
    language = st.session_state.get('language', 'en')
    st.markdown(get_theme_css(theme='dark', language=language), unsafe_allow_html=True)
    
    # 5. Render sidebar
    render_sidebar()
    
    # 6. Activity logging
    if enable_tracking and module_name:
        logger = ActivityLogger()
        logger.log_activity(
            st.session_state.user_id,
            'page_view',
            module_name
        )
    
    # 7. Get translator
    i18n = get_translator()
    
    # Return context
    return {
        'user_id': st.session_state.get('user_id'),
        'user_name': st.session_state.get('user_name'),
        'user_role': st.session_state.get('user_role'),
        'language': language,
        'i18n': i18n,
        'logger': logger if enable_tracking else None,
    }

# =============================================================================
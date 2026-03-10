# FILE: pages/7_Admin_Dashboard.py
# ADMIN DASHBOARD WITH COMPLETE MULTI-LANGUAGE SUPPORT
# =============================================================================

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import hashlib
import sqlite3
import os
import sys

st.set_page_config(page_title="Admin Dashboard", page_icon="👨‍💼", layout="wide")

# Fix imports
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

# ============================================================================
# TRANSLATION SYSTEM
# ============================================================================

try:
    from utils.i18n import get_translator
    translator = get_translator()
    translator.load_page_translations('admin')  # Load admin translations
    def t(key): 
        return translator.t(key)
    HAS_I18N = True
except Exception as e:
    print(f"Translation error: {e}")
    def t(key): 
        return key
    HAS_I18N = False

# ============================================================================
# DATABASE
# ============================================================================

DB_PATH = "smart_agriculture.db"

try:
    from utils.auth_enhanced import UserAuthManager
    auth = UserAuthManager(DB_PATH)
    HAS_AUTH = True
except:
    HAS_AUTH = False
    auth = None

def get_db():
    """Get database connection"""
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn
    except Exception as e:
        st.error(f"Database error: {e}")
        return None

# ============================================================================
# SESSION STATE & DEMO CREDENTIALS
# ============================================================================

# Initialize session state
if 'admin_logged_in' not in st.session_state:
    st.session_state.admin_logged_in = False
if 'admin_username' not in st.session_state:
    st.session_state.admin_username = ''
if 'language' not in st.session_state:
    st.session_state.language = 'en'

# Demo admin credentials (hardcoded for demo purposes)
DEMO_ADMIN_USERS = {
    'admin': 'admin123',
    'superadmin': 'super@2024',
    'demo': 'demo123'
}

# ============================================================================
# AUTHENTICATION FUNCTIONS
# ============================================================================

def verify_login(username, password):
    """Verify admin login credentials"""
    # Check demo credentials (plain text comparison for simplicity)
    if username in DEMO_ADMIN_USERS:
        return DEMO_ADMIN_USERS[username] == password
    
    # If you want to add hash-based verification later:
    # password_hash = hashlib.sha256(password.encode()).hexdigest()
    # return DEMO_ADMIN_USERS.get(username) == password_hash
    
    return False

def logout():
    """Logout admin user"""
    st.session_state.admin_logged_in = False
    st.session_state.admin_username = ''
    st.rerun()

def get_stats():
    """Get statistics"""
    conn = get_db()
    if not conn:
        return None
    
    stats = {}
    cursor = conn.cursor()
    
    try:
        cursor.execute('SELECT COUNT(*) as count FROM users')
        stats['total_users'] = cursor.fetchone()['count']
        
        try:
            yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S')
            cursor.execute('SELECT COUNT(*) as count FROM users WHERE last_login > ?', (yesterday,))
            stats['active_users'] = cursor.fetchone()['count']
        except:
            stats['active_users'] = 0
        
        cursor.execute('SELECT COUNT(*) as count FROM user_feedback')
        stats['total_feedback'] = cursor.fetchone()['count']
        
        cursor.execute('SELECT COUNT(*) as count FROM user_feedback WHERE status = "submitted"')
        stats['pending_feedback'] = cursor.fetchone()['count']
        
        cursor.execute('SELECT COUNT(*) as count FROM activity_logs')
        stats['total_activities'] = cursor.fetchone()['count']
        
        stats['system_health'] = 98
        
    except Exception as e:
        st.warning(f"Stats error: {e}")
    finally:
        conn.close()
    
    return stats

def get_all_users():
    """Get all users"""
    conn = get_db()
    if not conn:
        return []
    
    try:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT user_id, email, name, created_at, last_login, 
                   is_active, language_preference
            FROM users
            WHERE deleted_at IS NULL
            ORDER BY created_at DESC
        ''')
        users = []
        for row in cursor.fetchall():
            users.append({
                'user_id': row['user_id'],
                'email': row['email'],
                'name': row['name'],
                'created_at': row['created_at'],
                'last_login': row['last_login'],
                'is_active': row['is_active'],
                'role': 'farmer'
            })
        return users
    except Exception as e:
        st.error(f"Error: {e}")
        return []
    finally:
        conn.close()

def delete_user(user_id):
    """Soft delete user"""
    conn = get_db()
    if not conn:
        return False
    
    try:
        cursor = conn.cursor()
        cursor.execute('UPDATE users SET deleted_at = CURRENT_TIMESTAMP, is_active = 0 WHERE user_id = ?', (user_id,))
        conn.commit()
        return True
    except Exception as e:
        st.error(f"Delete error: {e}")
        return False
    finally:
        conn.close()

def toggle_user_active(user_id, is_active):
    """Toggle user active status"""
    conn = get_db()
    if not conn:
        return False
    
    try:
        cursor = conn.cursor()
        cursor.execute('UPDATE users SET is_active = ? WHERE user_id = ?', (1 if is_active else 0, user_id))
        conn.commit()
        return True
    except Exception as e:
        st.error(f"Update error: {e}")
        return False
    finally:
        conn.close()

def get_all_feedback():
    """Get all feedback"""
    conn = get_db()
    if not conn:
        return []
    
    try:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT f.feedback_id, f.user_id, f.feedback_type, f.module_name,
                   f.subject, f.description, f.rating, f.status, f.created_at,
                   f.allow_contact, u.email, u.name
            FROM user_feedback f
            LEFT JOIN users u ON f.user_id = u.user_id
            WHERE u.deleted_at IS NULL
            ORDER BY f.created_at DESC
        ''')
        return [dict(row) for row in cursor.fetchall()]
    except Exception as e:
        st.error(f"Feedback error: {e}")
        return []
    finally:
        conn.close()

def update_feedback_status(feedback_id, status):
    """Update feedback status"""
    conn = get_db()
    if not conn:
        return False
    
    try:
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE user_feedback 
            SET status = ?, updated_at = CURRENT_TIMESTAMP 
            WHERE feedback_id = ?
        ''', (status, feedback_id))
        conn.commit()
        return True
    except Exception as e:
        st.error(f"Update error: {e}")
        return False
    finally:
        conn.close()

def get_recent_activities(limit=20):
    """Get recent activities"""
    conn = get_db()
    if not conn:
        return []
    
    try:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT a.*, u.name as username
            FROM activity_logs a
            LEFT JOIN users u ON a.user_id = u.user_id
            WHERE u.deleted_at IS NULL
            ORDER BY a.timestamp DESC
            LIMIT ?
        ''', (limit,))
        return [dict(row) for row in cursor.fetchall()]
    except:
        return []
    finally:
        conn.close()

def get_user_growth():
    """Get user growth"""
    conn = get_db()
    if not conn:
        return pd.DataFrame()
    
    try:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT DATE(created_at) as date, COUNT(*) as count
            FROM users
            WHERE deleted_at IS NULL
            GROUP BY DATE(created_at)
            ORDER BY date
        ''')
        data = cursor.fetchall()
        if data:
            df = pd.DataFrame([dict(row) for row in data])
            df['cumulative'] = df['count'].cumsum()
            return df
        return pd.DataFrame()
    except:
        return pd.DataFrame()
    finally:
        conn.close()

# ============================================================================
# LANGUAGE SELECTOR FUNCTION
# ============================================================================

def render_language_selector():
    """Render language selector"""
    languages = {
        'en': '🇬🇧 English',
        'hi': '🇮🇳 हिंदी',
        'ta': '🇮🇳 தமிழ்',
        'ml': '🇮🇳 മലയാളം',
        'ar': '🇸🇦 العربية',
    }
    
    current_lang = st.session_state.get('language', 'en')
    lang_names = list(languages.values())
    lang_codes = list(languages.keys())
    
    try:
        current_index = lang_codes.index(current_lang)
    except ValueError:
        current_index = 0
    
    selected = st.selectbox(
        "🌍 " + t('language'),
        lang_names,
        index=current_index,
        key="language_selector"
    )
    
    selected_code = lang_codes[lang_names.index(selected)]
    
    if selected_code != current_lang:
        st.session_state.language = selected_code
        if HAS_I18N:
            translator.set_language(selected_code)
        st.rerun()

# ============================================================================
# CSS STYLING - ENHANCED UI
# ============================================================================

language = st.session_state.get('language', 'en')
direction = 'rtl' if language == 'ar' else 'ltr'

st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800;900&display=swap');
    
    * {{ 
        font-family: 'Poppins', sans-serif; 
        direction: {direction}; 
    }}
    
    [data-testid="stAppViewContainer"] {{
        background: linear-gradient(135deg, #0a0e27 0%, #1a1f3a 50%, #0f2d1f 100%);
        background-attachment: fixed;
    }}
    
    h1, h2, h3, h4, h5, h6, p, span, div, label {{
        color: #f0fdf4 !important;
        text-shadow: 0 2px 4px rgba(0,0,0,0.3);
    }}
    
    /* Enhanced Login Card */
    .login-card {{
        background: linear-gradient(145deg, rgba(30, 41, 59, 0.95), rgba(15, 23, 42, 0.98));
        backdrop-filter: blur(20px);
        padding: 3rem 2.5rem;
        border-radius: 24px;
        box-shadow: 0 20px 60px rgba(0,0,0,0.5), 0 0 1px rgba(74, 222, 128, 0.3);
        border: 1px solid rgba(74, 222, 128, 0.2);
        animation: slideIn 0.5s ease-out;
    }}
    
    @keyframes slideIn {{
        from {{
            opacity: 0;
            transform: translateY(30px);
        }}
        to {{
            opacity: 1;
            transform: translateY(0);
        }}
    }}
    
    /* Banner Image Container */
    .banner-image-container {{
        position: relative;
        border-radius: 24px;
        overflow: hidden;
        box-shadow: 0 20px 60px rgba(0,0,0,0.4);
        animation: slideIn 0.5s ease-out 0.2s backwards;
    }}
    
    .banner-image-container img {{
        width: 100%;
        height: 100%;
        object-fit: cover;
        border-radius: 24px;
    }}
    
    .banner-section {{
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.95), rgba(5, 150, 105, 0.95));
        padding: 2.5rem 2rem;
        border-radius: 24px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 20px 60px rgba(16, 185, 129, 0.4);
        border: 2px solid rgba(255, 255, 255, 0.1);
        position: relative;
        overflow: hidden;
    }}
    
    .banner-section::before {{
        content: '';
        position: absolute;
        top: -50%;
        right: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
        animation: rotate 20s linear infinite;
    }}
    
    @keyframes rotate {{
        from {{ transform: rotate(0deg); }}
        to {{ transform: rotate(360deg); }}
    }}
    
    .banner-title {{
        color: #ffffff !important;
        font-size: 2.8rem;
        font-weight: 900;
        margin-bottom: 0.5rem;
        position: relative;
        z-index: 1;
    }}
    
    .banner-subtitle {{
        color: #f0fdf4 !important;
        font-size: 1.15rem;
        font-weight: 500;
        position: relative;
        z-index: 1;
    }}
    
    .stats-card {{
        background: linear-gradient(145deg, rgba(30, 41, 59, 0.95), rgba(15, 23, 42, 0.9));
        backdrop-filter: blur(10px);
        padding: 2.5rem 1.5rem;
        border-radius: 20px;
        box-shadow: 0 10px 40px rgba(0,0,0,0.4);
        text-align: center;
        border: 2px solid rgba(74, 222, 128, 0.3);
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }}
    
    .stats-card::before {{
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(90deg, #4ade80, #22c55e, #16a34a);
        transform: scaleX(0);
        transition: transform 0.4s ease;
    }}
    
    .stats-card:hover {{
        transform: translateY(-12px) scale(1.02);
        box-shadow: 0 25px 60px rgba(74, 222, 128, 0.6);
        border-color: #4ade80;
    }}
    
    .stats-card:hover::before {{
        transform: scaleX(1);
    }}
    
    .metric-value {{
        font-size: 3.5rem;
        font-weight: 900;
        background: linear-gradient(135deg, #4ade80, #22c55e);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0.5rem 0;
        text-shadow: none;
    }}
    
    .metric-label {{
        color: #cbd5e1 !important;
        font-size: 1rem;
        font-weight: 600;
        letter-spacing: 0.5px;
    }}
    
    .stButton > button {{
        background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%) !important;
        color: white !important;
        font-weight: 700 !important;
        border: none !important;
        border-radius: 14px !important;
        padding: 0.9rem 2.5rem !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 8px 20px rgba(34, 197, 94, 0.4) !important;
    }}
    
    .stButton > button:hover {{
        transform: translateY(-3px);
        box-shadow: 0 12px 30px rgba(34, 197, 94, 0.6) !important;
    }}
    
    .stTabs [data-baseweb="tab"] {{
        background: rgba(30, 41, 59, 0.9);
        backdrop-filter: blur(10px);
        border-radius: 14px 14px 0 0;
        padding: 18px 32px;
        font-weight: 700;
        color: #cbd5e1 !important;
        border: 2px solid rgba(74, 222, 128, 0.2);
        transition: all 0.3s ease;
    }}
    
    .stTabs [data-baseweb="tab"]:hover {{
        background: rgba(30, 41, 59, 1);
        color: #4ade80 !important;
    }}
    
    .stTabs [aria-selected="true"] {{
        background: linear-gradient(135deg, #22c55e, #16a34a) !important;
        color: #ffffff !important;
        box-shadow: 0 8px 20px rgba(34, 197, 94, 0.4);
    }}
    
    .user-row {{
        background: rgba(30, 41, 59, 0.9);
        backdrop-filter: blur(10px);
        padding: 1.8rem;
        border-radius: 16px;
        margin: 1rem 0;
        border-left: 5px solid #4ade80;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }}
    
    .user-row:hover {{
        background: rgba(30, 41, 59, 1);
        transform: translateX({8 if direction == 'ltr' else -8}px) scale(1.01);
        box-shadow: 0 10px 30px rgba(74, 222, 128, 0.4);
        border-left-width: 8px;
    }}
    
    .stTextInput > div > div > input,
    .stSelectbox > div > div,
    .stTextArea > div > div > textarea {{
        background: rgba(15, 23, 42, 0.95) !important;
        color: #f0fdf4 !important;
        border: 2px solid rgba(74, 222, 128, 0.3) !important;
        border-radius: 12px !important;
        transition: all 0.3s ease !important;
    }}
    
    .stTextInput > div > div > input:focus,
    .stSelectbox > div > div:focus,
    .stTextArea > div > div > textarea:focus {{
        border-color: #4ade80 !important;
        box-shadow: 0 0 20px rgba(74, 222, 128, 0.3) !important;
    }}
    
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #1a2332 0%, #0f2d1f 100%);
        border-right: 1px solid rgba(74, 222, 128, 0.2);
    }}
    
    /* Info box styling */
    .stAlert {{
        background: rgba(30, 41, 59, 0.95) !important;
        backdrop-filter: blur(10px);
        border-radius: 16px !important;
        border-left: 4px solid #3b82f6 !important;
    }}
    
    /* Expander styling */
    .streamlit-expanderHeader {{
        background: rgba(30, 41, 59, 0.9) !important;
        backdrop-filter: blur(10px);
        border-radius: 12px !important;
        transition: all 0.3s ease !important;
    }}
    
    .streamlit-expanderHeader:hover {{
        background: rgba(30, 41, 59, 1) !important;
        box-shadow: 0 4px 15px rgba(74, 222, 128, 0.2) !important;
    }}
</style>
""", unsafe_allow_html=True)

# ============================================================================
# LOGIN PAGE WITH BANNER IMAGE
# ============================================================================

if not st.session_state.admin_logged_in:
    st.markdown(f"""
    <div class="banner-section">
        <div class="banner-title">🌾 {t('admin_dashboard_title')}</div>
        <div class="banner-subtitle">{t('admin_dashboard_subtitle')} - {t('secure_access_portal')}</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Two column layout: Login form on left, Banner image on right
    col_login, col_banner = st.columns([1, 1], gap="large")
    
    with col_login:
        st.markdown('<div class="login-card">', unsafe_allow_html=True)
        
        # Language selector at top
        render_language_selector()
        st.markdown("---")
        
        st.markdown(f"### 🔐 {t('admin_login_title')}")
        
        # Show demo credentials info
        st.info(f"""
        🔒 **Demo Credentials:**
        - Username: `admin` | Password: `admin123`
        - Username: `demo` | Password: `demo123`
        - Username: `superadmin` | Password: `super@2024`
        """)
        
        with st.form("login_form"):
            username = st.text_input(f"👤 {t('username')}", value="admin")
            password = st.text_input(f"🔑 {t('password')}", type="password", value="admin123")
            
            col1, col2 = st.columns(2)
            with col1:
                login_btn = st.form_submit_button(f"🚀 {t('login_button')}", use_container_width=True)
            with col2:
                clear_btn = st.form_submit_button("🔄 Clear", use_container_width=True)
            
            if login_btn:
                if verify_login(username, password):
                    st.session_state.admin_logged_in = True
                    st.session_state.admin_username = username
                    st.success(f"✅ {t('welcome_admin')}")
                    st.balloons()
                    st.rerun()
                else:
                    st.error(f"❌ {t('invalid_credentials')}")
                    st.warning("Please check username and password")
            
            if clear_btn:
                st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col_banner:
        # Try to load banner image
        try:
            import os
            banner_path = "banner.png"
            
            if os.path.exists(banner_path):
                st.markdown('<div class="banner-image-container">', unsafe_allow_html=True)
                st.image(banner_path, use_container_width=True)
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                # Fallback: Show decorative content if image not found
                st.markdown(f"""
                <div class="login-card" style="height: 500px; display: flex; flex-direction: column; justify-content: center; align-items: center;">
                    <div style="text-align: center;">
                        <div style="font-size: 6rem; margin-bottom: 1rem;">🌾</div>
                        <h2 style="color: #4ade80 !important; margin-bottom: 0.5rem;">Smart Agriculture</h2>
                        <p style="color: #cbd5e1 !important; font-size: 1.1rem;">Management System</p>
                        <div style="margin-top: 2rem;">
                            <div style="font-size: 2.5rem;">🚜 📊 🌱</div>
                        </div>
                        <p style="color: #94a3b8 !important; margin-top: 2rem; font-size: 0.9rem;">
                            Advanced Analytics & Monitoring Platform
                        </p>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                st.info("💡 Place 'banner.png' in the project root directory to display your custom banner image.")
        except Exception as e:
            st.error(f"Error loading banner: {e}")

# ============================================================================
# MAIN DASHBOARD
# ============================================================================

else:
    st.markdown(f"""
    <div class="banner-section">
        <div class="banner-title">👨‍💼 {t('admin_dashboard_title')}</div>
        <div class="banner-subtitle">{t('admin_dashboard_subtitle')} | {st.session_state.admin_username} | {datetime.now().strftime('%B %d, %Y')}</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown(f"### 👤 {st.session_state.admin_username}")
        st.caption(t('administrator'))
        
        if st.button(f"🚪 {t('logout')}", use_container_width=True):
            logout()
        
        st.markdown("---")
        
        # Language selector
        render_language_selector()
        
        st.markdown("---")
        st.markdown(f"### 📊 {t('quick_stats')}")
        stats = get_stats()
        if stats:
            st.metric(t('total_users'), stats['total_users'])
            st.metric(t('active_users'), stats['active_users'])
            st.metric(t('feedback'), stats['total_feedback'])
        
        st.markdown("---")
        if st.button(f"🏠 {t('home')}", use_container_width=True):
            st.switch_page("Home.py")
    
    # Main Tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        f"📊 {t('overview')}",
        f"👥 {t('users')}",
        f"💬 {t('feedback_tab')}",
        f"⚙️ {t('settings')}"
    ])
    
    # TAB 1: OVERVIEW
    with tab1:
        st.markdown(f"## 📊 {t('dashboard_overview')}")
        
        stats = get_stats()
        if stats:
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown(f"""
                <div class="stats-card">
                    <div class="metric-label">{t('total_users')}</div>
                    <div class="metric-value">{stats['total_users']}</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div class="stats-card">
                    <div class="metric-label">{t('active_users')}</div>
                    <div class="metric-value">{stats['active_users']}</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                st.markdown(f"""
                <div class="stats-card">
                    <div class="metric-label">{t('total_feedback')}</div>
                    <div class="metric-value">{stats['total_feedback']}</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col4:
                st.markdown(f"""
                <div class="stats-card">
                    <div class="metric-label">{t('system_health')}</div>
                    <div class="metric-value">{stats['system_health']}%</div>
                </div>
                """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"### 📈 {t('user_growth')}")
            df = get_user_growth()
            if not df.empty:
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=df['date'], y=df['cumulative'],
                    mode='lines+markers',
                    fill='tozeroy',
                    line=dict(color='#4ade80', width=3)
                ))
                fig.update_layout(
                    height=300,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#e8f5e9'),
                    xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
                    yaxis=dict(gridcolor='rgba(255,255,255,0.1)')
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info(t('no_data_yet'))
        
        with col2:
            st.markdown(f"### 📋 {t('recent_activities')}")
            activities = get_recent_activities(5)
            if activities:
                for act in activities:
                    st.markdown(f"""
                    <div class="user-row">
                        <strong>{act.get('username', 'Unknown')}</strong> - {act.get('action', 'action')}
                        <br><small>{act.get('timestamp', '')}</small>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info(t('no_activities'))
    
    # TAB 2: USERS
    with tab2:
        st.markdown(f"## 👥 {t('user_management')}")
        
        users = get_all_users()
        
        if users:
            st.markdown(f"### {t('managing_users').format(count=len(users))}")
            
            col1, col2 = st.columns([3, 1])
            with col1:
                search = st.text_input(f"🔍 {t('search')}", placeholder=t('search_placeholder'))
            with col2:
                status_filter = st.selectbox(t('filter'), [t('all'), t('active'), t('inactive')])
            
            filtered = users
            if search:
                filtered = [u for u in users if search.lower() in u.get('name', '').lower() or search.lower() in u.get('email', '').lower()]
            if status_filter == t('active'):
                filtered = [u for u in filtered if u.get('is_active')]
            elif status_filter == t('inactive'):
                filtered = [u for u in filtered if not u.get('is_active')]
            
            st.markdown("---")
            
            for user in filtered:
                with st.expander(f"👤 {user.get('name', 'Unknown')} - {user.get('email', '')}", expanded=False):
                    col1, col2, col3 = st.columns([2, 2, 1])
                    
                    with col1:
                        st.markdown(f"**{t('user_id')}:** {user.get('user_id')}")
                        st.markdown(f"**{t('name')}:** {user.get('name', 'N/A')}")
                        st.markdown(f"**{t('email')}:** {user.get('email', 'N/A')}")
                    
                    with col2:
                        st.markdown(f"**{t('created')}:** {user.get('created_at', 'N/A')}")
                        st.markdown(f"**{t('last_login')}:** {user.get('last_login', t('never'))}")
                        st.markdown(f"**{t('status')}:** {t('active_status') if user.get('is_active') else t('inactive_status')}")
                    
                    with col3:
                        if user.get('is_active'):
                            if st.button(f"🚫 {t('deactivate')}", key=f"deact_{user['user_id']}", use_container_width=True):
                                if toggle_user_active(user['user_id'], False):
                                    st.success(t('deactivated_success'))
                                    st.rerun()
                        else:
                            if st.button(f"✅ {t('activate')}", key=f"act_{user['user_id']}", use_container_width=True):
                                if toggle_user_active(user['user_id'], True):
                                    st.success(t('activated_success'))
                                    st.rerun()
                        
                        if st.button(f"🗑️ {t('delete')}", key=f"del_{user['user_id']}", type="secondary", use_container_width=True):
                            if delete_user(user['user_id']):
                                st.success(t('deleted_success'))
                                st.rerun()
        else:
            st.info(t('no_users_found'))
    
    # TAB 3: FEEDBACK
    with tab3:
        st.markdown(f"## 💬 {t('feedback_management')}")
        
        feedbacks = get_all_feedback()
        
        if feedbacks:
            col1, col2 = st.columns(2)
            with col1:
                status_filter = st.selectbox(t('status_filter'), [t('all'), t('submitted'), t('under_review'), t('resolved'), t('dismissed')])
            with col2:
                types = list(set([f.get('feedback_type', '') for f in feedbacks]))
                type_filter = st.selectbox(t('type_filter'), [t('all')] + types)
            
            filtered = feedbacks
            if status_filter != t('all'):
                filtered = [f for f in feedbacks if f.get('status') == status_filter]
            if type_filter != t('all'):
                filtered = [f for f in filtered if f.get('feedback_type') == type_filter]
            
            st.markdown(f"### {t('feedback_submissions').format(count=len(filtered))}")
            
            for fb in filtered:
                with st.expander(f"📝 {fb.get('subject', t('no_subject'))}", expanded=False):
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        st.markdown(f"**{t('user')}:** {fb.get('name', t('anonymous'))} ({fb.get('email', 'N/A')})")
                        st.markdown(f"**{t('module')}:** {fb.get('module_name', 'N/A')}")
                        st.markdown(f"**{t('type')}:** {fb.get('feedback_type', 'N/A')}")
                        st.markdown(f"**{t('rating')}:** {'⭐' * (fb.get('rating') or 0)}")
                        st.markdown(f"**{t('description')}:**\n\n{fb.get('description', '')}")
                        st.caption(f"{t('submitted_at')}: {fb.get('created_at', 'N/A')}")
                    
                    with col2:
                        # Map database status to translated status
                        status_options = ['submitted', 'under review', 'resolved', 'dismissed']
                        translated_options = [t('submitted'), t('under_review'), t('resolved'), t('dismissed')]
                        
                        # Get current status from database
                        current_db_status = fb.get('status', 'submitted')
                        
                        # Find index safely
                        try:
                            if current_db_status in status_options:
                                current_index = status_options.index(current_db_status)
                            else:
                                current_index = 0  # Default to 'submitted'
                        except ValueError:
                            current_index = 0
                        
                        new_status_translated = st.selectbox(
                            t('status'),
                            translated_options,
                            index=current_index,
                            key=f"status_{fb['feedback_id']}"
                        )
                        
                        # Map back to database status
                        new_status_db = status_options[translated_options.index(new_status_translated)]
                        
                        if st.button(f"💾 {t('update_status')}", key=f"upd_{fb['feedback_id']}", use_container_width=True):
                            if update_feedback_status(fb['feedback_id'], new_status_db):
                                st.success(t('updated_success'))
                                st.rerun()
        else:
            st.info(t('no_feedback_yet'))
    
    # TAB 4: SETTINGS
    with tab4:
        st.markdown(f"## ⚙️ {t('system_settings')}")
        
        with st.form("settings"):
            col1, col2 = st.columns(2)
            
            with col1:
                app_name = st.text_input(t('app_name'), value=t('admin_dashboard_title'))
                max_users = st.number_input(t('max_users'), value=1000)
            
            with col2:
                retention = st.number_input(t('data_retention'), value=90)
                backup = st.checkbox(t('auto_backup'), value=True)
            
            if st.form_submit_button(f"💾 {t('save_settings')}", use_container_width=True):
                st.success(t('settings_saved'))
    
    # Footer
    st.markdown("---")
    st.markdown(f"""
    <div style='text-align: center; padding: 1.5rem; background: rgba(26, 35, 50, 0.6); border-radius: 10px;'>
        <p style="color: #e8f5e9 !important;"><strong>{t('admin_dashboard_title')}</strong></p>
        <p style="color: #94a3b8 !important;">{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | 🟢 {t('operational')}</p>
    </div>
    """, unsafe_allow_html=True)

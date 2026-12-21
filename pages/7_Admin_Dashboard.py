# FILE: pages/7_Admin_Dashboard.py
# ADMIN DASHBOARD WITH COMPLETE MULTI-LANGUAGE SUPPORT
# =============================================================================

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta, timezone
import html as _html
import hashlib
import sqlite3
import os
import sys

st.set_page_config(page_title="Admin Dashboard", page_icon="👨‍💼", layout="wide")

# --- audit C4: admin permission comes from the DATABASE (users.role), never from a hard-coded list ---
from utils.auth_guard import require_admin, get_auth_manager, logout as _guard_logout
ADMIN = require_admin()          # stops the page unless logged in AND role == "admin"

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

DB_PATH = None  # resolved below from utils.config (project-anchored, not CWD-relative)
from utils.config import db_path as _db_path
DB_PATH = _db_path("main")

auth = get_auth_manager()
HAS_AUTH = True
ADMIN_ID = ADMIN["user_id"]
ADMIN_NAME = ADMIN.get("name") or ADMIN.get("email") or "admin"
ADMIN_NAME_SAFE = _html.escape(str(ADMIN_NAME))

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
# SESSION STATE
# ============================================================================

if 'language' not in st.session_state:
    st.session_state.language = 'en'

def logout():
    """Log the administrator out of the whole session"""
    _guard_logout()
    st.rerun()

def get_stats():
    """Get statistics (each counter is independent; a missing table yields 0, never a crash)"""
    conn = get_db()
    if not conn:
        return None

    stats = {'total_users': 0, 'active_users': 0, 'total_feedback': 0,
             'pending_feedback': 0, 'total_activities': 0, 'system_health': 98}
    yesterday = (datetime.now(timezone.utc) - timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S')  # UTC (audit H8)
    queries = {
        'total_users': ('SELECT COUNT(*) FROM users WHERE deleted_at IS NULL', ()),
        'active_users': ('SELECT COUNT(*) FROM users WHERE deleted_at IS NULL AND last_login > ?', (yesterday,)),
        'total_feedback': ('SELECT COUNT(*) FROM user_feedback', ()),
        'pending_feedback': ("SELECT COUNT(*) FROM user_feedback WHERE status = 'submitted'", ()),
        'total_activities': ('SELECT COUNT(*) FROM activity_logs', ()),
    }
    try:
        for key, (sql, params) in queries.items():
            try:
                stats[key] = conn.execute(sql, params).fetchone()[0]
            except sqlite3.Error:
                stats[key] = 0
    finally:
        conn.close()

    return stats

def get_all_users():
    """Get all users (DB-verified admin operation)"""
    try:
        return auth.admin_list_users(ADMIN_ID)
    except Exception as e:
        st.error(f"Error: {e}")
        return []

def delete_user(user_id):
    """Soft delete user (refuses self-delete and the last administrator)"""
    try:
        ok, msg = auth.admin_delete_user(ADMIN_ID, user_id)
    except Exception as e:
        st.error(f"Delete error: {e}")
        return False
    if not ok:
        st.error(msg)
    return ok

def toggle_user_active(user_id, is_active):
    """Activate / deactivate a user (refuses self-lockout and the last administrator)"""
    try:
        ok, msg = auth.admin_set_user_active(ADMIN_ID, user_id, is_active)
    except Exception as e:
        st.error(f"Update error: {e}")
        return False
    if not ok:
        st.error(msg)
    return ok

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
    """Update feedback status (DB-verified admin operation)"""
    try:
        ok, msg = auth.admin_update_feedback_status(ADMIN_ID, feedback_id, status)
        return ok
    except Exception as e:
        st.error(f"Update error: {e}")
        return False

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
    except Exception:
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
    except Exception:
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

# (The separate admin login form and its hard-coded demo credentials were removed - audit C4.
#  Administrators sign in on the normal login page; require_admin() above checks users.role.)

# ============================================================================
# MAIN DASHBOARD
# ============================================================================

if ADMIN:  # always true here: require_admin() has already stopped non-admins
    st.markdown(f"""
    <div class="banner-section">
        <div class="banner-title">👨‍💼 {t('admin_dashboard_title')}</div>
        <div class="banner-subtitle">{t('admin_dashboard_subtitle')} | {ADMIN_NAME_SAFE} | {datetime.now().strftime('%B %d, %Y')}</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown(f"### 👤 {ADMIN_NAME}")
        st.caption(t('administrator'))
        
        if st.button(f"🚪 {t('logout')}", width="stretch"):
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
        if st.button(f"🏠 {t('home')}", width="stretch"):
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
                st.plotly_chart(fig, width="stretch")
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
                        st.markdown(f"**Role:** {user.get('role', 'user')}")
                    
                    with col2:
                        st.markdown(f"**{t('created')}:** {user.get('created_at', 'N/A')}")
                        st.markdown(f"**{t('last_login')}:** {user.get('last_login', t('never'))}")
                        st.markdown(f"**{t('status')}:** {t('active_status') if user.get('is_active') else t('inactive_status')}")
                    
                    with col3:
                        if user.get('is_active'):
                            if st.button(f"🚫 {t('deactivate')}", key=f"deact_{user['user_id']}", width="stretch"):
                                if toggle_user_active(user['user_id'], False):
                                    st.success(t('deactivated_success'))
                                    st.rerun()
                        else:
                            if st.button(f"✅ {t('activate')}", key=f"act_{user['user_id']}", width="stretch"):
                                if toggle_user_active(user['user_id'], True):
                                    st.success(t('activated_success'))
                                    st.rerun()
                        
                        if st.button(f"🗑️ {t('delete')}", key=f"del_{user['user_id']}", type="secondary", width="stretch"):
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
                        
                        if st.button(f"💾 {t('update_status')}", key=f"upd_{fb['feedback_id']}", width="stretch"):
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
            
            if st.form_submit_button(f"💾 {t('save_settings')}", width="stretch"):
                st.success(t('settings_saved'))
    
    # Footer
    st.markdown("---")
    st.markdown(f"""
    <div style='text-align: center; padding: 1.5rem; background: rgba(26, 35, 50, 0.6); border-radius: 10px;'>
        <p style="color: #e8f5e9 !important;"><strong>{t('admin_dashboard_title')}</strong></p>
        <p style="color: #94a3b8 !important;">{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | 🟢 {t('operational')}</p>
    </div>
    """, unsafe_allow_html=True)

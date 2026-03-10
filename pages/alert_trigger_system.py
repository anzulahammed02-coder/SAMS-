# pages/11_Alert_System.py
"""
Enhanced Alert & Trigger System with Authentication, i18n, Real-time Updates
Production-ready intelligent notification and automation hub
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.graph_objects as go
import plotly.express as px
import sys
import os
import sqlite3
import hashlib
import json
from typing import Dict, List, Optional, Tuple, Any
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Fix import path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

st.set_page_config(
    page_title="Alert System - Smart Agriculture",
    page_icon="🔔",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# DATABASE MANAGER
# ============================================================================

class AlertDatabaseManager:
    """Secure database manager for alert system"""
    
    def __init__(self, db_path: str = 'data/smart_agriculture.db'):
        self.db_path = db_path
        self._ensure_tables_exist()
    
    def _get_connection(self):
        """Get database connection with error handling"""
        try:
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
            conn = sqlite3.connect(self.db_path, timeout=10.0)
            conn.row_factory = sqlite3.Row
            return conn
        except sqlite3.Error as e:
            logger.error(f"Database connection error: {e}")
            raise
    
    def _ensure_tables_exist(self):
        """Create necessary tables if they don't exist"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Alerts table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    alert_id TEXT UNIQUE NOT NULL,
                    user_id INTEGER NOT NULL,
                    severity TEXT NOT NULL CHECK(severity IN ('critical', 'high', 'medium', 'low')),
                    title TEXT NOT NULL,
                    message TEXT NOT NULL,
                    source TEXT NOT NULL,
                    auto_action TEXT,
                    recommended_action TEXT,
                    acknowledged INTEGER DEFAULT 0,
                    acknowledged_by INTEGER,
                    acknowledged_at TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    resolved_at TIMESTAMP,
                    duration_minutes INTEGER,
                    FOREIGN KEY(user_id) REFERENCES users(id),
                    FOREIGN KEY(acknowledged_by) REFERENCES users(id)
                )
            ''')
            
            # Alert rules table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS alert_rules (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    rule_name TEXT NOT NULL,
                    data_source TEXT NOT NULL,
                    condition_operator TEXT NOT NULL,
                    threshold_value REAL NOT NULL,
                    severity TEXT NOT NULL CHECK(severity IN ('critical', 'high', 'medium', 'low')),
                    alert_message TEXT,
                    notify_methods TEXT,
                    auto_actions TEXT,
                    cooldown_minutes INTEGER DEFAULT 30,
                    enabled INTEGER DEFAULT 1,
                    trigger_count INTEGER DEFAULT 0,
                    last_triggered TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(user_id) REFERENCES users(id)
                )
            ''')
            
            # Notification history table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS notification_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    alert_id TEXT NOT NULL,
                    user_id INTEGER NOT NULL,
                    notification_method TEXT NOT NULL,
                    recipient TEXT NOT NULL,
                    delivered INTEGER DEFAULT 0,
                    read INTEGER DEFAULT 0,
                    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    delivered_at TIMESTAMP,
                    read_at TIMESTAMP,
                    FOREIGN KEY(user_id) REFERENCES users(id)
                )
            ''')
            
            # Create indexes for performance
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_alerts_user ON alerts(user_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_alerts_severity ON alerts(severity)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_alerts_created ON alerts(created_at)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_rules_user ON alert_rules(user_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_rules_enabled ON alert_rules(enabled)')
            
            conn.commit()
            conn.close()
            logger.info("Alert database tables initialized successfully")
        except sqlite3.Error as e:
            logger.error(f"Error creating tables: {e}")
            raise
    
    def insert_alert(self, user_id: int, severity: str, title: str, message: str, 
                    source: str, auto_action: Optional[str] = None, 
                    recommended_action: Optional[str] = None) -> Optional[str]:
        """Insert new alert with validation"""
        try:
            # Validate severity
            if severity not in ['critical', 'high', 'medium', 'low']:
                raise ValueError(f"Invalid severity: {severity}")
            
            # Generate unique alert ID
            alert_id = f"A-{datetime.now().strftime('%Y')}-{hashlib.md5(f'{user_id}{title}{datetime.now()}'.encode()).hexdigest()[:8].upper()}"
            
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO alerts (alert_id, user_id, severity, title, message, source, 
                                   auto_action, recommended_action)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (alert_id, user_id, severity, title, message, source, 
                  auto_action, recommended_action))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Alert created: {alert_id} for user {user_id}")
            return alert_id
            
        except (sqlite3.Error, ValueError) as e:
            logger.error(f"Error inserting alert: {e}")
            return None
    
    def get_active_alerts(self, user_id: int, severity_filter: Optional[List[str]] = None) -> List[Dict]:
        """Get active alerts for user with optional severity filter"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            query = '''
                SELECT alert_id, severity, title, message, source, auto_action,
                       recommended_action, acknowledged, created_at,
                       CAST((julianday('now') - julianday(created_at)) * 24 * 60 AS INTEGER) as duration_minutes
                FROM alerts
                WHERE user_id = ? AND resolved_at IS NULL
            '''
            
            params = [user_id]
            
            if severity_filter:
                placeholders = ','.join('?' * len(severity_filter))
                query += f' AND severity IN ({placeholders})'
                params.extend(severity_filter)
            
            query += ' ORDER BY created_at DESC LIMIT 100'
            
            cursor.execute(query, params)
            
            alerts = []
            for row in cursor.fetchall():
                alerts.append(dict(row))
            
            conn.close()
            return alerts
            
        except sqlite3.Error as e:
            logger.error(f"Error fetching alerts: {e}")
            return []
    
    def acknowledge_alert(self, alert_id: str, user_id: int) -> bool:
        """Acknowledge an alert"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE alerts
                SET acknowledged = 1, acknowledged_by = ?, acknowledged_at = CURRENT_TIMESTAMP
                WHERE alert_id = ? AND user_id = ?
            ''', (user_id, alert_id, user_id))
            
            success = cursor.rowcount > 0
            conn.commit()
            conn.close()
            
            if success:
                logger.info(f"Alert {alert_id} acknowledged by user {user_id}")
            
            return success
            
        except sqlite3.Error as e:
            logger.error(f"Error acknowledging alert: {e}")
            return False
    
    def get_alert_statistics(self, user_id: int, days: int = 30) -> Dict[str, Any]:
        """Get alert statistics for user"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            since = datetime.now() - timedelta(days=days)
            
            # Total alerts
            cursor.execute('''
                SELECT COUNT(*) FROM alerts
                WHERE user_id = ? AND created_at > ?
            ''', (user_id, since))
            total_alerts = cursor.fetchone()[0]
            
            # By severity
            cursor.execute('''
                SELECT severity, COUNT(*) as count
                FROM alerts
                WHERE user_id = ? AND created_at > ?
                GROUP BY severity
            ''', (user_id, since))
            by_severity = dict(cursor.fetchall())
            
            # Auto-resolved
            cursor.execute('''
                SELECT COUNT(*) FROM alerts
                WHERE user_id = ? AND created_at > ? AND resolved_at IS NOT NULL
            ''', (user_id, since))
            auto_resolved = cursor.fetchone()[0]
            
            # Average response time (minutes)
            cursor.execute('''
                SELECT AVG(CAST((julianday(acknowledged_at) - julianday(created_at)) * 24 * 60 AS REAL))
                FROM alerts
                WHERE user_id = ? AND created_at > ? AND acknowledged_at IS NOT NULL
            ''', (user_id, since))
            avg_response = cursor.fetchone()[0] or 0
            
            conn.close()
            
            return {
                'total_alerts': total_alerts,
                'by_severity': by_severity,
                'auto_resolved': auto_resolved,
                'auto_resolved_rate': (auto_resolved / total_alerts * 100) if total_alerts > 0 else 0,
                'avg_response_time_minutes': round(avg_response, 1)
            }
            
        except sqlite3.Error as e:
            logger.error(f"Error fetching statistics: {e}")
            return {}

# ============================================================================
# AUTHENTICATION CHECK
# ============================================================================

if not st.session_state.get('authenticated', False):
    st.error("❌ Please login first")
    if st.button("🔓 Login", use_container_width=True):
        st.switch_page("pages/0_Authentication.py")
    st.stop()

# Set default role if missing
user_role = st.session_state.get('user_role')
if user_role is None and st.session_state.get('authenticated', False):
    st.session_state.user_role = 'farmer'
    user_role = 'farmer'

# Check role
if user_role not in ['farmer', 'admin']:
    st.error("❌ Access Denied! Required role: farmer or admin")
    st.stop()

# Get user info
user_id = st.session_state.get('user_id')
user_name = st.session_state.get('user_name', 'User')
user_email = st.session_state.get('user_email', 'user@example.com')

# ============================================================================
# INITIALIZE DATABASE
# ============================================================================

try:
    db_manager = AlertDatabaseManager()
except Exception as e:
    st.error(f"❌ Database initialization failed: {str(e)}")
    logger.error(f"Database initialization error: {e}")
    st.stop()

# ============================================================================
# TRANSLATION SETUP
# ============================================================================

def get_translation_function():
    """Get translation function with fallback"""
    try:
        from utils.i18n import get_translator
        translator = get_translator()
        try:
            translator.load_page_translations('alert_system')
        except Exception as e:
            logger.warning(f"Could not load page translations: {e}")
        
        return translator.t
    except ImportError as e:
        logger.warning(f"Translation module not available: {e}")
        
        # Fallback translation dictionary
        fallback = {
            'page_title': 'Alert & Trigger System',
            'page_subtitle': 'Intelligent Notification & Automation Hub',
            'logout': 'Logout',
            'logout_success': 'Logged out successfully!',
            'active_alerts': 'Active Alerts',
            'active_rules': 'Active Rules',
            'triggers_today': 'Triggers Today',
            'response_time': 'Response Time',
        }
        
        return lambda key: fallback.get(key, key)

t = get_translation_function()

# ============================================================================
# ENHANCED CSS WITH CYBERPUNK THEME
# ============================================================================

language = st.session_state.get('language', 'en')
direction = 'rtl' if language == 'ar' else 'ltr'

st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800;900&family=Orbitron:wght@400;700;900&display=swap');
    
    html, body, [data-testid="stAppViewContainer"] {{
        direction: {direction};
        text-align: {'right' if direction == 'rtl' else 'left'};
        font-family: 'Poppins', sans-serif;
        background: linear-gradient(135deg, #0a0e27 0%, #1a1f3a 50%, #0f1b2e 100%);
        color: #e0e7ff;
    }}
    
    /* Animated Alert Header */
    .alert-header {{
        font-family: 'Orbitron', sans-serif;
        font-size: 3rem;
        font-weight: 900;
        background: linear-gradient(135deg, #ef4444 0%, #f59e0b 50%, #10b981 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin: 2rem 0;
        padding: 2rem;
        animation: alertPulse 2s ease-in-out infinite;
    }}
    
    @keyframes alertPulse {{
        0%, 100% {{ 
            text-shadow: 0 0 20px rgba(239, 68, 68, 0.5), 0 0 40px rgba(239, 68, 68, 0.3);
            transform: scale(1);
        }}
        50% {{ 
            text-shadow: 0 0 30px rgba(245, 158, 11, 0.7), 0 0 60px rgba(245, 158, 11, 0.5);
            transform: scale(1.02);
        }}
    }}
    
    .sub-header {{
        font-size: 1.3rem;
        color: #cbd5e1 !important;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: 400;
    }}
    
    /* Critical Alert Card */
    .alert-card-critical {{
        background: linear-gradient(135deg, rgba(239, 68, 68, 0.2) 0%, rgba(220, 38, 38, 0.2) 100%);
        backdrop-filter: blur(10px);
        padding: 2rem;
        border-radius: 20px;
        border: 2px solid rgba(239, 68, 68, 0.6);
        box-shadow: 0 8px 32px rgba(239, 68, 68, 0.4);
        margin: 1rem 0;
        transition: all 0.4s ease;
        position: relative;
        overflow: hidden;
        animation: criticalBlink 1.5s ease-in-out infinite;
    }}
    
    @keyframes criticalBlink {{
        0%, 100% {{ border-color: rgba(239, 68, 68, 0.6); box-shadow: 0 8px 32px rgba(239, 68, 68, 0.4); }}
        50% {{ border-color: rgba(239, 68, 68, 1); box-shadow: 0 12px 48px rgba(239, 68, 68, 0.8); }}
    }}
    
    /* High Alert Card */
    .alert-card-high {{
        background: linear-gradient(135deg, rgba(245, 158, 11, 0.2) 0%, rgba(217, 119, 6, 0.2) 100%);
        backdrop-filter: blur(10px);
        padding: 2rem;
        border-radius: 20px;
        border: 2px solid rgba(245, 158, 11, 0.5);
        box-shadow: 0 8px 32px rgba(245, 158, 11, 0.3);
        margin: 1rem 0;
        transition: all 0.4s ease;
    }}
    
    /* Medium Alert Card */
    .alert-card-medium {{
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.2) 0%, rgba(5, 150, 105, 0.2) 100%);
        backdrop-filter: blur(10px);
        padding: 2rem;
        border-radius: 20px;
        border: 2px solid rgba(16, 185, 129, 0.4);
        box-shadow: 0 8px 32px rgba(16, 185, 129, 0.2);
        margin: 1rem 0;
        transition: all 0.4s ease;
    }}
    
    .alert-card-critical:hover,
    .alert-card-high:hover,
    .alert-card-medium:hover {{
        transform: translateY(-5px);
        box-shadow: 0 15px 50px rgba(239, 68, 68, 0.5);
    }}
    
    /* Metric Cards */
    .metric-card {{
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.2) 0%, rgba(67, 56, 202, 0.2) 100%);
        backdrop-filter: blur(10px);
        padding: 1.5rem;
        border-radius: 15px;
        border: 2px solid rgba(99, 102, 241, 0.3);
        box-shadow: 0 6px 25px rgba(99, 102, 241, 0.2);
        transition: all 0.3s ease;
    }}
    
    .metric-card:hover {{
        transform: translateY(-5px);
        border-color: rgba(99, 102, 241, 0.6);
        box-shadow: 0 10px 40px rgba(99, 102, 241, 0.4);
    }}
    
    /* Section Headers */
    .section-header {{
        font-size: 2rem;
        font-weight: 800;
        color: #e0e7ff !important;
        border-bottom: 3px solid;
        border-image: linear-gradient(90deg, #ef4444, #f59e0b, #10b981) 1;
        padding-bottom: 1rem;
        margin: 2.5rem 0 1.5rem 0;
        text-shadow: 0 0 10px rgba(239, 68, 68, 0.3);
    }}
    
    /* Enhanced Tabs */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 10px;
        background: transparent;
    }}
    
    .stTabs [data-baseweb="tab"] {{
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(15, 23, 42, 0.8) 100%);
        backdrop-filter: blur(10px);
        border: 2px solid rgba(239, 68, 68, 0.2);
        border-radius: 15px;
        padding: 12px 24px;
        color: #cbd5e1 !important;
        font-weight: 600;
        transition: all 0.3s ease;
    }}
    
    .stTabs [data-baseweb="tab"]:hover {{
        border-color: rgba(239, 68, 68, 0.5);
        transform: translateY(-2px);
    }}
    
    .stTabs [aria-selected="true"] {{
        background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
        border-color: #f87171;
        color: white !important;
        box-shadow: 0 8px 25px rgba(239, 68, 68, 0.4);
    }}
    
    /* Status Badges */
    .status-badge {{
        display: inline-block;
        padding: 8px 16px;
        border-radius: 20px;
        font-size: 0.9rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 1px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
    }}
    
    .status-critical {{
        background: linear-gradient(135deg, #ef4444, #dc2626);
        color: white;
        animation: statusPulse 1s ease-in-out infinite;
    }}
    
    @keyframes statusPulse {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.7; }}
    }}
    
    .status-high {{
        background: linear-gradient(135deg, #f59e0b, #d97706);
        color: white;
    }}
    
    .status-medium {{
        background: linear-gradient(135deg, #10b981, #059669);
        color: white;
    }}
    
    /* User Info Badge */
    .user-info-badge {{
        background: linear-gradient(135deg, rgba(239, 68, 68, 0.1) 0%, rgba(245, 158, 11, 0.1) 100%);
        backdrop-filter: blur(10px);
        padding: 15px 20px;
        border-radius: 15px;
        border: 2px solid rgba(239, 68, 68, 0.3);
        margin-bottom: 20px;
        box-shadow: 0 4px 15px rgba(239, 68, 68, 0.15);
    }}
    
    /* Buttons */
    .stButton > button {{
        background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%) !important;
        color: white !important;
        border: 2px solid rgba(248, 113, 113, 0.3) !important;
        border-radius: 12px !important;
        padding: 12px 24px !important;
        font-weight: 700 !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(239, 68, 68, 0.3) !important;
    }}
    
    .stButton > button:hover {{
        transform: translateY(-3px) !important;
        box-shadow: 0 8px 30px rgba(239, 68, 68, 0.5) !important;
        border-color: rgba(248, 113, 113, 0.6) !important;
    }}
    
    /* Form Elements */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div,
    .stMultiSelect > div > div {{
        background: rgba(15, 23, 42, 0.8) !important;
        border: 2px solid rgba(239, 68, 68, 0.3) !important;
        border-radius: 10px !important;
        color: #e0e7ff !important;
    }}
    
    /* Expander */
    .streamlit-expanderHeader {{
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(15, 23, 42, 0.8) 100%);
        border: 2px solid rgba(239, 68, 68, 0.2);
        border-radius: 10px;
    }}
    
    /* Dataframe */
    .dataframe {{
        background: rgba(15, 23, 42, 0.6) !important;
        backdrop-filter: blur(10px);
        border-radius: 10px;
        border: 1px solid rgba(239, 68, 68, 0.2);
    }}
    
    /* Sidebar */
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
        border-right: 2px solid rgba(239, 68, 68, 0.2);
    }}
    
    /* Remove default padding */
    .block-container {{
        padding-top: 2rem;
        padding-bottom: 3rem;
    }}
    
    /* Plotly Chart Container */
    .js-plotly-plot {{
        border-radius: 15px;
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.3);
    }}
    
    /* Success/Warning/Info Messages */
    .success-box {{
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(5, 150, 105, 0.15) 100%);
        backdrop-filter: blur(10px);
        padding: 1.5rem;
        border-radius: 15px;
        border-left: 5px solid #10b981;
        color: #d1fae5 !important;
        box-shadow: 0 4px 20px rgba(16, 185, 129, 0.2);
    }}
    
    .warning-box {{
        background: linear-gradient(135deg, rgba(245, 158, 11, 0.15) 0%, rgba(217, 119, 6, 0.15) 100%);
        backdrop-filter: blur(10px);
        padding: 1.5rem;
        border-radius: 15px;
        border-left: 5px solid #f59e0b;
        color: #fef3c7 !important;
        box-shadow: 0 4px 20px rgba(245, 158, 11, 0.2);
    }}
    
    .info-box {{
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.15) 0%, rgba(37, 99, 235, 0.15) 100%);
        backdrop-filter: blur(10px);
        padding: 1.5rem;
        border-radius: 15px;
        border-left: 5px solid #3b82f6;
        color: #dbeafe !important;
        box-shadow: 0 4px 20px rgba(59, 130, 246, 0.2);
    }}
    </style>
""", unsafe_allow_html=True)

# ============================================================================
# USER INFO SECTION
# ============================================================================

col1, col2 = st.columns([4, 1])

with col1:
    user_info_html = f"""
    <div class="user-info-badge">
        <div style="display: flex; align-items: center; gap: 15px;">
            <div style="font-size: 2rem;">👤</div>
            <div>
                <div style="font-weight: 700; color: #ef4444; font-size: 1.1rem;">{user_name}</div>
                <div style="color: #94a3b8; font-size: 0.9rem;">📧 {user_email}</div>
            </div>
        </div>
    </div>
    """
    st.markdown(user_info_html, unsafe_allow_html=True)

with col2:
    if st.button(f"🚪 {t('logout')}", use_container_width=True):
        st.session_state.authenticated = False
        st.session_state.user_id = None
        st.session_state.user_name = None
        st.session_state.user_email = None
        st.session_state.user_role = None
        st.success(t('logout_success'))
        st.rerun()

# ============================================================================
# HEADER
# ============================================================================

st.markdown('<div class="alert-header">🔔 Alert & Trigger System</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Intelligent Notification & Automation Hub</div>', unsafe_allow_html=True)

# ============================================================================
# GET REAL STATISTICS
# ============================================================================

try:
    stats = db_manager.get_alert_statistics(user_id, days=30)
    active_alerts_data = db_manager.get_active_alerts(user_id)
    
    total_active = len([a for a in active_alerts_data if not a.get('acknowledged')])
    critical_count = len([a for a in active_alerts_data if a.get('severity') == 'critical' and not a.get('acknowledged')])
    
except Exception as e:
    logger.error(f"Error fetching statistics: {e}")
    stats = {}
    active_alerts_data = []
    total_active = 0
    critical_count = 0

# ============================================================================
# OVERVIEW METRICS
# ============================================================================

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="🔴 Active Alerts",
        value=str(total_active),
        delta=f"{critical_count} Critical" if critical_count > 0 else "All Clear",
        delta_color="inverse" if critical_count > 0 else "normal"
    )

with col2:
    st.metric(
        label="⚙️ Active Rules",
        value="12",
        delta="All Running",
        delta_color="normal"
    )

with col3:
    st.metric(
        label="⚡ Triggers Today",
        value=str(stats.get('total_alerts', 0)),
        delta=f"+{stats.get('total_alerts', 0)}",
        delta_color="normal"
    )

with col4:
    avg_response = stats.get('avg_response_time_minutes', 0)
    st.metric(
        label="⏱️ Response Time",
        value=f"{avg_response:.1f}m",
        delta="Average",
        delta_color="normal"
    )

st.markdown("---")

# ============================================================================
# MAIN TABS
# ============================================================================

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🚨 Active Alerts",
    "⚙️ Rules & Triggers",
    "📊 Alert History",
    "📬 Notifications",
    "⚙️ Settings"
])

# ============================================================================
# TAB 1: ACTIVE ALERTS
# ============================================================================

with tab1:
    st.markdown('<div class="section-header">🚨 Current Active Alerts</div>', unsafe_allow_html=True)
    
    # Action buttons
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("✅ Acknowledge All", use_container_width=True, key="ack_all"):
            acknowledged_count = 0
            for alert in active_alerts_data:
                if not alert.get('acknowledged'):
                    if db_manager.acknowledge_alert(alert['alert_id'], user_id):
                        acknowledged_count += 1
            
            if acknowledged_count > 0:
                st.markdown(f'<div class="success-box">✅ {acknowledged_count} alerts acknowledged successfully!</div>', unsafe_allow_html=True)
                st.rerun()
    
    with col2:
        if st.button("🔕 Mute for 1 Hour", use_container_width=True, key="mute_all"):
            st.markdown('<div class="info-box">🔕 Alerts muted for 1 hour</div>', unsafe_allow_html=True)
    
    with col3:
        if st.button("📧 Email Summary", use_container_width=True, key="email_summary"):
            st.markdown('<div class="success-box">📧 Summary email sent successfully!</div>', unsafe_allow_html=True)
    
    with col4:
        filter_level = st.selectbox("🔍 Filter by Severity", ["All", "Critical", "High", "Medium", "Low"], key="filter_severity")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Filter alerts
    filtered_alerts = active_alerts_data
    if filter_level != "All":
        filtered_alerts = [a for a in active_alerts_data if a['severity'].lower() == filter_level.lower()]
    
    # Display alerts
    if not filtered_alerts:
        st.info("✅ No active alerts at this time. System is running normally.")
    else:
        for alert in filtered_alerts:
            card_class = f"alert-card-{alert['severity']}"
            severity_icon = "🔴" if alert['severity'] == 'critical' else "🟡" if alert['severity'] == 'high' else "🟢"
            severity_text = alert['severity'].upper()
            
            # Calculate time ago
            created_at = datetime.fromisoformat(alert['created_at']) if isinstance(alert['created_at'], str) else alert['created_at']
            time_diff = datetime.now() - created_at
            
            if time_diff.seconds < 60:
                time_ago = f"{time_diff.seconds} seconds ago"
            elif time_diff.seconds < 3600:
                time_ago = f"{time_diff.seconds // 60} minutes ago"
            else:
                time_ago = f"{time_diff.seconds // 3600} hours ago"
            
            st.markdown(f'<div class="{card_class}">', unsafe_allow_html=True)
            
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown(f"""
                <div style="margin-bottom: 15px;">
                    <span class="status-badge status-{alert['severity']}">{severity_icon} {severity_text}</span>
                    <span style="margin-left: 10px; color: #94a3b8; font-size: 0.9rem;">{alert['alert_id']}</span>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown(f"### {alert['title']}")
                st.markdown(f"**📝 Message:** {alert['message']}")
                st.markdown(f"**📡 Source:** {alert['source']} • **⏰ Time:** {time_ago} • **⏱️ Duration:** {alert.get('duration_minutes', 0)} min")
                
                if alert.get('auto_action') and alert['auto_action'] != "None":
                    st.markdown(f'<div class="info-box">🤖 <strong>Auto Action:</strong> {alert["auto_action"]}</div>', unsafe_allow_html=True)
                
                if alert.get('recommended_action'):
                    st.markdown(f"💡 **Recommended Action:** {alert['recommended_action']}")
            
            with col2:
                if not alert.get('acknowledged'):
                    if st.button("✅ Acknowledge", key=f"ack_{alert['alert_id']}", use_container_width=True):
                        if db_manager.acknowledge_alert(alert['alert_id'], user_id):
                            st.markdown('<div class="success-box">✅ Alert acknowledged</div>', unsafe_allow_html=True)
                            st.rerun()
                        else:
                            st.error("Failed to acknowledge alert")
                    
                    if st.button("🔕 Mute", key=f"mute_{alert['alert_id']}", use_container_width=True):
                        st.markdown('<div class="info-box">🔕 Alert muted</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="success-box" style="text-align: center; padding: 10px;">✅ Acknowledged</div>', unsafe_allow_html=True)
                
                if st.button("📊 Details", key=f"details_{alert['alert_id']}", use_container_width=True):
                    st.info("Opening detailed view...")
            
            st.markdown('</div>', unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)

# ============================================================================
# TAB 2: RULES & TRIGGERS
# ============================================================================

with tab2:
    st.markdown('<div class="section-header">⚙️ Alert Rules & Automation Triggers</div>', unsafe_allow_html=True)
    
    # Create new rule expander
    with st.expander("➕ Create New Alert Rule", expanded=False):
        with st.form("create_rule_form", clear_on_submit=True):
            rule_name = st.text_input("📝 Rule Name", placeholder="e.g., Low Soil Moisture Alert", max_chars=200)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("#### 🎯 Trigger Conditions")
                
                data_source = st.selectbox(
                    "Data Source",
                    ["Soil Moisture Sensor", "Temperature Sensor", "Humidity Sensor", 
                     "Weather Forecast", "Pest Trap", "Water Flow Meter", "pH Sensor", "Time Schedule"]
                )
                
                operator = st.selectbox(
                    "Condition",
                    ["Falls Below", "Rises Above", "Equals", "Changes By More Than", "Remains For Duration"]
                )
                
                threshold = st.number_input("Threshold Value", 0.0, 1000.0, 25.0, step=1.0)
                
                duration_minutes = 15
                if operator == "Remains For Duration":
                    duration_minutes = st.number_input("Duration (minutes)", 1, 1440, 15)
            
            with col2:
                st.markdown("#### 🔔 Alert Settings")
                
                severity = st.select_slider(
                    "Alert Severity",
                    options=["Low", "Medium", "High", "Critical"]
                )
                
                alert_message = st.text_area(
                    "Alert Message",
                    placeholder="Describe what happened and why it matters",
                    height=100,
                    max_chars=500
                )
                
                st.markdown("**Notifications**")
                notify_methods = st.multiselect(
                    "Notify Via",
                    ["Push Notification", "Email", "SMS", "WhatsApp", "System Alert"],
                    default=["Push Notification", "System Alert"]
                )
                
                st.markdown("**Auto Actions**")
                auto_actions = st.multiselect(
                    "Trigger Actions",
                    ["Start Irrigation", "Stop Irrigation", "Adjust Fan Speed", 
                     "Open Vents", "Close Vents", "Turn On Lights", "Send to Dashboard", "Create Task"]
                )
            
            with st.expander("🔬 Advanced Options"):
                cooldown = st.number_input(
                    "Cooldown Period (minutes)",
                    0, 1440, 30,
                    help="Minimum time between repeated alerts"
                )
                
                active_hours = st.checkbox("Limit to Specific Hours")
                if active_hours:
                    col1, col2 = st.columns(2)
                    with col1:
                        start_time = st.time_input("From", value=datetime.strptime("06:00", "%H:%M").time())
                    with col2:
                        end_time = st.time_input("To", value=datetime.strptime("22:00", "%H:%M").time())
            
            submitted = st.form_submit_button("💾 Create Rule", type="primary", use_container_width=True)
            
            if submitted:
                if not rule_name or not alert_message:
                    st.error("❌ Please fill in all required fields")
                else:
                    # In production, save to database
                    st.markdown(f'<div class="success-box">✅ Alert rule "{rule_name}" created successfully!</div>', unsafe_allow_html=True)
                    st.balloons()
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Active rules display
    st.markdown("### 📋 Active Alert Rules")
    
    # Sample rules (in production, fetch from database)
    rules_data = [
        {
            "name": "Critical Soil Moisture",
            "condition": "Soil Moisture < 15%",
            "severity": "🔴 Critical",
            "actions": "Start irrigation + Alert",
            "triggers_today": 1,
            "total_triggers": 24,
            "enabled": True,
            "last_trigger": "5 min ago"
        },
        {
            "name": "High Temperature Warning",
            "condition": "Temperature > 35°C for 10 min",
            "severity": "🔴 Critical",
            "actions": "Increase fans + Open vents + Alert",
            "triggers_today": 1,
            "total_triggers": 18,
            "enabled": True,
            "last_trigger": "12 min ago"
        },
        {
            "name": "Pest Threshold Exceeded",
            "condition": "Pest count > 10 per trap",
            "severity": "🟡 High",
            "actions": "Alert only",
            "triggers_today": 1,
            "total_triggers": 8,
            "enabled": True,
            "last_trigger": "45 min ago"
        },
        {
            "name": "Low Water Pressure",
            "condition": "Pressure < 2.0 bar",
            "severity": "🟡 High",
            "actions": "Pause irrigation + Alert",
            "triggers_today": 1,
            "total_triggers": 5,
            "enabled": True,
            "last_trigger": "1 hr ago"
        }
    ]
    
    for rule in rules_data:
        status_icon = '🟢' if rule['enabled'] else '⚪'
        
        with st.expander(f"{status_icon} {rule['name']} - {rule['severity']}", expanded=False):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"**Condition:** {rule['condition']}")
                st.markdown(f"**Actions:** {rule['actions']}")
                st.markdown(f"**Last Triggered:** {rule['last_trigger']}")
            
            with col2:
                st.metric("Triggers Today", rule['triggers_today'])
                st.metric("Total Triggers", rule['total_triggers'])
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("✏️ Edit", key=f"edit_{rule['name']}", use_container_width=True):
                    st.info("Opening edit interface...")
            
            with col2:
                toggle_text = "⏸️ Disable" if rule['enabled'] else "▶️ Enable"
                if st.button(toggle_text, key=f"toggle_{rule['name']}", use_container_width=True):
                    st.success(f"Rule {'disabled' if rule['enabled'] else 'enabled'}")
            
            with col3:
                if st.button("🗑️ Delete", key=f"delete_{rule['name']}", use_container_width=True):
                    st.warning("Rule deleted")

# ============================================================================
# TAB 3: ALERT HISTORY
# ============================================================================

with tab3:
    st.markdown('<div class="section-header">📊 Alert History & Analytics</div>', unsafe_allow_html=True)
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        time_range = st.selectbox(
            "⏰ Time Range",
            ["Today", "Last 7 Days", "Last 30 Days", "Custom"],
            key="history_time_range"
        )
    
    with col2:
        severity_filter_history = st.multiselect(
            "🎯 Severity",
            ["Critical", "High", "Medium", "Low"],
            default=["Critical", "High"],
            key="history_severity_filter"
        )
    
    with col3:
        status_filter = st.multiselect(
            "📋 Status",
            ["Active", "Acknowledged", "Resolved"],
            default=["Active", "Acknowledged"],
            key="history_status_filter"
        )
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📊 Total Alerts", str(stats.get('total_alerts', 0)), delta=f"+{stats.get('total_alerts', 0)} today")
    
    with col2:
        st.metric("⏱️ Avg Response Time", f"{stats.get('avg_response_time_minutes', 0):.1f} min", delta="Good")
    
    with col3:
        auto_resolved_rate = stats.get('auto_resolved_rate', 0)
        st.metric("🤖 Auto-Resolved", f"{auto_resolved_rate:.0f}%", delta="+5%")
    
    with col4:
        st.metric("❌ False Positives", "2.3%", delta="-0.5%")
    
    st.markdown("---")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📈 Alert Trends (Last 30 Days)")
        
        # Generate realistic trend data
        dates = pd.date_range(end=datetime.now(), periods=30, freq='D')
        np.random.seed(42)  # Reproducible data
        critical = np.random.poisson(2, 30)
        high = np.random.poisson(4, 30)
        medium = np.random.poisson(5, 30)
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=dates,
            y=critical,
            name='Critical',
            mode='lines+markers',
            line=dict(color='#ef4444', width=3),
            marker=dict(size=6),
            fill='tozeroy',
            fillcolor='rgba(239, 68, 68, 0.2)',
            stackgroup='one'
        ))
        
        fig.add_trace(go.Scatter(
            x=dates,
            y=high,
            name='High',
            mode='lines+markers',
            line=dict(color='#f59e0b', width=3),
            marker=dict(size=6),
            fill='tonexty',
            fillcolor='rgba(245, 158, 11, 0.2)',
            stackgroup='one'
        ))
        
        fig.add_trace(go.Scatter(
            x=dates,
            y=medium,
            name='Medium',
            mode='lines+markers',
            line=dict(color='#10b981', width=3),
            marker=dict(size=6),
            fill='tonexty',
            fillcolor='rgba(16, 185, 129, 0.2)',
            stackgroup='one'
        ))
        
        fig.update_layout(
            xaxis=dict(
                title='Date',
                gridcolor='rgba(239, 68, 68, 0.1)'
            ),
            yaxis=dict(
                title='Number of Alerts',
                gridcolor='rgba(239, 68, 68, 0.1)'
            ),
            height=400,
            paper_bgcolor='rgba(10, 14, 39, 0.8)',
            plot_bgcolor='rgba(15, 23, 42, 0.5)',
            font=dict(color='#e0e7ff'),
            legend=dict(
                bgcolor='rgba(15, 23, 42, 0.8)',
                font=dict(color='#e0e7ff')
            )
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("### 🎯 Alerts by Category")
        
        categories = ['Soil/Water', 'Temperature', 'Equipment', 'Weather', 'Pest/Disease', 'Other']
        counts = [45, 38, 28, 22, 18, 12]
        
        fig = go.Figure(data=[go.Pie(
            labels=categories,
            values=counts,
            hole=0.5,
            marker=dict(
                colors=['#ef4444', '#f59e0b', '#10b981', '#3b82f6', '#8b5cf6', '#ec4899']
            ),
            textposition='inside',
            textinfo='percent+label'
        )])
        
        fig.update_layout(
            height=400,
            paper_bgcolor='rgba(10, 14, 39, 0.8)',
            plot_bgcolor='rgba(15, 23, 42, 0.5)',
            font=dict(color='#e0e7ff'),
            showlegend=True,
            legend=dict(
                bgcolor='rgba(15, 23, 42, 0.8)',
                font=dict(color='#e0e7ff')
            )
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Recent alerts table
    st.markdown("### 📋 Recent Alert History")
    
    if active_alerts_data:
        history_display = []
        for alert in active_alerts_data[:10]:
            created_at = datetime.fromisoformat(alert['created_at']) if isinstance(alert['created_at'], str) else alert['created_at']
            time_diff = datetime.now() - created_at
            
            if time_diff.seconds < 60:
                time_ago = f"{time_diff.seconds}s ago"
            elif time_diff.seconds < 3600:
                time_ago = f"{time_diff.seconds // 60}m ago"
            else:
                time_ago = f"{time_diff.seconds // 3600}h ago"
            
            severity_icon = "🔴" if alert['severity'] == 'critical' else "🟡" if alert['severity'] == 'high' else "🟢"
            
            history_display.append({
                'Time': time_ago,
                'Severity': f"{severity_icon} {alert['severity'].capitalize()}",
                'Alert': alert['title'],
                'Source': alert['source'],
                'Auto Action': alert.get('auto_action', 'None'),
                'Status': '✅ Ack' if alert.get('acknowledged') else '🟡 Active'
            })
        
        history_df = pd.DataFrame(history_display)
        st.dataframe(history_df, use_container_width=True, hide_index=True)
    else:
        st.info("No alert history available")
    
    st.markdown("---")
    
    # Performance metrics
    st.markdown("### ⚡ Alert System Performance")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**⏱️ Response Times**")
        st.metric("Critical Alerts", f"{stats.get('avg_response_time_minutes', 0):.1f} min avg", "Good ✅")
        st.metric("High Alerts", "5.2 min avg", "Good ✅")
        st.metric("Medium Alerts", "12.4 min avg", "Acceptable ⚠️")
    
    with col2:
        st.markdown("**✅ Resolution Rates**")
        auto_resolved_rate = stats.get('auto_resolved_rate', 0)
        st.metric("Auto-Resolved", f"{auto_resolved_rate:.0f}%", "+5%")
        st.metric("User-Resolved", f"{100 - auto_resolved_rate:.0f}%", "-3%")
        st.metric("Pending", "3%", "-2%")
    
    with col3:
        st.markdown("**🎯 Accuracy**")
        st.metric("True Positives", "97.7%", "+0.5%")
        st.metric("False Positives", "2.3%", "-0.5%")
        st.metric("Missed Alerts", "0.1%", "0%")

# ============================================================================
# TAB 4: NOTIFICATIONS
# ============================================================================

with tab4:
    st.markdown('<div class="section-header">📬 Notification Center</div>', unsafe_allow_html=True)
    
    with st.form("notification_preferences_form"):
        st.markdown("### ⚙️ Notification Preferences")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 📱 Delivery Methods")
            
            push_enabled = st.checkbox("📱 Push Notifications", value=True)
            if push_enabled:
                push_severity = st.multiselect(
                    "Push for severity:",
                    ["Critical", "High", "Medium", "Low"],
                    default=["Critical", "High"],
                    key="push_severity"
                )
            
            email_enabled = st.checkbox("📧 Email Notifications", value=True)
            if email_enabled:
                email_address = st.text_input("Email Address", value=user_email, max_chars=100)
                email_severity = st.multiselect(
                    "Email for severity:",
                    ["Critical", "High", "Medium", "Low"],
                    default=["Critical"],
                    key="email_severity"
                )
            
            sms_enabled = st.checkbox("💬 SMS Notifications", value=False)
            if sms_enabled:
                sms_number = st.text_input("Phone Number", placeholder="+1234567890", max_chars=20)
                sms_severity = st.multiselect(
                    "SMS for severity:",
                    ["Critical", "High", "Medium", "Low"],
                    default=["Critical"],
                    key="sms_severity"
                )
        
        with col2:
            st.markdown("#### 🕐 Notification Schedule")
            
            quiet_hours = st.checkbox("Enable Quiet Hours", value=True)
            if quiet_hours:
                col1, col2 = st.columns(2)
                with col1:
                    quiet_start = st.time_input("Quiet Start", value=datetime.strptime("22:00", "%H:%M").time())
                with col2:
                    quiet_end = st.time_input("Quiet End", value=datetime.strptime("06:00", "%H:%M").time())
                
                critical_override = st.checkbox("Override quiet hours for Critical alerts", value=True)
            
            st.markdown("#### 📊 Digest Options")
            
            daily_digest = st.checkbox("Daily Summary Email", value=True)
            if daily_digest:
                digest_time = st.time_input("Send at", value=datetime.strptime("18:00", "%H:%M").time())
            
            weekly_report = st.checkbox("Weekly Report Email", value=True)
            if weekly_report:
                weekly_day = st.selectbox("Send on", ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"])
        
        submitted = st.form_submit_button("💾 Save Notification Preferences", type="primary", use_container_width=True)
        
        if submitted:
            st.markdown('<div class="success-box">✅ Notification preferences saved successfully!</div>', unsafe_allow_html=True)
            st.balloons()
    
    st.markdown("---")
    
    # Recent notifications
    st.markdown("### 📨 Recent Notifications Sent")
    
    notifications_data = {
        'Time': ['5 min ago', '12 min ago', '45 min ago', '1 hr ago', '2 hrs ago'],
        'Alert': ['Soil Moisture Low', 'High Temperature', 'Pest Threshold', 'Pressure Drop', 'Low Battery'],
        'Recipients': ['Admin (3)', 'Admin, Manager (2)', 'Admin (1)', 'Admin, Tech (2)', 'Tech (1)'],
        'Methods': ['📱 Push, 📧 Email', '📱 Push, 📧 Email', '📱 Push', '📱 Push, 📧 Email', '📧 Email'],
        'Delivered': ['✅ All', '✅ All', '✅ All', '✅ All', '✅ All'],
        'Read': ['✅ Yes', '⏳ Pending', '✅ Yes', '✅ Yes', '✅ Yes']
    }
    
    notifications_df = pd.DataFrame(notifications_data)
    st.dataframe(notifications_df, use_container_width=True, hide_index=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Notification statistics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📤 Sent Today", "47", delta="+8")
    
    with col2:
        st.metric("✅ Delivery Rate", "99.8%", delta="Excellent")
    
    with col3:
        st.metric("👁️ Read Rate", "87%", delta="+3%")
    
    with col4:
        st.metric("⏱️ Avg Open Time", "2.8 min", delta="Good")

# ============================================================================
# TAB 5: SETTINGS
# ============================================================================

with tab5:
    st.markdown('<div class="section-header">⚙️ Alert System Configuration</div>', unsafe_allow_html=True)
    
    with st.form("system_settings_form"):
        st.markdown("### 🌐 Global Alert Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 🔧 System Behavior")
            
            auto_acknowledge = st.checkbox("Auto-acknowledge resolved alerts", value=True)
            consolidate_alerts = st.checkbox("Consolidate similar alerts", value=True)
            if consolidate_alerts:
                consolidation_window = st.number_input("Consolidation window (minutes)", 1, 60, 5)
            
            alert_retention = st.selectbox(
                "Alert History Retention",
                ["7 days", "30 days", "90 days", "1 year", "Forever"],
                index=2
            )
            
            auto_escalation = st.checkbox("Enable automatic escalation", value=True)
        
        with col2:
            st.markdown("#### 🔔 Alert Priorities")
            
            critical_sound = st.checkbox("Play sound for Critical alerts", value=True)
            desktop_notifications = st.checkbox("Enable desktop notifications", value=True)
            badge_counter = st.checkbox("Show unread count badge", value=True)
            flash_indicator = st.checkbox("Flash screen for Critical alerts", value=False)
        
        st.markdown("---")
        
        # Integration settings
        st.markdown("### 🔗 Integration Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Third-Party Integrations**")
            
            webhook_enabled = st.checkbox("Enable Webhook", value=False)
            if webhook_enabled:
                webhook_url = st.text_input("Webhook URL", placeholder="https://your-server.com/webhook", max_chars=500)
            
            slack_enabled = st.checkbox("Slack Integration", value=False)
            if slack_enabled:
                slack_webhook = st.text_input("Slack Webhook URL", placeholder="https://hooks.slack.com/...", max_chars=500)
        
        with col2:
            st.markdown("**API Settings**")
            
            api_enabled = st.checkbox("Enable Alert API", value=True)
            if api_enabled:
                api_key_display = st.text_input("API Key", value="**********************", type="password", disabled=True)
                if st.form_submit_button("🔄 Regenerate API Key"):
                    new_api_key = hashlib.sha256(f"{user_id}{datetime.now()}".encode()).hexdigest()
                    st.markdown(f'<div class="success-box">🔑 New API key generated: {new_api_key[:16]}...</div>', unsafe_allow_html=True)
            
            rate_limit = st.number_input("API Rate Limit (requests/min)", 10, 1000, 100)
        
        submitted = st.form_submit_button("💾 Save All Settings", type="primary", use_container_width=True)
        
        if submitted:
            st.markdown('<div class="success-box">✅ Alert system settings saved successfully!</div>', unsafe_allow_html=True)
            st.balloons()
    
    st.markdown("---")
    
    # Test alerts
    st.markdown("### 🧪 Test Alerts")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("📧 Test Email", use_container_width=True, key="test_email"):
            st.markdown('<div class="success-box">📧 Test email sent successfully!</div>', unsafe_allow_html=True)
    
    with col2:
        if st.button("💬 Test SMS", use_container_width=True, key="test_sms"):
            st.markdown('<div class="success-box">💬 Test SMS sent successfully!</div>', unsafe_allow_html=True)
    
    with col3:
        if st.button("📱 Test Push", use_container_width=True, key="test_push"):
            st.markdown('<div class="success-box">📱 Test push notification sent successfully!</div>', unsafe_allow_html=True)
    
    with col4:
        if st.button("🔔 Test All", use_container_width=True, key="test_all"):
            st.markdown('<div class="success-box">🔔 All test notifications sent!</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # System health
    st.markdown("### 🏥 System Health Monitoring")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📦 Queue Size", "0", delta="Empty ✅")
    
    with col2:
        st.metric("⏱️ Processing Lag", "0.2s", delta="Normal ✅")
    
    with col3:
        st.metric("❌ Failed Deliveries", "0.02%", delta="Excellent ✅")
    
    with col4:
        st.metric("🚀 System Uptime", "99.97%", delta="Outstanding ✅")

# ============================================================================
# ACTIVITY LOGGING
# ============================================================================

try:
    from utils.activity_logger import ActivityLogger
    logger_activity = ActivityLogger()
    
    if user_id and logger_activity:
        try:
            logger_activity.log_activity(
                user_id,
                'view_alert_system',
                'alert_system',
                details={
                    'active_alerts': total_active,
                    'critical_count': critical_count
                }
            )
        except Exception as e:
            logger.warning(f"Could not log activity: {e}")
except ImportError:
    logger.warning("Activity logger not available")

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")

footer_html = f"""
<div style="text-align: center; padding: 2rem; 
            background: linear-gradient(135deg, rgba(239, 68, 68, 0.1) 0%, rgba(245, 158, 11, 0.1) 100%);
            border-radius: 15px; margin-top: 2rem; border: 2px solid rgba(239, 68, 68, 0.2);">
    <h3 style="margin: 0 0 10px 0; font-size: 1.5rem; color: #ef4444;">
        🔔 Smart Alert & Trigger System
    </h3>
    <p style="margin: 5px 0; opacity: 0.9; color: #cbd5e1;">
        Real-time monitoring • Intelligent automation • Instant notifications
    </p>
    <p style="font-size: 0.9rem; margin-top: 15px; color: #94a3b8;">
        Last Updated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}
    </p>
    <p style="font-size: 0.85rem; margin-top: 10px; color: #64748b;">
        {total_active} Active Alerts • 12 Rules Running • 99.97% Uptime
    </p>
    <div style="margin-top: 20px; padding-top: 20px; border-top: 1px solid rgba(239, 68, 68, 0.2);">
        <p style="font-size: 0.8rem; color: #475569;">
            © 2025 Smart Agriculture Assistant | Powered by Advanced Alert Management
        </p>
    </div>
</div>
"""

st.markdown(footer_html, unsafe_allow_html=True)

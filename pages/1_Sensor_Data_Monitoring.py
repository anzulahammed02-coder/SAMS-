# FILE: pages/1_Sensor_Data_Monitoring.py
# COMPLETE SENSOR MONITORING WITH VIRTUAL SENSORS - FIXED

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import sys
import os

st.set_page_config(
    page_title="Sensor Monitoring",
    page_icon="📊",
    layout="wide"
)

# Fix import path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

# ============================================================================
# AUTHENTICATION CHECK
# ============================================================================

def require_login():
    """Redirect if not authenticated"""
    if not st.session_state.get('authenticated', False):
        try:
            from utils.i18n import t
            error_msg = t('please_login')
            login_btn = t('login')
        except:
            error_msg = "Please login to access this page"
            login_btn = "Login"
        
        st.error(f"❌ {error_msg}")
        if st.button(f"🔓 {login_btn}", use_container_width=True):
            st.switch_page("pages/0_Authentication.py")
        st.stop()

require_login()

# Import utilities
try:
    from utils.virtual_sensor_simulator import virtual_sensor
    HAS_VIRTUAL_SENSOR = True
except Exception as e:
    st.warning(f"Virtual sensor not available: {e}")
    HAS_VIRTUAL_SENSOR = False

try:
    from utils.database_setup import AgricultureDatabase
    HAS_DATABASE = True
except:
    HAS_DATABASE = False

try:
    from utils.i18n import get_translator, t
    HAS_I18N = True
except:
    HAS_I18N = False
    # Fallback translation function
    def t(key):
        translations = {
            'sensor_monitoring': 'Sensor Monitoring',
            'sensor_subtitle': 'Real-time IoT Sensor Data',
            'control_panel': 'Control Panel',
            'auto_refresh': 'Auto Refresh',
            'save_database': 'Save to Database',
            'show_alerts': 'Show Alerts',
            'refresh': 'Refresh',
            'system_status': 'System Status',
            'last_updated': 'Last Updated',
            'sensor_id': 'Sensor ID',
            'current_readings': 'Current Readings',
            'temperature': 'Temperature',
            'humidity': 'Humidity',
            'soil_moisture': 'Soil Moisture',
            'light_intensity': 'Light Intensity',
            'soil_ph': 'Soil pH',
            'rainfall': 'Rainfall',
            'optimal': 'Optimal',
            'check': 'Check Required',
            'sensor_trends': 'Sensor Trends',
            'last_readings': 'Last 50 Readings',
            'logout': 'Logout',
            'logout_success': 'Logged out successfully',
            'above_optimal': 'above optimal range',
            'below_optimal': 'below optimal range',
            'value': 'Value',
            'severity': 'Severity'
        }
        return translations.get(key, key)

# Initialize translator if available
if HAS_I18N:
    translator = get_translator()
    try:
        translator.load_page_translations('sensor_monitoring')
    except:
        pass

# Initialize session state
if HAS_DATABASE and 'db' not in st.session_state:
    try:
        st.session_state.db = AgricultureDatabase(db_path="database/agriculture.db")
    except:
        st.session_state.db = None

if 'sensor_history' not in st.session_state:
    st.session_state.sensor_history = []

# ============================================================================
# MODERN CSS WITH RTL SUPPORT
# ============================================================================

language = st.session_state.get('language', 'en')
direction = 'rtl' if language == 'ar' else 'ltr'

st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');
    
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    
    html, body, [data-testid="stAppViewContainer"] {{
        direction: {direction};
        text-align: {'right' if direction == 'rtl' else 'left'};
        font-family: 'Poppins', sans-serif;
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f4c3a 100%);
        color: #f0fdf4;
    }}
    
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #1e293b 0%, #0f4c3a 100%);
        border-right: 2px solid rgba(34, 197, 94, 0.2);
    }}
    
    h1, h2, h3 {{
        color: #f0fdf4 !important;
        font-weight: 700 !important;
    }}
    
    .header-main {{
        background: linear-gradient(135deg, #2E7D32 0%, #66BB6A 50%, #1B5E20 100%);
        padding: 2.5rem 2rem;
        border-radius: 20px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(46, 125, 50, 0.3);
        border: 2px solid rgba(255, 255, 255, 0.1);
        animation: slideDown 0.6s ease;
    }}
    
    @keyframes slideDown {{
        from {{ transform: translateY(-30px); opacity: 0; }}
        to {{ transform: translateY(0); opacity: 1; }}
    }}
    
    .header-main h1 {{
        margin: 0;
        font-size: 2.8rem;
        font-weight: 700;
        color: #ffffff !important;
    }}
    
    .header-main p {{
        margin: 10px 0 0 0;
        font-size: 1.1rem;
        color: #ffffff !important;
        opacity: 0.98;
    }}
    
    .metric-card {{
        background: linear-gradient(135deg, #ffffff 0%, #f5f5f5 100%);
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.08);
        transition: all 0.3s ease;
        border-left: 5px solid;
        position: relative;
        overflow: hidden;
        animation: fadeInUp 0.5s ease;
    }}
    
    @keyframes fadeInUp {{
        from {{ transform: translateY(20px); opacity: 0; }}
        to {{ transform: translateY(0); opacity: 1; }}
    }}
    
    .metric-card:hover {{
        transform: translateY(-8px) scale(1.02);
        box-shadow: 0 15px 40px rgba(0,0,0,0.12);
    }}
    
    .metric-card.optimal {{
        border-left-color: #4CAF50;
        background: linear-gradient(135deg, #E8F5E9 0%, #F1F8E9 100%);
    }}
    
    .metric-card.optimal .metric-value {{
        color: #2E7D32;
    }}
    
    .metric-card.warning {{
        border-left-color: #FFA726;
        background: linear-gradient(135deg, #FFF3E0 0%, #FFF9C4 100%);
    }}
    
    .metric-card.warning .metric-value {{
        color: #F57C00;
    }}
    
    .metric-card.critical {{
        border-left-color: #EF5350;
        background: linear-gradient(135deg, #FFEBEE 0%, #FCE4EC 100%);
    }}
    
    .metric-card.critical .metric-value {{
        color: #C62828;
    }}
    
    .metric-icon {{
        font-size: 2.5rem;
        margin-bottom: 0.5rem;
    }}
    
    .metric-label {{
        font-size: 0.9rem;
        color: #666;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        font-weight: 600;
        margin: 0;
    }}
    
    .metric-value {{
        font-size: 2.2rem;
        font-weight: 700;
        margin: 10px 0;
    }}
    
    .metric-unit {{
        font-size: 0.85rem;
        color: #999;
        font-weight: 400;
    }}
    
    .status-badge {{
        display: inline-block;
        padding: 6px 16px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.3px;
        margin-top: 8px;
        background: rgba(0,0,0,0.05);
        color: #333;
    }}
    
    .control-panel {{
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        padding: 1.5rem;
        border-radius: 15px;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 15px rgba(0,0,0,0.08);
        border: 1px solid rgba(46, 125, 50, 0.1);
    }}
    
    .control-panel h3 {{
        margin-top: 0;
        margin-bottom: 15px;
        color: #2E7D32 !important;
        font-weight: 600;
    }}
    
    .control-panel label {{
        color: #333 !important;
        font-weight: 500 !important;
    }}
    
    .status-section {{
        background: linear-gradient(135deg, #E8F5E9 0%, #C8E6C9 100%);
        padding: 2rem;
        border-radius: 15px;
        margin: 1.5rem 0;
        border: 2px solid #A5D6A7;
        animation: fadeInUp 0.5s ease;
    }}
    
    .status-section h2 {{
        color: #1B5E20 !important;
        margin-top: 0;
    }}
    
    .status-section p {{
        color: #333 !important;
        font-weight: 500;
    }}
    
    .alert-box {{
        background: linear-gradient(135deg, #FFEBEE 0%, #FCE4EC 100%);
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 5px solid #EF5350;
        margin: 1rem 0;
        box-shadow: 0 4px 12px rgba(239, 83, 80, 0.15);
    }}
    
    .alert-box strong {{
        color: #C62828;
    }}
    
    .user-info-badge {{
        background: linear-gradient(135deg, rgba(34, 197, 94, 0.1) 0%, rgba(6, 182, 212, 0.1) 100%);
        padding: 15px 20px;
        border-radius: 15px;
        border-left: 4px solid #22c55e;
        margin-bottom: 20px;
    }}
    
    .stButton > button {{
        background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 24px !important;
        font-weight: 700 !important;
        transition: all 0.3s ease !important;
    }}
    
    .stButton > button:hover {{
        transform: translateY(-3px) !important;
        box-shadow: 0 15px 40px rgba(34, 197, 94, 0.5) !important;
    }}
</style>
""", unsafe_allow_html=True)

# ============================================================================
# USER INFO SECTION
# ============================================================================

user_name = st.session_state.get('user_name', 'User')
user_email = st.session_state.get('user_email', 'user@example.com')

col1, col2 = st.columns([4, 1])

with col1:
    user_info_html = f"""
    <div class="user-info-badge">
        <div style="display: flex; align-items: center; gap: 15px;">
            <div style="font-size: 2rem;">👤</div>
            <div>
                <div style="font-weight: 700; color: #1B5E20; font-size: 1.1rem;">{user_name}</div>
                <div style="color: #666; font-size: 0.9rem;">📧 {user_email}</div>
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
        st.success(t('logout_success'))
        st.rerun()

# ============================================================================
# HEADER
# ============================================================================

header_html = f"""
<div class="header-main">
    <h1>🌱 {t('sensor_monitoring')}</h1>
    <p>{t('sensor_subtitle')}</p>
</div>
"""
st.markdown(header_html, unsafe_allow_html=True)

# ============================================================================
# CONTROL PANEL
# ============================================================================

control_panel_html = f'<div class="control-panel"><h3>⚙️ {t("control_panel")}</h3>'
st.markdown(control_panel_html, unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns([2, 2, 2, 1])

with col1:
    auto_refresh = st.checkbox(f"🔄 {t('auto_refresh')}", value=False)

with col2:
    save_to_db = st.checkbox(f"💾 {t('save_database')}", value=True)

with col3:
    show_alerts = st.checkbox(f"🚨 {t('show_alerts')}", value=True)

with col4:
    if st.button(f"🔄 {t('refresh')}", use_container_width=True):
        st.rerun()

st.markdown('</div>', unsafe_allow_html=True)

# Auto-refresh logic
if auto_refresh:
    import time
    time.sleep(5)
    st.rerun()

# ============================================================================
# GENERATE SENSOR DATA - FIXED: Use virtual_sensor correctly
# ============================================================================

if HAS_VIRTUAL_SENSOR:
    current_reading = virtual_sensor.generate_complete_reading()
else:
    # Fallback to simple random data if virtual sensor unavailable
    import random
    current_reading = {
        'sensor_id': 'DEMO-SENSOR',
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'temperature': round(random.uniform(20, 35), 1),
        'humidity': round(random.uniform(40, 90), 1),
        'soil_moisture': round(random.uniform(30, 90), 1),
        'light_intensity': random.randint(0, 100000),
        'soil_ph': round(random.uniform(5.5, 7.5), 1),
        'rainfall': round(random.uniform(0, 10), 1),
        'soil_npk_n': round(random.uniform(20, 100), 1),
        'soil_npk_p': round(random.uniform(15, 80), 1),
        'soil_npk_k': round(random.uniform(20, 100), 1),
        'heat_index': round(random.uniform(25, 38), 1),
        'vpd': round(random.uniform(0.5, 2.5), 2)
    }

# Save to database
if save_to_db and HAS_DATABASE and st.session_state.db:
    try:
        st.session_state.db.insert_sensor_reading(current_reading)
    except Exception as e:
        pass  # Silently fail

# Add to history
st.session_state.sensor_history.append(current_reading)
if len(st.session_state.sensor_history) > 50:
    st.session_state.sensor_history.pop(0)

# ============================================================================
# CHECK STATUS - FIXED: Use virtual_sensor.check_sensor_status()
# ============================================================================

if HAS_VIRTUAL_SENSOR:
    status_info = virtual_sensor.check_sensor_status(current_reading)
    status = status_info['status']
    status_icon = '✅' if status == 'OPTIMAL' else '⚠️' if status == 'WARNING' else '❌'
    issues = status_info.get('issues', [])
    recommendations = status_info.get('recommendations', [])
else:
    # Simple fallback status check
    status = 'OPTIMAL'
    status_icon = '✅'
    issues = []
    recommendations = []

# ============================================================================
# STATUS OVERVIEW
# ============================================================================

status_html = f"""
<div class="status-section">
    <h2>{status_icon} {t('system_status')}: {status}</h2>
    <p>{t('last_updated')}: {current_reading.get('timestamp', 'N/A')} | {t('sensor_id')}: {current_reading.get('sensor_id', 'UNKNOWN')}</p>
</div>
"""
st.markdown(status_html, unsafe_allow_html=True)

# Show issues and recommendations
if show_alerts and (issues or recommendations):
    if issues:
        st.warning(f"**Issues Detected ({len(issues)}):**")
        for issue in issues:
            st.write(f"• {issue}")
    
    if recommendations:
        st.info("**Recommendations:**")
        for rec in recommendations:
            st.write(f"• {rec}")

st.markdown('<hr style="margin: 2rem 0; border: none; height: 2px; background: linear-gradient(90deg, transparent, #2E7D32, transparent);">', unsafe_allow_html=True)

# ============================================================================
# SENSOR CARDS
# ============================================================================

st.markdown(f'<h2 style="font-size: 1.8rem; color: #1B5E20; margin: 2rem 0 1rem 0; border-bottom: 3px solid #66BB6A; padding-bottom: 0.5rem;">📊 {t("current_readings")}</h2>', unsafe_allow_html=True)

row1_col1, row1_col2, row1_col3 = st.columns(3)
row2_col1, row2_col2, row2_col3 = st.columns(3)

# Temperature
with row1_col1:
    temp = current_reading.get('temperature', 0)
    temp_status = "optimal" if 20 <= temp <= 30 else "warning"
    temp_badge = f"✓ {t('optimal')}" if temp_status == "optimal" else f"⚠ {t('check')}"
    temp_card = f"""
    <div class="metric-card {temp_status}">
        <div class="metric-icon">🌡️</div>
        <p class="metric-label">{t('temperature')}</p>
        <div class="metric-value">{temp:.1f}<span class="metric-unit"> °C</span></div>
        <span class="status-badge">{temp_badge}</span>
    </div>
    """
    st.markdown(temp_card, unsafe_allow_html=True)

# Humidity
with row1_col2:
    humidity = current_reading.get('humidity', 0)
    humidity_status = "optimal" if 50 <= humidity <= 70 else "warning"
    humidity_badge = f"✓ {t('optimal')}" if humidity_status == "optimal" else f"⚠ {t('check')}"
    humidity_card = f"""
    <div class="metric-card {humidity_status}">
        <div class="metric-icon">💧</div>
        <p class="metric-label">{t('humidity')}</p>
        <div class="metric-value">{humidity:.1f}<span class="metric-unit">%</span></div>
        <span class="status-badge">{humidity_badge}</span>
    </div>
    """
    st.markdown(humidity_card, unsafe_allow_html=True)

# Soil Moisture
with row1_col3:
    moisture = current_reading.get('soil_moisture', 0)
    moisture_status = "optimal" if 60 <= moisture <= 80 else "warning"
    moisture_badge = f"✓ {t('optimal')}" if moisture_status == "optimal" else f"⚠ {t('check')}"
    moisture_card = f"""
    <div class="metric-card {moisture_status}">
        <div class="metric-icon">🌱</div>
        <p class="metric-label">{t('soil_moisture')}</p>
        <div class="metric-value">{moisture:.1f}<span class="metric-unit">%</span></div>
        <span class="status-badge">{moisture_badge}</span>
    </div>
    """
    st.markdown(moisture_card, unsafe_allow_html=True)

# Light Intensity
with row2_col1:
    light = current_reading.get('light_intensity', 0)
    light_status = "optimal" if 30000 <= light <= 80000 else "warning"
    light_badge = f"✓ {t('optimal')}" if light_status == "optimal" else f"⚠ {t('check')}"
    light_card = f"""
    <div class="metric-card {light_status}">
        <div class="metric-icon">☀️</div>
        <p class="metric-label">{t('light_intensity')}</p>
        <div class="metric-value">{light:,.0f}<span class="metric-unit"> lux</span></div>
        <span class="status-badge">{light_badge}</span>
    </div>
    """
    st.markdown(light_card, unsafe_allow_html=True)

# Soil pH
with row2_col2:
    ph = current_reading.get('soil_ph', 0)
    ph_status = "optimal" if 6.0 <= ph <= 7.5 else "warning"
    ph_badge = f"✓ {t('optimal')}" if ph_status == "optimal" else f"⚠ {t('check')}"
    ph_card = f"""
    <div class="metric-card {ph_status}">
        <div class="metric-icon">🧪</div>
        <p class="metric-label">{t('soil_ph')}</p>
        <div class="metric-value">{ph:.1f}</div>
        <span class="status-badge">{ph_badge}</span>
    </div>
    """
    st.markdown(ph_card, unsafe_allow_html=True)

# Rainfall
with row2_col3:
    rainfall = current_reading.get('rainfall', 0)
    rainfall_card = f"""
    <div class="metric-card optimal">
        <div class="metric-icon">🌧️</div>
        <p class="metric-label">{t('rainfall')}</p>
        <div class="metric-value">{rainfall:.1f}<span class="metric-unit"> mm</span></div>
        <span class="status-badge">Last Hour</span>
    </div>
    """
    st.markdown(rainfall_card, unsafe_allow_html=True)

st.markdown('<hr style="margin: 2rem 0; border: none; height: 2px; background: linear-gradient(90deg, transparent, #2E7D32, transparent);">', unsafe_allow_html=True)

# ============================================================================
# TRENDS
# ============================================================================

st.markdown(f'<h2 style="font-size: 1.8rem; color: #1B5E20; margin: 2rem 0 1rem 0; border-bottom: 3px solid #66BB6A; padding-bottom: 0.5rem;">📈 {t("sensor_trends")} ({t("last_readings")})</h2>', unsafe_allow_html=True)

if len(st.session_state.sensor_history) > 1:
    history_df = pd.DataFrame(st.session_state.sensor_history)
    history_df['reading_number'] = range(1, len(history_df) + 1)
    
    tab1, tab2, tab3 = st.tabs([
        f"🌡️ {t('temperature')} & {t('humidity')}",
        f"🌱 {t('soil_moisture')} & {t('soil_ph')}",
        f"☀️ {t('light_intensity')} & {t('rainfall')}"
    ])
    
    with tab1:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=history_df['reading_number'],
            y=history_df['temperature'],
            name=f"{t('temperature')} (°C)",
            line=dict(color='#FF6B6B', width=3),
            mode='lines+markers',
            marker=dict(size=6)
        ))
        fig.add_trace(go.Scatter(
            x=history_df['reading_number'],
            y=history_df['humidity'],
            name=f"{t('humidity')} (%)",
            line=dict(color='#4ECDC4', width=3),
            mode='lines+markers',
            marker=dict(size=6),
            yaxis='y2'
        ))
        fig.update_layout(
            xaxis=dict(title='Reading Number', gridcolor='#eee'),
            yaxis=dict(title=f"{t('temperature')} (°C)", side='left', gridcolor='#eee'),
            yaxis2=dict(title=f"{t('humidity')} (%)", overlaying='y', side='right'),
            height=450,
            hovermode='x unified',
            plot_bgcolor='rgba(240,240,240,0.5)',
            paper_bgcolor='white'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=history_df['reading_number'],
            y=history_df['soil_moisture'],
            name=f"{t('soil_moisture')} (%)",
            fill='tozeroy',
            line=dict(color='#95E1D3', width=2),
            fillcolor='rgba(149, 225, 211, 0.3)'
        ))
        fig.add_trace(go.Scatter(
            x=history_df['reading_number'],
            y=history_df['soil_ph'],
            name=t('soil_ph'),
            line=dict(color='#F38181', width=3),
            mode='lines+markers',
            marker=dict(size=6),
            yaxis='y2'
        ))
        fig.update_layout(
            xaxis=dict(title='Reading Number', gridcolor='#eee'),
            yaxis=dict(title=f"{t('soil_moisture')} (%)", side='left', gridcolor='#eee'),
            yaxis2=dict(title=t('soil_ph'), overlaying='y', side='right'),
            height=450,
            hovermode='x unified',
            plot_bgcolor='rgba(240,240,240,0.5)',
            paper_bgcolor='white'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        col1, col2 = st.columns(2)
        with col1:
            fig = px.area(
                history_df,
                x='reading_number',
                y='light_intensity',
                title=t('light_intensity'),
                labels={'light_intensity': 'Light (lux)', 'reading_number': 'Reading #'}
            )
            fig.update_traces(line_color='#FFA502', fillcolor='rgba(255, 165, 2, 0.3)')
            fig.update_layout(plot_bgcolor='rgba(240,240,240,0.5)', paper_bgcolor='white', height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.bar(
                history_df,
                x='reading_number',
                y='rainfall',
                title=t('rainfall'),
                labels={'rainfall': 'Rainfall (mm)', 'reading_number': 'Reading #'}
            )
            fig.update_traces(marker_color='#546DE5')
            fig.update_layout(plot_bgcolor='rgba(240,240,240,0.5)', paper_bgcolor='white', height=400)
            st.plotly_chart(fig, use_container_width=True)

else:
    st.info("📊 Collecting data... Refresh to see trends (minimum 2 readings required)")

# ============================================================================
# RAW DATA & STATISTICS
# ============================================================================

with st.expander("📋 View Raw Sensor Data"):
    if st.session_state.sensor_history:
        st.dataframe(
            pd.DataFrame(st.session_state.sensor_history).tail(20),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No data available yet")

with st.expander("📊 Database Statistics"):
    if HAS_DATABASE and st.session_state.db:
        try:
            stats = st.session_state.db.get_statistics()
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("📈 Total Readings", f"{stats.get('total_readings', 0):,}")
            with col2:
                st.metric("🚨 Active Alerts", stats.get('active_alerts', 0))
            with col3:
                st.metric("💦 Irrigation Events", stats.get('irrigation_events', 0))
            with col4:
                st.metric("💧 Water Used", f"{stats.get('total_water_used', 0):.1f} L")
        except Exception as e:
            st.info("Database statistics unavailable")
    else:
        st.info("Database not configured. Statistics will be available when database is set up.")

# ============================================================================
# NPK NUTRIENTS DISPLAY (Additional Feature from Virtual Sensor)
# ============================================================================

if HAS_VIRTUAL_SENSOR:
    st.markdown('<hr style="margin: 2rem 0; border: none; height: 2px; background: linear-gradient(90deg, transparent, #2E7D32, transparent);">', unsafe_allow_html=True)
    st.markdown('<h2 style="font-size: 1.8rem; color: #1B5E20; margin: 2rem 0 1rem 0; border-bottom: 3px solid #66BB6A; padding-bottom: 0.5rem;">🧪 Soil Nutrients (NPK)</h2>', unsafe_allow_html=True)
    
    npk_col1, npk_col2, npk_col3 = st.columns(3)
    
    with npk_col1:
        nitrogen = current_reading.get('soil_npk_n', 0)
        n_status = "optimal" if 40 <= nitrogen <= 80 else "warning"
        n_card = f"""
        <div class="metric-card {n_status}">
            <div class="metric-icon">🔵</div>
            <p class="metric-label">NITROGEN (N)</p>
            <div class="metric-value">{nitrogen:.1f}<span class="metric-unit"> ppm</span></div>
            <span class="status-badge">Essential for leaves</span>
        </div>
        """
        st.markdown(n_card, unsafe_allow_html=True)
    
    with npk_col2:
        phosphorus = current_reading.get('soil_npk_p', 0)
        p_status = "optimal" if 30 <= phosphorus <= 60 else "warning"
        p_card = f"""
        <div class="metric-card {p_status}">
            <div class="metric-icon">🟠</div>
            <p class="metric-label">PHOSPHORUS (P)</p>
            <div class="metric-value">{phosphorus:.1f}<span class="metric-unit"> ppm</span></div>
            <span class="status-badge">Essential for roots</span>
        </div>
        """
        st.markdown(p_card, unsafe_allow_html=True)
    
    with npk_col3:
        potassium = current_reading.get('soil_npk_k', 0)
        k_status = "optimal" if 40 <= potassium <= 80 else "warning"
        k_card = f"""
        <div class="metric-card {k_status}">
            <div class="metric-icon">🟢</div>
            <p class="metric-label">POTASSIUM (K)</p>
            <div class="metric-value">{potassium:.1f}<span class="metric-unit"> ppm</span></div>
            <span class="status-badge">Essential for fruits</span>
        </div>
        """
        st.markdown(k_card, unsafe_allow_html=True)
    
    # Derived Metrics (Heat Index & VPD)
    st.markdown('<hr style="margin: 2rem 0; border: none; height: 2px; background: linear-gradient(90deg, transparent, #2E7D32, transparent);">', unsafe_allow_html=True)
    st.markdown('<h2 style="font-size: 1.8rem; color: #1B5E20; margin: 2rem 0 1rem 0; border-bottom: 3px solid #66BB6A; padding-bottom: 0.5rem;">🔬 Derived Metrics</h2>', unsafe_allow_html=True)
    
    derived_col1, derived_col2 = st.columns(2)
    
    with derived_col1:
        heat_index = current_reading.get('heat_index', 0)
        hi_card = f"""
        <div class="metric-card optimal">
            <div class="metric-icon">🌡️</div>
            <p class="metric-label">HEAT INDEX</p>
            <div class="metric-value">{heat_index:.1f}<span class="metric-unit"> °C</span></div>
            <span class="status-badge">Feels-like Temperature</span>
        </div>
        """
        st.markdown(hi_card, unsafe_allow_html=True)
        st.caption("📚 **NOAA Heat Index Formula** - Combines temperature and humidity to calculate perceived temperature")
    
    with derived_col2:
        vpd = current_reading.get('vpd', 0)
        vpd_status = "optimal" if 0.8 <= vpd <= 1.2 else "warning"
        vpd_card = f"""
        <div class="metric-card {vpd_status}">
            <div class="metric-icon">💨</div>
            <p class="metric-label">VPD (VAPOR PRESSURE DEFICIT)</p>
            <div class="metric-value">{vpd:.2f}<span class="metric-unit"> kPa</span></div>
            <span class="status-badge">Optimal: 0.8-1.2 kPa</span>
        </div>
        """
        st.markdown(vpd_card, unsafe_allow_html=True)
        st.caption("📚 **VPD** - Critical for plant transpiration. Higher VPD = more water loss from leaves")

# ============================================================================
# FOOTER
# ============================================================================

st.markdown('<hr style="margin: 2rem 0; border: none; height: 2px; background: linear-gradient(90deg, transparent, #2E7D32, transparent);">', unsafe_allow_html=True)

footer_html = f"""
<div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #2E7D32 0%, #66BB6A 100%); color: white; border-radius: 15px; margin-top: 2rem; box-shadow: 0 8px 20px rgba(46, 125, 50, 0.2);">
    <h3 style="margin: 0 0 10px 0; font-size: 1.3rem; color: white !important;">🌾 {t('sensor_monitoring')}</h3>
    <p style="margin: 5px 0; opacity: 0.95; color: white !important;">Real-time monitoring • Data analytics • Predictive insights</p>
    <p style="font-size: 0.9rem; margin-top: 15px; color: white !important;">{t('last_updated')}: {current_reading.get('timestamp', 'N/A')}</p>
    <p style="font-size: 0.8rem; margin-top: 10px; opacity: 0.8; color: white !important;">
        {'🟢 Virtual Sensors Active' if HAS_VIRTUAL_SENSOR else '🔴 Using Fallback Data'} | 
        {'💾 Database Connected' if (HAS_DATABASE and st.session_state.db) else '⚠️ Database Offline'}
    </p>
</div>
"""
st.markdown(footer_html, unsafe_allow_html=True)

# ============================================================================
# DEBUG INFO (Only show in development)
# ============================================================================

if st.session_state.get('show_debug', False):
    with st.expander("🔧 Debug Information"):
        st.json({
            'virtual_sensor_available': HAS_VIRTUAL_SENSOR,
            'database_available': HAS_DATABASE,
            'i18n_available': HAS_I18N,
            'sensor_history_count': len(st.session_state.sensor_history),
            'current_language': language,
            'sensor_id': current_reading.get('sensor_id', 'N/A'),
            'status': status,
            'issues_count': len(issues) if HAS_VIRTUAL_SENSOR else 0
        })
        
        st.write("**Current Reading:**")
        st.json(current_reading)
        
        if HAS_VIRTUAL_SENSOR and status_info:
            st.write("**Status Info:**")
            st.json(status_info)

# FILE: pages/iot_sensor_dashboard.py
# IoT Sensor Dashboard - COMPLETE WITH TRANSLATIONS

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np
import random
import time
import sys
import os

st.set_page_config(
    page_title="IoT Sensor Dashboard",
    page_icon="🌐",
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
            st.error(f"❌ {t('please_login')}")
        except:
            st.error("❌ Please login first")
        
        if st.button("🔓 Login", use_container_width=True):
            st.switch_page("pages/0_Authentication.py")
        st.stop()

require_login()

# Import utilities
try:
    from utils.i18n import get_translator
    translator = get_translator()
    translator.load_page_translations('iot')
    
    def t(key):
        return translator.t(key)
except:
    def t(key):
        fallback = {
            'page_title': 'IoT Sensor Dashboard',
            'page_subtitle': 'Real-Time Farm Monitoring',
            'logout': 'Logout',
            'logout_success': 'Logged out successfully!',
            'back_home': 'Back to Home',
            'please_login': 'Please login first'
        }
        return fallback.get(key, key)

# ============================================================================
# DATA GENERATION FUNCTIONS
# ============================================================================

def generate_sensor_data():
    """Generate random sensor data"""
    sensor_types = ['Temperature', 'Humidity', 'Soil Moisture', 'Light', 'pH', 'EC']
    locations = ['Field A', 'Field B', 'Field C', 'Greenhouse 1', 'Greenhouse 2']
    
    sensors = []
    for i in range(20):
        location = random.choice(locations)
        sensor_type = random.choice(sensor_types)
        
        if sensor_type == 'Temperature':
            value = f"{random.uniform(25, 35):.1f}°C"
            change = f"{random.uniform(-2, 2):+.1f}°C"
        elif sensor_type == 'Humidity':
            value = f"{random.uniform(60, 80):.0f}%"
            change = f"{random.uniform(-5, 5):+.0f}%"
        elif sensor_type == 'Soil Moisture':
            value = f"{random.uniform(20, 40):.0f}%"
            change = f"{random.uniform(-3, 3):+.0f}%"
        elif sensor_type == 'Light':
            value = f"{random.uniform(500, 1000):.0f} W/m²"
            change = f"{random.uniform(-50, 50):+.0f}"
        elif sensor_type == 'pH':
            value = f"{random.uniform(6.0, 7.5):.1f}"
            change = f"{random.uniform(-0.2, 0.2):+.1f}"
        else:  # EC
            value = f"{random.uniform(0.8, 1.5):.1f} dS/m"
            change = f"{random.uniform(-0.1, 0.1):+.1f}"
        
        status = random.choice(['Normal', 'Normal', 'Normal', 'Warning'])
        
        sensors.append({
            'name': f"{sensor_type} - {location}",
            'type': sensor_type,
            'location': location,
            'value': value,
            'change': change,
            'status': status,
            'last_update': f"{random.randint(1, 60)} sec ago"
        })
    
    return sensors

# ============================================================================
# CSS STYLING
# ============================================================================

language = st.session_state.get('language', 'en')
direction = 'rtl' if language == 'ar' else 'ltr'

st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');
    
    html, body, [data-testid="stAppViewContainer"] {{
        direction: {direction};
        font-family: 'Poppins', sans-serif;
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        color: #f0fdf4;
    }}
    
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #16213e 0%, #0f3460 100%);
    }}
    
    h1, h2, h3, p, div, span, label {{
        color: #f0fdf4 !important;
    }}
    
    .header-main {{
        background: linear-gradient(135deg, #0f3460 0%, #533483 50%, #2a0845 100%);
        padding: 2.5rem 2rem;
        border-radius: 20px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(83, 52, 131, 0.3);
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
    }}
    
    .user-info-badge {{
        background: linear-gradient(135deg, rgba(83, 52, 131, 0.15) 0%, rgba(42, 8, 69, 0.15) 100%);
        padding: 15px 20px;
        border-radius: 15px;
        border-left: 4px solid #533483;
        margin-bottom: 20px;
    }}
    
    .stButton > button {{
        background: linear-gradient(135deg, #533483 0%, #7b2cbf 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 24px !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 15px rgba(83, 52, 131, 0.3) !important;
    }}
    
    .stButton > button:hover {{
        transform: translateY(-3px) !important;
        box-shadow: 0 8px 25px rgba(83, 52, 131, 0.5) !important;
    }}
    
    .stTabs [data-baseweb="tab-list"] {{
        gap: 10px;
        background: rgba(26, 26, 46, 0.8);
        padding: 10px;
        border-radius: 15px;
    }}
    
    .stTabs [data-baseweb="tab"] {{
        background: rgba(22, 33, 62, 0.6);
        color: #cbd5e1 !important;
        border-radius: 10px;
        padding: 12px 24px;
        font-weight: 600;
    }}
    
    .stTabs [aria-selected="true"] {{
        background: linear-gradient(135deg, #533483 0%, #7b2cbf 100%) !important;
        color: white !important;
        box-shadow: 0 5px 15px rgba(83, 52, 131, 0.4);
    }}
    
    [data-testid="stMetricValue"] {{
        color: #a78bfa !important;
        font-size: 2rem !important;
        font-weight: 800 !important;
    }}
    
    [data-testid="stMetricLabel"] {{
        color: #cbd5e1 !important;
    }}
</style>
""", unsafe_allow_html=True)

# ============================================================================
# USER INFO
# ============================================================================

user_name = st.session_state.get('user_name', 'User')
user_email = st.session_state.get('user_email', 'user@example.com')

col1, col2 = st.columns([4, 1])

with col1:
    st.markdown(f"""
    <div class="user-info-badge">
        <div style="display: flex; align-items: center; gap: 15px;">
            <div style="font-size: 2rem;">👤</div>
            <div>
                <div style="font-weight: 700; color: #a78bfa; font-size: 1.1rem;">{user_name}</div>
                <div style="color: #cbd5e1; font-size: 0.9rem;">📧 {user_email}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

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

st.markdown("""
<div class="header-main">
    <h1>🌐 IoT Sensor Dashboard</h1>
    <p>Real-Time Farm Monitoring</p>
</div>
""", unsafe_allow_html=True)

# ============================================================================
# CONTROLS
# ============================================================================

col1, col2, col3 = st.columns([2, 2, 1])
with col1:
    auto_refresh = st.checkbox("🔄 Auto-Refresh (5s)", value=False)
with col2:
    view_mode = st.selectbox("View Mode", ["Grid View", "List View", "Map View"])
with col3:
    if st.button("🔄 Refresh Now", use_container_width=True):
        st.rerun()

# ============================================================================
# QUICK STATS
# ============================================================================

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("📡 Active Sensors", "47", "✅ All Online")

with col2:
    st.metric("📊 Data Points/min", "564", "+12")

with col3:
    st.metric("⏱️ System Uptime", "99.8%", "+0.1%")

with col4:
    st.metric("🚨 Alerts Today", "3", "-2")

with col5:
    st.metric("🔋 Battery Health", "94%", "Good")

st.markdown("<br>", unsafe_allow_html=True)

# ============================================================================
# MAIN TABS
# ============================================================================

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Overview",
    "🌡️ Environmental",
    "💧 Irrigation",
    "🌱 Soil",
    "⚙️ System"
])

# ========== TAB 1: OVERVIEW ==========
with tab1:
    st.subheader("🎯 Real-Time Sensor Overview")
    
    # Critical alerts
    alerts = [
        {
            "sensor": "Soil Moisture - Field C",
            "status": "🔴 Critical",
            "value": "12%",
            "threshold": "25%",
            "action": "Immediate irrigation needed"
        },
        {
            "sensor": "Temperature - Greenhouse 2",
            "status": "🟡 Warning",
            "value": "38°C",
            "threshold": "35°C",
            "action": "Increase ventilation"
        },
        {
            "sensor": "Water Flow - Zone 3",
            "status": "🟡 Warning",
            "value": "8 L/min",
            "threshold": "10 L/min",
            "action": "Check for blockage"
        }
    ]
    
    if alerts:
        st.markdown("##### 🚨 Active Alerts")
        for alert in alerts:
            expander_title = f"{alert['status']} {alert['sensor']}"
            with st.expander(expander_title, expanded=True):
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown(f"**Current:** {alert['value']}")
                    st.markdown(f"**Threshold:** {alert['threshold']}")
                with col2:
                    st.markdown(f"**Recommended Action:**")
                    st.markdown(f"{alert['action']}")
                    if st.button(f"Take Action", key=f"action_{alert['sensor']}"):
                        st.success("Action initiated!")
    
    st.markdown("---")
    
    # Real-time sensor grid
    st.markdown("##### 📡 All Sensors (Real-Time)")
    
    sensors = generate_sensor_data()
    
    cols_per_row = 4
    for i in range(0, len(sensors), cols_per_row):
        cols = st.columns(cols_per_row)
        for j, sensor in enumerate(sensors[i:i+cols_per_row]):
            with cols[j]:
                status_icon = "🟢" if sensor['status'] == 'Normal' else "🟡"
                st.markdown(f"**{status_icon} {sensor['name']}**")
                st.metric(
                    label=sensor['type'],
                    value=sensor['value'],
                    delta=sensor['change']
                )
                st.caption(f"Updated: {sensor['last_update']}")
    
    # Live data stream
    st.markdown("##### 📈 Live Data Stream (Last 30 seconds)")
    
    timestamps = pd.date_range(end=datetime.now(), periods=30, freq='S')
    temp_data = np.random.uniform(28, 32, 30)
    humidity_data = np.random.uniform(60, 75, 30)
    soil_moisture = np.random.uniform(25, 35, 30)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=timestamps, y=temp_data, mode='lines',
        name='Temperature (°C)', line=dict(color='#EF553B', width=2)
    ))
    fig.add_trace(go.Scatter(
        x=timestamps, y=humidity_data, mode='lines',
        name='Humidity (%)', line=dict(color='#636EFA', width=2)
    ))
    fig.add_trace(go.Scatter(
        x=timestamps, y=soil_moisture, mode='lines',
        name='Soil Moisture (%)', line=dict(color='#00CC96', width=2)
    ))
    
    fig.update_layout(
        xaxis_title="Time",
        yaxis_title="Value",
        height=300,
        hovermode='x unified',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(22,33,62,0.5)',
        font=dict(color='#f0fdf4')
    )
    
    st.plotly_chart(fig, use_container_width=True)

# ========== TAB 2: ENVIRONMENTAL ==========
with tab2:
    st.subheader("🌡️ Environmental Monitoring")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🌡️ Temperature", "30.5°C", "+1.2°C")
    with col2:
        st.metric("💧 Humidity", "68%", "-3%")
    with col3:
        st.metric("🌬️ Wind Speed", "12 km/h", "+2 km/h")
    with col4:
        st.metric("☀️ Light Intensity", "850 W/m²", "+50 W/m²")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("##### 🌡️ Temperature Zones")
        
        zones = ['Field A', 'Field B', 'Field C', 'GH 1', 'GH 2', 'Storage']
        temps = [29.5, 30.2, 31.8, 35.2, 38.1, 22.5]
        optimal = [30, 30, 30, 32, 32, 20]
        
        fig = go.Figure()
        colors = ['#00CC96' if t <= 35 else '#EF553B' for t in temps]
        fig.add_trace(go.Bar(name='Current', x=zones, y=temps, marker_color=colors))
        fig.add_trace(go.Scatter(
            name='Optimal', x=zones, y=optimal, mode='markers',
            marker=dict(size=12, symbol='diamond', color='#636EFA')
        ))
        
        fig.update_layout(
            yaxis_title="Temperature (°C)",
            height=350,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(22,33,62,0.5)',
            font=dict(color='#f0fdf4')
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("##### 💧 Humidity Levels")
        
        humidity_vals = [65, 68, 72, 78, 82, 60]
        colors = ['#00CC96' if 60 <= h <= 80 else '#FFA15A' for h in humidity_vals]
        
        fig = go.Figure()
        fig.add_trace(go.Bar(name='Current', x=zones, y=humidity_vals, marker_color=colors))
        
        fig.add_shape(
            type="line", x0=-0.5, x1=len(zones)-0.5, y0=60, y1=60,
            line=dict(color="green", width=2, dash="dash")
        )
        fig.add_shape(
            type="line", x0=-0.5, x1=len(zones)-0.5, y0=80, y1=80,
            line=dict(color="red", width=2, dash="dash")
        )
        
        fig.update_layout(
            yaxis_title="Humidity (%)",
            height=350,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(22,33,62,0.5)',
            font=dict(color='#f0fdf4')
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # 24-hour trends
    st.markdown("##### 📊 24-Hour Environmental Trends")
    
    hours = pd.date_range(end=datetime.now(), periods=24, freq='H')
    temp_24h = 25 + 8 * np.sin(np.linspace(0, 2*np.pi, 24)) + np.random.normal(0, 1, 24)
    humidity_24h = 70 - 15 * np.sin(np.linspace(0, 2*np.pi, 24)) + np.random.normal(0, 2, 24)
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=hours, y=temp_24h,
        name='Temperature (°C)',
        yaxis='y1',
        line=dict(color='#EF553B', width=3)
    ))
    
    fig.add_trace(go.Scatter(
        x=hours, y=humidity_24h,
        name='Humidity (%)',
        yaxis='y2',
        line=dict(color='#636EFA', width=3)
    ))
    
    fig.update_layout(
        xaxis_title="Time",
        yaxis=dict(title="Temperature (°C)", side='left'),
        yaxis2=dict(title="Humidity (%)", overlaying='y', side='right'),
        height=350,
        hovermode='x unified',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(22,33,62,0.5)',
        font=dict(color='#f0fdf4')
    )
    
    st.plotly_chart(fig, use_container_width=True)

# ========== TAB 3: IRRIGATION ==========
with tab3:
    st.subheader("💧 Irrigation System Monitoring")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🗺️ Active Zones", "3 of 8", "A, C, E")
    with col2:
        st.metric("💧 Water Flow", "125 L/min", "Normal")
    with col3:
        st.metric("📊 Pressure", "2.8 bar", "Optimal")
    with col4:
        st.metric("📅 Today's Usage", "4,250 L", "+320 L")
    
    st.markdown("---")
    
    # Zone status
    st.markdown("##### 🗺️ Irrigation Zone Status")
    
    zones_data = [
        {"zone": "Zone 1 - Field A", "status": "🟢 Active", "flow": "18 L/min", "pressure": "2.8 bar", "remaining": "10 min"},
        {"zone": "Zone 2 - Field B", "status": "⚪ Idle", "flow": "0 L/min", "pressure": "-", "remaining": "-"},
        {"zone": "Zone 3 - Field C", "status": "🟢 Active", "flow": "22 L/min", "pressure": "2.9 bar", "remaining": "18 min"},
        {"zone": "Zone 4 - Field D", "status": "⚪ Idle", "flow": "0 L/min", "pressure": "-", "remaining": "-"},
    ]
    
    for zone in zones_data:
        expander_title = f"{zone['status']} {zone['zone']}"
        is_active = zone['status'] == '🟢 Active'
        with st.expander(expander_title, expanded=is_active):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown(f"**Flow Rate:** {zone['flow']}")
            with col2:
                st.markdown(f"**Pressure:** {zone['pressure']}")
            with col3:
                st.markdown(f"**Remaining:** {zone['remaining']}")
            
            if is_active:
                if st.button(f"⏸️ Pause", key=f"pause_{zone['zone']}"):
                    st.info("Zone paused")
            else:
                if st.button(f"▶️ Start", key=f"start_{zone['zone']}"):
                    st.success("Irrigation started")

# ========== TAB 4: SOIL ==========
with tab4:
    st.subheader("🌱 Soil Monitoring")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("💧 Avg Moisture", "28%", "+2%")
    with col2:
        st.metric("📊 Avg pH", "6.8", "Optimal")
    with col3:
        st.metric("⚡ Avg EC", "1.2 dS/m", "Normal")
    with col4:
        st.metric("🌡️ Avg Temp", "24°C", "+0.5°C")
    
    st.markdown("---")
    
    # Soil moisture heatmap
    st.markdown("##### 🗺️ Soil Moisture Heatmap")
    
    fields = ['Field A', 'Field B', 'Field C', 'Field D', 'Field E']
    depths = ['0-15cm', '15-30cm', '30-45cm', '45-60cm']
    
    moisture_matrix = np.random.uniform(20, 40, size=(len(fields), len(depths)))
    
    fig = go.Figure(data=go.Heatmap(
        z=moisture_matrix,
        x=depths,
        y=fields,
        colorscale='Blues',
        text=np.round(moisture_matrix, 1),
        texttemplate='%{text}%',
        textfont={"size": 12},
        colorbar=dict(title="Moisture %")
    ))
    
    fig.update_layout(
        title="Soil Moisture by Depth and Field",
        height=350,
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#f0fdf4')
    )
    
    st.plotly_chart(fig, use_container_width=True)

# ========== TAB 5: SYSTEM ==========
with tab5:
    st.subheader("⚙️ System Health")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("🔋 Battery", "94%", "Good")
    with col2:
        st.metric("📡 Signal", "85%", "Strong")
    with col3:
        st.metric("💾 Storage", "67%", "Available")
    
    st.markdown("---")
    
    system_data = pd.DataFrame({
        'Component': ['Gateway', 'Weather Station', 'Soil Sensors', 'Water Meters', 'Cameras'],
        'Status': ['🟢 Online', '🟢 Online', '🟢 Online', '🟡 Warning', '🟢 Online'],
        'Uptime': ['99.9%', '99.7%', '99.8%', '98.2%', '99.5%'],
        'Last Check': ['1 min ago', '2 min ago', '1 min ago', '5 min ago', '3 min ago']
    })
    
    st.dataframe(system_data, use_container_width=True, hide_index=True)

# ============================================================================
# SIDEBAR
# ============================================================================

with st.sidebar:
    st.markdown("### 🌐 IoT Dashboard")
    st.markdown("---")
    
    st.markdown("#### 📊 System Status")
    st.metric("Active Sensors", "47")
    st.metric("Data Rate", "564/min")
    st.metric("Uptime", "99.8%")
    
    st.markdown("---")
    
    st.markdown("#### 🚨 Recent Alerts")
    st.metric("Critical", "1")
    st.metric("Warnings", "2")
    
    st.markdown("---")
    
    if st.button(f"🏠 {t('Back Home')}", use_container_width=True):
        st.switch_page("Home.py")

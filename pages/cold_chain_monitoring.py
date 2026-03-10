# FILE: pages/cold_chain_monitoring.py
# Cold Chain Monitoring System - COMPLETE WITH TRANSLATIONS

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random
import sys
import os

st.set_page_config(
    page_title="Cold Chain Monitoring",
    page_icon="❄️",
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
    translator.load_page_translations('cold_chain')
    
    def t(key):
        return translator.t(key)
except:
    def t(key):
        fallback = {
            'page_title': 'Cold Chain Monitoring',
            'page_subtitle': 'Real-time Temperature & Humidity Monitoring',
            'logout': 'Logout',
            'logout_success': 'Logged out successfully!',
            'back_home': 'Back to Home',
        }
        return fallback.get(key, key)

# ============================================================================
# DATA GENERATION FUNCTIONS
# ============================================================================

def generate_temperature_data(hours=24):
    """Generate temperature and humidity data for the last N hours"""
    timestamps = []
    temperatures = []
    humidities = []
    base_time = datetime.now() - timedelta(hours=hours)
    base_temp = random.uniform(2, 8)
    
    for i in range(hours * 12):  # Every 5 minutes
        timestamp = base_time + timedelta(minutes=i * 5)
        temp = base_temp + random.uniform(-1, 1)
        timestamps.append(timestamp)
        temperatures.append(round(temp, 2))
        humidities.append(round(random.uniform(60, 85), 1))
    
    return pd.DataFrame({
        'timestamp': timestamps,
        'temperature': temperatures,
        'humidity': humidities
    })

def generate_cold_chain_assets():
    """Generate cold chain asset data"""
    asset_types = [
        t('refrigerated_truck'),
        t('cold_storage_room'),
        t('freezer'),
        t('refrigerated_container')
    ]
    locations = [
        t('warehouse_a'),
        t('distribution_b'),
        t('farm_storage'),
        t('processing_plant')
    ]
    assets = []
    
    for i in range(15):
        temp_range = (2, 8)
        current_temp = random.uniform(temp_range[0] - 1, temp_range[1] + 1)
        status = t('status_active') if temp_range[0] <= current_temp <= temp_range[1] else t('status_warning')
        
        assets.append({
            'asset_id': f'COLD-{1000 + i}',
            'asset_type': random.choice(asset_types),
            'location': random.choice(locations),
            'status': status,
            'current_temp': round(current_temp, 1),
            'target_temp_min': temp_range[0],
            'target_temp_max': temp_range[1],
            'humidity': random.randint(60, 85),
            'target_humidity': 75,
            'power_status': t('normal'),
            'capacity': random.randint(100, 1000),
            'current_load': random.randint(50, 900),
            'energy_consumption': round(random.uniform(50, 200), 1),
            'uptime': round(random.uniform(95, 100), 1)
        })
    
    return pd.DataFrame(assets)

def generate_shipment_data():
    """Generate shipment tracking data"""
    products = [
        t('fresh_vegetables'),
        t('frozen_fruits'),
        t('dairy_products'),
        t('seafood')
    ]
    routes = [
        t('farm_to_warehouse'),
        t('warehouse_to_distribution'),
        t('distribution_to_retail')
    ]
    shipments = []
    
    for i in range(12):
        departure = datetime.now() - timedelta(hours=random.randint(1, 48))
        status_choice = random.choice([
            t('in_transit_status'),
            t('in_transit_status'),
            t('delivered')
        ])
        
        shipments.append({
            'shipment_id': f'SHIP-{3000 + i}',
            'product': random.choice(products),
            'route': random.choice(routes),
            'departure': departure,
            'current_temp': round(random.uniform(2, 8), 1),
            'temp_violations': random.randint(0, 2),
            'status': status_choice,
            'vehicle_id': f'VEH-{random.randint(100, 999)}',
            'progress': random.randint(10, 100)
        })
    
    return pd.DataFrame(shipments)

def generate_alert_data():
    """Generate alert data"""
    alert_types = [
        t('temperature_exceeded'),
        t('humidity_alert'),
        t('door_left_open')
    ]
    alerts = []
    
    for i in range(8):
        severity_choice = random.choice([t('status_critical'), t('status_warning')])
        status_choice = random.choice(['Open', 'Acknowledged'])
        
        alerts.append({
            'alert_id': f'ALERT-{4000 + i}',
            'asset_id': f'COLD-{random.randint(1000, 1014)}',
            'alert_type': random.choice(alert_types),
            'severity': severity_choice,
            'timestamp': datetime.now() - timedelta(minutes=random.randint(1, 480)),
            'status': status_choice
        })
    
    return pd.DataFrame(alerts)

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
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f4c3a 100%);
        color: #f0fdf4;
    }}
    
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #1e293b 0%, #0f4c3a 100%);
    }}
    
    h1, h2, h3, p, div, span, label {{
        color: #f0fdf4 !important;
    }}
    
    .header-main {{
        background: linear-gradient(135deg, #2E7D32 0%, #66BB6A 50%, #1B5E20 100%);
        padding: 2.5rem 2rem;
        border-radius: 20px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(46, 125, 50, 0.3);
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
        background: linear-gradient(135deg, rgba(34, 197, 94, 0.15) 0%, rgba(6, 182, 212, 0.15) 100%);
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
        box-shadow: 0 4px 15px rgba(34, 197, 94, 0.3) !important;
    }}
    
    .stButton > button:hover {{
        transform: translateY(-3px) !important;
        box-shadow: 0 8px 25px rgba(34, 197, 94, 0.5) !important;
    }}
    
    .stTabs [data-baseweb="tab-list"] {{
        gap: 10px;
        background: rgba(15, 23, 42, 0.8);
        padding: 10px;
        border-radius: 15px;
    }}
    
    .stTabs [data-baseweb="tab"] {{
        background: rgba(30, 41, 59, 0.6);
        color: #cbd5e1 !important;
        border-radius: 10px;
        padding: 12px 24px;
        font-weight: 600;
    }}
    
    .stTabs [aria-selected="true"] {{
        background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%) !important;
        color: white !important;
        box-shadow: 0 5px 15px rgba(34, 197, 94, 0.4);
    }}
    
    [data-testid="stMetricValue"] {{
        color: #22c55e !important;
        font-size: 2rem !important;
        font-weight: 800 !important;
    }}
    
    [data-testid="stMetricLabel"] {{
        color: #cbd5e1 !important;
    }}
    
    .asset-card {{
        background: rgba(30, 41, 59, 0.4);
        padding: 15px;
        border-radius: 12px;
        border-left: 4px solid #22c55e;
        margin-bottom: 10px;
    }}
    
    .shipment-card {{
        background: rgba(30, 41, 59, 0.4);
        padding: 15px;
        border-radius: 12px;
        border-left: 4px solid #06b6d4;
        margin-bottom: 10px;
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
                <div style="font-weight: 700; color: #22c55e; font-size: 1.1rem;">{user_name}</div>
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

st.markdown(f"""
<div class="header-main">
    <h1>❄️ {t('page_title')}</h1>
    <p>{t('page_subtitle')}</p>
</div>
""", unsafe_allow_html=True)

# ============================================================================
# GENERATE DATA
# ============================================================================

if 'assets_data' not in st.session_state:
    st.session_state.assets_data = generate_cold_chain_assets()
    st.session_state.shipments_data = generate_shipment_data()
    st.session_state.alerts_data = generate_alert_data()

assets_df = st.session_state.assets_data
shipments_df = st.session_state.shipments_data
alerts_df = st.session_state.alerts_data

# ============================================================================
# QUICK STATS
# ============================================================================

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric(f"❄️ {t('total_assets')}", len(assets_df))

with col2:
    active = len(assets_df[assets_df['status'] == t('status_active')])
    st.metric(f"✅ {t('active_assets')}", active)

with col3:
    critical = len(alerts_df[alerts_df['severity'] == t('status_critical')])
    st.metric(f"🚨 {t('critical_alerts')}", critical)

with col4:
    in_transit = len(shipments_df[shipments_df['status'] == t('in_transit_status')])
    st.metric(f"🚚 {t('in_transit')}", in_transit)

with col5:
    avg_temp = assets_df['current_temp'].mean()
    st.metric(f"🌡️ {t('avg_temp')}", f"{avg_temp:.1f}°C")

st.markdown("<br>", unsafe_allow_html=True)

# ============================================================================
# MAIN TABS
# ============================================================================

tab1, tab2, tab3, tab4 = st.tabs([
    f"🏢 {t('tab_assets')}",
    f"📊 {t('tab_monitoring')}",
    f"🚚 {t('tab_shipments')}",
    f"🚨 {t('tab_alerts')}"
])

# ========== TAB 1: ASSETS OVERVIEW ==========
with tab1:
    st.subheader(f"🏢 {t('assets_title')}")
    
    # Filter options
    col1, col2, col3 = st.columns(3)
    
    with col1:
        status_filter = st.selectbox(
            t('status'),
            ['All'] + assets_df['status'].unique().tolist()
        )
    
    with col2:
        location_filter = st.selectbox(
            t('location'),
            ['All'] + assets_df['location'].unique().tolist()
        )
    
    with col3:
        asset_type_filter = st.selectbox(
            t('asset_type'),
            ['All'] + assets_df['asset_type'].unique().tolist()
        )
    
    # Filter data
    filtered_assets = assets_df.copy()
    if status_filter != 'All':
        filtered_assets = filtered_assets[filtered_assets['status'] == status_filter]
    if location_filter != 'All':
        filtered_assets = filtered_assets[filtered_assets['location'] == location_filter]
    if asset_type_filter != 'All':
        filtered_assets = filtered_assets[filtered_assets['asset_type'] == asset_type_filter]
    
    st.markdown(f"**{t('showing')} {len(filtered_assets)} / {len(assets_df)} {t('total_assets')}**")
    st.markdown("---")
    
    # Display assets
    for idx, asset in filtered_assets.iterrows():
        temp_ok = asset['target_temp_min'] <= asset['current_temp'] <= asset['target_temp_max']
        temp_icon = "🟢" if temp_ok else "🔴"
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"**{asset['asset_id']}**")
            st.caption(f"{t('asset_type')}: {asset['asset_type']}")
        
        with col2:
            st.markdown(f"{temp_icon} **{asset['current_temp']}°C**")
            st.caption(f"{t('target_range')}: {asset['target_temp_min']}-{asset['target_temp_max']}°C")
        
        with col3:
            st.markdown(f"📍 **{asset['location']}**")
            st.caption(f"{t('humidity')}: {asset['humidity']}%")
        
        with col4:
            st.markdown(f"⚡ **{asset['uptime']}%**")
            st.caption(f"{t('status')}: {asset['status']}")
        
        st.markdown("---")

# ========== TAB 2: REAL-TIME MONITORING ==========
with tab2:
    st.subheader(f"📊 {t('monitoring_title')}")
    
    selected_asset = st.selectbox(t('select_asset'), assets_df['asset_id'].tolist())
    asset_details = assets_df[assets_df['asset_id'] == selected_asset].iloc[0]
    
    st.markdown(f"### {t('current_readings')}")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(f"🌡️ {t('current_temp')}", f"{asset_details['current_temp']}°C")
    
    with col2:
        st.metric(f"💧 {t('humidity')}", f"{asset_details['humidity']}%")
    
    with col3:
        st.metric(f"⚡ {t('uptime')}", f"{asset_details['uptime']}%")
    
    with col4:
        st.metric(f"🔋 {t('power_status')}", asset_details['power_status'])
    
    st.markdown("---")
    
    # Temperature trend chart
    st.markdown(f"### {t('temperature_trend')}")
    temp_history = generate_temperature_data(24)
    
    fig_temp = go.Figure()
    fig_temp.add_trace(go.Scatter(
        x=temp_history['timestamp'],
        y=temp_history['temperature'],
        mode='lines',
        name=t('temperature'),
        line=dict(color='#22c55e', width=3),
        fill='tozeroy',
        fillcolor='rgba(34, 197, 94, 0.2)'
    ))
    
    fig_temp.add_hline(
        y=asset_details['target_temp_max'],
        line_dash="dash",
        line_color="red",
        annotation_text=t('max_temp')
    )
    fig_temp.add_hline(
        y=asset_details['target_temp_min'],
        line_dash="dash",
        line_color="red",
        annotation_text=t('min_temp')
    )
    
    fig_temp.update_layout(
        xaxis_title=t('time'),
        yaxis_title=t('temp_celsius'),
        height=400,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(15,23,42,0.5)',
        font=dict(color='#f0fdf4'),
        hovermode='x unified'
    )
    
    st.plotly_chart(fig_temp, use_container_width=True)
    
    # Humidity trend chart
    st.markdown(f"### {t('humidity_trend')}")
    
    fig_humidity = go.Figure()
    fig_humidity.add_trace(go.Scatter(
        x=temp_history['timestamp'],
        y=temp_history['humidity'],
        mode='lines',
        name=t('humidity'),
        line=dict(color='#06b6d4', width=3),
        fill='tozeroy',
        fillcolor='rgba(6, 182, 212, 0.2)'
    ))
    
    fig_humidity.add_hline(
        y=asset_details['target_humidity'],
        line_dash="dash",
        line_color="orange",
        annotation_text=t('target')
    )
    
    fig_humidity.update_layout(
        xaxis_title=t('time'),
        yaxis_title=t('humidity_percent'),
        height=400,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(15,23,42,0.5)',
        font=dict(color='#f0fdf4'),
        hovermode='x unified'
    )
    
    st.plotly_chart(fig_humidity, use_container_width=True)

# ========== TAB 3: SHIPMENT TRACKING ==========
with tab3:
    st.subheader(f"🚚 {t('shipments_title')}")
    
    # Filter options
    col1, col2 = st.columns(2)
    
    with col1:
        shipment_status_filter = st.selectbox(
            t('status'),
            ['All'] + shipments_df['status'].unique().tolist(),
            key='shipment_status'
        )
    
    with col2:
        product_filter = st.selectbox(
            t('product'),
            ['All'] + shipments_df['product'].unique().tolist()
        )
    
    # Filter shipments
    filtered_shipments = shipments_df.copy()
    if shipment_status_filter != 'All':
        filtered_shipments = filtered_shipments[filtered_shipments['status'] == shipment_status_filter]
    if product_filter != 'All':
        filtered_shipments = filtered_shipments[filtered_shipments['product'] == product_filter]
    
    st.markdown(f"**{t('showing')} {len(filtered_shipments)} / {len(shipments_df)} {t('tab_shipments')}**")
    st.markdown("---")
    
    # Display shipments
    for idx, ship in filtered_shipments.iterrows():
        temp_ok = ship['temp_violations'] == 0
        temp_icon = "🟢" if temp_ok else "🔴"
        
        # Progress bar color
        if ship['progress'] >= 75:
            progress_color = "#22c55e"
        elif ship['progress'] >= 50:
            progress_color = "#f59e0b"
        else:
            progress_color = "#06b6d4"
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"**{ship['shipment_id']}**")
            st.caption(f"{t('product')}: {ship['product']}")
        
        with col2:
            st.markdown(f"{temp_icon} **{ship['current_temp']}°C**")
            st.caption(f"{t('violations')}: {ship['temp_violations']}")
        
        with col3:
            st.markdown(f"📍 **{ship['route']}**")
            st.caption(f"{t('vehicle')}: {ship['vehicle_id']}")
        
        with col4:
            st.markdown(f"**{ship['progress']}%** {t('progress')}")
            st.progress(ship['progress'] / 100)
            st.caption(f"{t('status')}: {ship['status']}")
        
        st.markdown("---")

# ========== TAB 4: ALERTS ==========
with tab4:
    st.subheader(f"🚨 {t('tab_alerts')}")
    
    # Filter options
    col1, col2 = st.columns(2)
    
    with col1:
        severity_filter = st.selectbox(
            t('severity'),
            ['All'] + alerts_df['severity'].unique().tolist()
        )
    
    with col2:
        alert_status_filter = st.selectbox(
            t('status'),
            ['All', 'Open', 'Acknowledged'],
            key='alert_status'
        )
    
    # Filter alerts
    filtered_alerts = alerts_df.copy()
    if severity_filter != 'All':
        filtered_alerts = filtered_alerts[filtered_alerts['severity'] == severity_filter]
    if alert_status_filter != 'All':
        filtered_alerts = filtered_alerts[filtered_alerts['status'] == alert_status_filter]
    
    st.markdown(f"**{t('showing')} {len(filtered_alerts)} / {len(alerts_df)} {t('tab_alerts')}**")
    st.markdown("---")
    
    # Display alerts
    for idx, alert in filtered_alerts.iterrows():
        severity_color = "#ef4444" if alert['severity'] == t('status_critical') else "#f59e0b"
        severity_icon = "🔴" if alert['severity'] == t('status_critical') else "🟡"
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"**{alert['alert_id']}**")
            st.caption(f"{t('asset_id')}: {alert['asset_id']}")
        
        with col2:
            st.markdown(f"{severity_icon} **{alert['alert_type']}**")
            st.caption(f"{t('severity')}: {alert['severity']}")
        
        with col3:
            time_diff = datetime.now() - alert['timestamp']
            hours_ago = int(time_diff.total_seconds() / 3600)
            st.markdown(f"🕐 **{hours_ago}h ago**")
            st.caption(alert['timestamp'].strftime('%Y-%m-%d %H:%M'))
        
        with col4:
            status_icon = "🟢" if alert['status'] == 'Acknowledged' else "🔴"
            st.markdown(f"{status_icon} **{alert['status']}**")
            if alert['status'] == 'Open':
                if st.button(t('acknowledge'), key=f"ack_{alert['alert_id']}"):
                    st.success(f"Alert {alert['alert_id']} acknowledged!")
        
        st.markdown("---")

# ============================================================================
# SIDEBAR - DETAILED INFO
# ============================================================================

with st.sidebar:
    st.markdown(f"### ❄️ {t('page_title')}")
    st.markdown("---")
    
    # Quick Stats
    st.markdown(f"#### 📊 {t('tab_analytics')}")
    st.metric(t('total_assets'), len(assets_df))
    st.metric(t('active_shipments'), len(shipments_df[shipments_df['status'] == t('in_transit_status')]))
    st.metric(t('open_alerts'), len(alerts_df[alerts_df['status'] == 'Open']))
    
    st.markdown("---")
    
    # Temperature distribution
    st.markdown(f"#### 🌡️ {t('temperature')} {t('average')}")
    avg_temp = assets_df['current_temp'].mean()
    min_temp = assets_df['current_temp'].min()
    max_temp = assets_df['current_temp'].max()
    
    st.metric(t('avg_temp_value'), f"{avg_temp:.1f}°C")
    st.caption(f"{t('min_temp')}: {min_temp:.1f}°C")
    st.caption(f"{t('max_temp')}: {max_temp:.1f}°C")
    
    st.markdown("---")
    
    # Refresh button
    if st.button(f"🔄 {t('refresh')}", use_container_width=True):
        st.session_state.assets_data = generate_cold_chain_assets()
        st.session_state.shipments_data = generate_shipment_data()
        st.session_state.alerts_data = generate_alert_data()
        st.rerun()
    
    # Back to home
    if st.button(f"🏠 {t('back_home')}", use_container_width=True):
        st.switch_page("Home.py")

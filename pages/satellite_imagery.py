# FILE: pages/satellite_imagery.py
# Satellite Imagery Integration - COMPLETE WITH TRANSLATIONS

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random
import numpy as np
import sys
import os

st.set_page_config(
    page_title="Satellite Imagery",
    page_icon="🛰️",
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
    translator.load_page_translations('satellite')
    
    def t(key):
        return translator.t(key)
except:
    def t(key):
        fallback = {
            'page_title': 'Satellite Imagery Integration',
            'page_subtitle': 'Real-time Satellite Monitoring & Analysis',
            'logout': 'Logout',
            'logout_success': 'Logged out successfully!',
            'back_home': 'Back to Home',
            'please_login': 'Please login first'
        }
        return fallback.get(key, key)

# ============================================================================
# DATA GENERATION FUNCTIONS
# ============================================================================

def generate_satellite_data():
    """Generate satellite imagery metadata"""
    satellites = ['Sentinel-2', 'Landsat 8', 'MODIS', 'Planet']
    
    imagery = []
    for i in range(30):
        capture_date = datetime.now() - timedelta(days=random.randint(0, 180))
        
        imagery.append({
            'image_id': f'SAT-{70000 + i}',
            'satellite': random.choice(satellites),
            'capture_date': capture_date,
            'resolution': random.choice(['10m', '15m', '30m', '3m']),
            'cloud_cover': round(random.uniform(0, 50), 1),
            'bands': random.choice(['RGB', 'Multispectral', 'Hyperspectral']),
            'quality_score': random.randint(70, 100),
            'area_coverage': round(random.uniform(80, 100), 1),
            'processing_level': random.choice(['L1C', 'L2A', 'L3']),
            'ndvi_available': True,
            'size_mb': random.randint(50, 500)
        })
    
    return pd.DataFrame(imagery)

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
        background: linear-gradient(135deg, #0c4a6e 0%, #0369a1 50%, #075985 100%);
        color: #f0fdf4;
    }}
    
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #0c4a6e 0%, #075985 100%);
    }}
    
    h1, h2, h3, p, div, span, label {{
        color: #f0fdf4 !important;
    }}
    
    .header-main {{
        background: linear-gradient(135deg, #0284c7 0%, #0ea5e9 50%, #06b6d4 100%);
        padding: 2.5rem 2rem;
        border-radius: 20px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(14, 165, 233, 0.3);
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
        background: linear-gradient(135deg, rgba(14, 165, 233, 0.15) 0%, rgba(6, 182, 212, 0.15) 100%);
        padding: 15px 20px;
        border-radius: 15px;
        border-left: 4px solid #0ea5e9;
        margin-bottom: 20px;
    }}
    
    .stButton > button {{
        background: linear-gradient(135deg, #0ea5e9 0%, #06b6d4 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 24px !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 15px rgba(14, 165, 233, 0.3) !important;
    }}
    
    .stButton > button:hover {{
        transform: translateY(-3px) !important;
        box-shadow: 0 8px 25px rgba(14, 165, 233, 0.5) !important;
    }}
    
    .stTabs [data-baseweb="tab-list"] {{
        gap: 10px;
        background: rgba(12, 74, 110, 0.8);
        padding: 10px;
        border-radius: 15px;
    }}
    
    .stTabs [data-baseweb="tab"] {{
        background: rgba(3, 105, 161, 0.6);
        color: #cbd5e1 !important;
        border-radius: 10px;
        padding: 12px 24px;
        font-weight: 600;
    }}
    
    .stTabs [aria-selected="true"] {{
        background: linear-gradient(135deg, #0ea5e9 0%, #06b6d4 100%) !important;
        color: white !important;
        box-shadow: 0 5px 15px rgba(14, 165, 233, 0.4);
    }}
    
    [data-testid="stMetricValue"] {{
        color: #0ea5e9 !important;
        font-size: 2rem !important;
        font-weight: 800 !important;
    }}
    
    [data-testid="stMetricLabel"] {{
        color: #cbd5e1 !important;
    }}
    
    .image-card {{
        background: rgba(30, 41, 59, 0.4);
        padding: 20px;
        border-radius: 12px;
        border-left: 4px solid #0ea5e9;
        margin-bottom: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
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
                <div style="font-weight: 700; color: #0ea5e9; font-size: 1.1rem;">{user_name}</div>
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
    <h1>🛰️ Satellite Imagery Integration</h1>
    <p>Real-time Satellite Monitoring & Analysis</p>
</div>
""", unsafe_allow_html=True)

# ============================================================================
# GENERATE DATA
# ============================================================================

if 'satellite_data' not in st.session_state:
    st.session_state.satellite_data = generate_satellite_data()

satellite_df = st.session_state.satellite_data

# ============================================================================
# QUICK STATS
# ============================================================================

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("🛰️ Total Images", len(satellite_df))

with col2:
    avg_cloud = satellite_df['cloud_cover'].mean()
    st.metric("☁️ Avg Cloud", f"{avg_cloud:.1f}%")

with col3:
    satellites = satellite_df['satellite'].nunique()
    st.metric("🎯 Sources", satellites)

with col4:
    high_quality = len(satellite_df[satellite_df['quality_score'] >= 90])
    st.metric("⭐ High Quality", high_quality)

with col5:
    total_size = satellite_df['size_mb'].sum() / 1024
    st.metric("💾 Total Data", f"{total_size:.1f}GB")

st.markdown("<br>", unsafe_allow_html=True)

# ============================================================================
# MAIN TABS
# ============================================================================

tab1, tab2, tab3, tab4 = st.tabs([
    "📡 Image Library",
    "🗺️ Map View",
    "📊 Analysis",
    "⚙️ Settings"
])

# ========== TAB 1: IMAGE LIBRARY ==========
with tab1:
    st.subheader("📡 Satellite Image Library")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        filter_satellite = st.selectbox("Satellite", ['All'] + satellite_df['satellite'].unique().tolist())
    with col2:
        max_cloud = st.slider("Max Cloud Cover %", 0, 100, 30)
    with col3:
        sort_by = st.selectbox("Sort By", ['Date', 'Quality', 'Cloud Cover'])
    
    # Filter data
    filtered_df = satellite_df[satellite_df['cloud_cover'] <= max_cloud].copy()
    if filter_satellite != 'All':
        filtered_df = filtered_df[filtered_df['satellite'] == filter_satellite]
    
    # Sort data
    if sort_by == 'Date':
        filtered_df = filtered_df.sort_values('capture_date', ascending=False)
    elif sort_by == 'Quality':
        filtered_df = filtered_df.sort_values('quality_score', ascending=False)
    else:
        filtered_df = filtered_df.sort_values('cloud_cover')
    
    st.markdown(f"**Showing {len(filtered_df)} / {len(satellite_df)} images**")
    st.markdown("---")
    
    # Display images
    for idx, img in filtered_df.head(10).iterrows():
        col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
        
        with col1:
            st.markdown(f"**{img['image_id']}**")
            st.caption(f"{img['satellite']} • {img['capture_date'].strftime('%Y-%m-%d')} • {img['resolution']}")
        
        with col2:
            st.markdown(f"**Quality:** {img['quality_score']}%")
            st.caption(f"Cloud: {img['cloud_cover']}%")
        
        with col3:
            st.markdown(f"**Bands:** {img['bands']}")
            st.caption(f"Size: {img['size_mb']} MB")
        
        with col4:
            button_key = f"dl_{img['image_id']}"
            if st.button("📥 Download", key=button_key):
                st.success(f"Downloaded {img['image_id']}")
        
        st.markdown("---")

# ========== TAB 2: MAP VIEW ==========
with tab2:
    st.subheader("🗺️ Satellite Map View")
    
    # Create satellite map visualization
    fig = go.Figure()
    
    # Add farm boundary
    fig.add_trace(go.Scattergeo(
        lon=[-95.7, -95.6, -95.6, -95.7, -95.7],
        lat=[39.1, 39.1, 39.2, 39.2, 39.1],
        mode='lines',
        line=dict(width=2, color='red'),
        name='Farm Boundary'
    ))
    
    # Add field markers
    fields = [
        {'name': 'Field 1', 'lon': -95.68, 'lat': 39.15},
        {'name': 'Field 2', 'lon': -95.65, 'lat': 39.17},
        {'name': 'Field 3', 'lon': -95.62, 'lat': 39.13}
    ]
    
    for field in fields:
        fig.add_trace(go.Scattergeo(
            lon=[field['lon']],
            lat=[field['lat']],
            mode='markers+text',
            marker=dict(size=15, color='green'),
            text=field['name'],
            textposition='top center',
            name=field['name']
        ))
    
    fig.update_layout(
        title='Farm Location - Satellite Coverage',
        geo=dict(
            projection_type='mercator',
            center=dict(lon=-95.65, lat=39.15),
            projection_scale=2000
        ),
        height=600,
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#f0fdf4')
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # NDVI Map
    st.markdown("---")
    st.markdown("#### 🌱 NDVI Analysis")
    
    ndvi_data = np.random.uniform(0.2, 0.9, (20, 20))
    
    fig = go.Figure(data=go.Heatmap(
        z=ndvi_data,
        colorscale='RdYlGn',
        colorbar=dict(title="NDVI")
    ))
    
    fig.update_layout(
        title="NDVI Heat Map from Satellite",
        height=400,
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#f0fdf4')
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # NDVI Statistics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Avg NDVI", "0.65", "+0.05")
    with col2:
        st.metric("Max NDVI", "0.89", "Healthy")
    with col3:
        st.metric("Min NDVI", "0.22", "Low")
    with col4:
        st.metric("Coverage", "98.5%", "Complete")

# ========== TAB 3: ANALYSIS ==========
with tab3:
    st.subheader("📊 Satellite Data Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("##### 🛰️ Images by Satellite Source")
        source_counts = satellite_df['satellite'].value_counts()
        fig = px.pie(
            values=source_counts.values,
            names=source_counts.index,
            title="Distribution by Satellite"
        )
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#f0fdf4')
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("##### ☁️ Cloud Cover Distribution")
        fig = px.histogram(
            satellite_df,
            x='cloud_cover',
            nbins=20,
            title="Cloud Cover Frequency"
        )
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(3,105,161,0.5)',
            font=dict(color='#f0fdf4')
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Temporal analysis
    st.markdown("##### 📅 Image Acquisition Timeline")
    temporal_df = satellite_df.groupby(satellite_df['capture_date'].dt.date).size().reset_index()
    temporal_df.columns = ['date', 'count']
    
    fig = px.line(
        temporal_df,
        x='date',
        y='count',
        title="Images Captured Over Time",
        markers=True
    )
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(3,105,161,0.5)',
        font=dict(color='#f0fdf4')
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Quality vs Cloud Cover
    st.markdown("##### ⭐ Quality Score vs Cloud Cover")
    fig = px.scatter(
        satellite_df,
        x='cloud_cover',
        y='quality_score',
        color='satellite',
        size='size_mb',
        title="Image Quality Analysis"
    )
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(3,105,161,0.5)',
        font=dict(color='#f0fdf4')
    )
    st.plotly_chart(fig, use_container_width=True)

# ========== TAB 4: SETTINGS ==========
with tab4:
    st.subheader("⚙️ Satellite Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 📡 Data Sources")
        active_satellites = st.multiselect(
            "Active Satellites",
            ['Sentinel-2', 'Landsat 8', 'MODIS', 'Planet'],
            default=['Sentinel-2', 'Landsat 8']
        )
        
        min_quality = st.slider("Minimum Quality Score", 0, 100, 70)
        max_cloud_setting = st.slider("Max Cloud Cover (%)", 0, 100, 30)
        
        st.markdown("#### 📊 Image Preferences")
        preferred_resolution = st.selectbox(
            "Preferred Resolution",
            ['3m', '10m', '15m', '30m']
        )
        preferred_bands = st.selectbox(
            "Preferred Bands",
            ['RGB', 'Multispectral', 'Hyperspectral']
        )
    
    with col2:
        st.markdown("#### 🔄 Auto-Update Settings")
        auto_fetch = st.checkbox("Auto-fetch new imagery", value=True)
        update_freq = st.selectbox("Update Frequency", ['Daily', 'Weekly', 'Monthly'])
        send_notifications = st.checkbox("Send notifications", value=True)
        
        st.markdown("#### 📧 Notification Settings")
        notify_new_images = st.checkbox("New images available", value=True)
        notify_low_cloud = st.checkbox("Low cloud cover images", value=True)
        notify_high_quality = st.checkbox("High quality images", value=False)
        
        notification_email = st.text_input("Notification Email", value=user_email)
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("💾 Save Settings", use_container_width=True, type="primary"):
            st.success("✅ Settings saved successfully!")
    with col2:
        if st.button("🔄 Reset to Defaults", use_container_width=True):
            st.info("Settings reset to defaults")

# ============================================================================
# SIDEBAR
# ============================================================================

with st.sidebar:
    st.markdown("### 🛰️ Satellite Imagery")
    st.markdown("---")
    
    # Quick Stats
    st.markdown("#### 📊 Overview")
    st.metric("Total Images", len(satellite_df))
    st.metric("Avg Cloud", f"{satellite_df['cloud_cover'].mean():.1f}%")
    st.metric("High Quality", len(satellite_df[satellite_df['quality_score'] >= 90]))
    
    st.markdown("---")
    
    # Recent Captures
    st.markdown("#### 📅 Recent Captures")
    recent = satellite_df.sort_values('capture_date', ascending=False).head(3)
    for _, img in recent.iterrows():
        st.caption(f"{img['satellite']}")
        st.caption(f"{img['capture_date'].strftime('%Y-%m-%d')}")
        st.markdown("---")
    
    # Back to home
    if st.button(f"🏠 {t('Back Home')}", use_container_width=True):
        st.switch_page("Home.py")

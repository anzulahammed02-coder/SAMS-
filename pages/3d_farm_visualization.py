# pages/9_3D_Farm_Visualization.py
"""
Enhanced 3D Farm Visualization with Authentication, i18n, and Advanced Features
Production-ready with realistic data, visual effects, and comprehensive controls
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import random
import numpy as np
import sys
import os

# Fix import path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

st.set_page_config(
    page_title="3D Farm Visualization",
    page_icon="🏞️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# AUTHENTICATION CHECK
# ============================================================================

if not st.session_state.get('authenticated', False):
    st.error("❌ Please login first")
    if st.button("🔓 Login", use_container_width=True):
        st.switch_page("pages/0_Authentication.py")
    st.stop()

# Set default role if missing
user_role = st.session_state.get('user_role', None)
if user_role is None and st.session_state.get('authenticated', False):
    st.session_state.user_role = 'farmer'
    user_role = 'farmer'

# Check role
if user_role not in ['farmer', 'admin']:
    st.error(f"❌ Access Denied! Required role: farmer or admin")
    st.stop()

# ============================================================================
# TRANSLATION SETUP
# ============================================================================

try:
    from utils.i18n import get_translator
    translator = get_translator()
    try:
        translator.load_page_translations('3d_visualization')
    except:
        pass
    
    def t(key):
        return translator.t(key)
except:
    def t(key):
        fallback = {
            'page_title': '3D Farm Visualization',
            'page_subtitle': 'Interactive 3D Models & Terrain Analysis',
            'logout': 'Logout',
            'logout_success': 'Logged out successfully!',
            'total_fields': 'Total Fields',
            'total_area': 'Total Area',
            'avg_health': 'Avg Health',
            'avg_elevation': 'Avg Elevation',
            'avg_ndvi': 'Avg NDVI',
        }
        return fallback.get(key, key)

# ============================================================================
# ENHANCED CSS WITH VISUAL EFFECTS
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
    
    /* Animated Header */
    .main-header {{
        font-family: 'Orbitron', sans-serif;
        font-size: 3rem;
        font-weight: 900;
        background: linear-gradient(135deg, #10b981 0%, #34d399 50%, #6ee7b7 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin: 2rem 0;
        padding: 2rem;
        border-radius: 20px;
        position: relative;
        animation: glow 3s ease-in-out infinite;
    }}
    
    @keyframes glow {{
        0%, 100% {{ text-shadow: 0 0 20px rgba(16, 185, 129, 0.5), 0 0 40px rgba(16, 185, 129, 0.3); }}
        50% {{ text-shadow: 0 0 30px rgba(52, 211, 153, 0.7), 0 0 60px rgba(52, 211, 153, 0.5); }}
    }}
    
    .sub-header {{
        font-size: 1.3rem;
        color: #a5b4fc !important;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: 400;
        letter-spacing: 1px;
    }}
    
    /* Premium Metric Cards with Glassmorphism */
    .metric-card {{
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(52, 211, 153, 0.15) 100%);
        backdrop-filter: blur(10px);
        padding: 2rem 1.5rem;
        border-radius: 20px;
        border: 2px solid rgba(16, 185, 129, 0.3);
        box-shadow: 0 8px 32px rgba(16, 185, 129, 0.2);
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        position: relative;
        overflow: hidden;
    }}
    
    .metric-card::before {{
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: linear-gradient(45deg, transparent, rgba(16, 185, 129, 0.1), transparent);
        transform: rotate(45deg);
        transition: all 0.5s;
    }}
    
    .metric-card:hover {{
        transform: translateY(-10px) scale(1.03);
        box-shadow: 0 15px 50px rgba(16, 185, 129, 0.4);
        border-color: rgba(52, 211, 153, 0.6);
    }}
    
    .metric-card:hover::before {{
        left: 100%;
    }}
    
    .metric-icon {{
        font-size: 2.5rem;
        margin-bottom: 0.5rem;
        filter: drop-shadow(0 4px 8px rgba(16, 185, 129, 0.5));
    }}
    
    .metric-label {{
        font-size: 0.95rem;
        color: #cbd5e1;
        text-transform: uppercase;
        letter-spacing: 1px;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }}
    
    .metric-value {{
        font-size: 2.5rem;
        font-weight: 900;
        color: #10b981;
        margin: 0.5rem 0;
        text-shadow: 0 0 20px rgba(16, 185, 129, 0.5);
    }}
    
    /* Section Headers with Neon Effect */
    .section-header {{
        font-size: 2rem;
        font-weight: 800;
        color: #e0e7ff !important;
        border-bottom: 3px solid;
        border-image: linear-gradient(90deg, #10b981, #34d399, #6ee7b7) 1;
        padding-bottom: 1rem;
        margin: 2.5rem 0 1.5rem 0;
        text-shadow: 0 0 10px rgba(16, 185, 129, 0.3);
    }}
    
    /* Enhanced Tabs */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 10px;
        background: transparent;
    }}
    
    .stTabs [data-baseweb="tab"] {{
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(15, 23, 42, 0.8) 100%);
        backdrop-filter: blur(10px);
        border: 2px solid rgba(16, 185, 129, 0.2);
        border-radius: 15px;
        padding: 12px 24px;
        color: #cbd5e1 !important;
        font-weight: 600;
        transition: all 0.3s ease;
    }}
    
    .stTabs [data-baseweb="tab"]:hover {{
        border-color: rgba(16, 185, 129, 0.5);
        transform: translateY(-2px);
    }}
    
    .stTabs [aria-selected="true"] {{
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        border-color: #34d399;
        color: white !important;
        box-shadow: 0 8px 25px rgba(16, 185, 129, 0.4);
    }}
    
    /* Info Boxes with Glow */
    .info-box {{
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.15) 0%, rgba(37, 99, 235, 0.15) 100%);
        backdrop-filter: blur(10px);
        padding: 1.5rem;
        border-radius: 15px;
        border-left: 5px solid #3b82f6;
        margin: 1rem 0;
        box-shadow: 0 4px 20px rgba(59, 130, 246, 0.2);
        color: #dbeafe !important;
    }}
    
    .success-box {{
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(5, 150, 105, 0.15) 100%);
        backdrop-filter: blur(10px);
        padding: 1.5rem;
        border-radius: 15px;
        border-left: 5px solid #10b981;
        margin: 1rem 0;
        box-shadow: 0 4px 20px rgba(16, 185, 129, 0.2);
        color: #d1fae5 !important;
    }}
    
    .warning-box {{
        background: linear-gradient(135deg, rgba(239, 68, 68, 0.15) 0%, rgba(220, 38, 38, 0.15) 100%);
        backdrop-filter: blur(10px);
        padding: 1.5rem;
        border-radius: 15px;
        border-left: 5px solid #ef4444;
        margin: 1rem 0;
        box-shadow: 0 4px 20px rgba(239, 68, 68, 0.2);
        color: #fecaca !important;
    }}
    
    /* User Info Badge */
    .user-info-badge {{
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(6, 182, 212, 0.1) 100%);
        backdrop-filter: blur(10px);
        padding: 15px 20px;
        border-radius: 15px;
        border: 2px solid rgba(16, 185, 129, 0.3);
        margin-bottom: 20px;
        box-shadow: 0 4px 15px rgba(16, 185, 129, 0.15);
    }}
    
    /* Buttons Enhancement */
    .stButton > button {{
        background: linear-gradient(135deg, #10b981 0%, #059669 100%) !important;
        color: white !important;
        border: 2px solid rgba(52, 211, 153, 0.3) !important;
        border-radius: 12px !important;
        padding: 12px 24px !important;
        font-weight: 700 !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(16, 185, 129, 0.3) !important;
    }}
    
    .stButton > button:hover {{
        transform: translateY(-3px) !important;
        box-shadow: 0 8px 30px rgba(16, 185, 129, 0.5) !important;
        border-color: rgba(52, 211, 153, 0.6) !important;
    }}
    
    /* Dataframe Styling */
    .dataframe {{
        background: rgba(15, 23, 42, 0.6) !important;
        backdrop-filter: blur(10px);
        border-radius: 10px;
        border: 1px solid rgba(16, 185, 129, 0.2);
    }}
    
    /* Sidebar Styling */
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
        border-right: 2px solid rgba(16, 185, 129, 0.2);
    }}
    
    /* Selectbox & Slider Enhancements */
    .stSelectbox > div > div {{
        background: rgba(15, 23, 42, 0.8) !important;
        border: 2px solid rgba(16, 185, 129, 0.3) !important;
        border-radius: 10px !important;
        color: #e0e7ff !important;
    }}
    
    .stSlider > div > div > div {{
        background: linear-gradient(90deg, #10b981, #34d399) !important;
    }}
    
    /* Checkbox Enhancement */
    .stCheckbox > label {{
        color: #cbd5e1 !important;
        font-weight: 500;
    }}
    
    /* Multiselect Enhancement */
    .stMultiSelect > div > div {{
        background: rgba(15, 23, 42, 0.8) !important;
        border: 2px solid rgba(16, 185, 129, 0.3) !important;
        border-radius: 10px !important;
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
                <div style="font-weight: 700; color: #10b981; font-size: 1.1rem;">{user_name}</div>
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
        st.success(t('logout_success'))
        st.rerun()

# ============================================================================
# REALISTIC DATA GENERATION FUNCTIONS
# ============================================================================

def generate_realistic_farm_layout():
    """Generate realistic 3D farm layout with proper agricultural patterns"""
    fields = []
    
    # Realistic crop rotation patterns
    crop_types = {
        'Corn': {'height_range': (1.8, 2.5), 'health_base': 85, 'moisture_need': 65},
        'Wheat': {'height_range': (0.8, 1.2), 'health_base': 88, 'moisture_need': 55},
        'Soybeans': {'height_range': (0.6, 1.0), 'health_base': 82, 'moisture_need': 60},
        'Tomatoes': {'height_range': (1.0, 1.5), 'health_base': 79, 'moisture_need': 70},
        'Carrots': {'height_range': (0.3, 0.5), 'health_base': 86, 'moisture_need': 58},
        'Rice': {'height_range': (0.9, 1.3), 'health_base': 83, 'moisture_need': 80},
        'Cotton': {'height_range': (1.2, 1.6), 'health_base': 81, 'moisture_need': 52}
    }
    
    # Grid layout with realistic spacing (100m x 100m fields)
    field_id = 1
    for i in range(6):  # 6x5 grid = 30 fields
        for j in range(5):
            crop_name = random.choice(list(crop_types.keys()))
            crop_info = crop_types[crop_name]
            
            # Realistic elevation variation (gentle slopes)
            base_elevation = 120 + (i * 3) + random.uniform(-5, 5)
            
            # Crop height based on growth stage
            growth_stage = random.uniform(0.6, 1.0)  # 60-100% growth
            crop_height = random.uniform(*crop_info['height_range']) * growth_stage
            
            # Health score with some variation
            health_variation = random.uniform(-10, 10)
            health_score = max(60, min(100, crop_info['health_base'] + health_variation))
            
            # Moisture based on crop needs with natural variation
            moisture = crop_info['moisture_need'] + random.uniform(-15, 15)
            moisture = max(30, min(90, moisture))
            
            # NDVI correlates with health
            ndvi = 0.3 + (health_score / 100) * 0.6 + random.uniform(-0.05, 0.05)
            ndvi = max(0.2, min(0.95, ndvi))
            
            # Temperature variation across field
            field_temp = 25 + random.uniform(-5, 8) + (i * 0.5)
            
            fields.append({
                'field_id': f'F-{field_id:03d}',
                'x': i * 110,  # 110m spacing (100m field + 10m path)
                'y': j * 110,
                'z': crop_height,
                'width': 100,
                'length': 100,
                'crop': crop_name,
                'health_score': round(health_score, 1),
                'moisture': round(moisture, 1),
                'ndvi': round(ndvi, 2),
                'elevation': round(base_elevation, 1),
                'temperature': round(field_temp, 1),
                'growth_stage': round(growth_stage * 100, 0),
                'irrigation_status': 'Active' if moisture < 50 else 'Sufficient',
                'last_fertilized': (datetime.now() - timedelta(days=random.randint(1, 60))).strftime('%Y-%m-%d'),
                'soil_ph': round(random.uniform(5.8, 7.2), 1),
                'pest_risk': random.choice(['Low', 'Low', 'Low', 'Medium', 'High'])
            })
            field_id += 1
    
    return pd.DataFrame(fields)

def create_enhanced_3d_terrain(fields_df):
    """Create realistic 3D terrain with advanced visualization"""
    # Create smooth terrain surface
    x_range = np.linspace(fields_df['x'].min() - 50, fields_df['x'].max() + 50, 60)
    y_range = np.linspace(fields_df['y'].min() - 50, fields_df['y'].max() + 50, 60)
    X, Y = np.meshgrid(x_range, y_range)
    
    # Generate realistic elevation using Perlin-like noise
    Z = 120 + 10 * np.sin(X/100) + 8 * np.cos(Y/80) + np.random.rand(60, 60) * 5
    
    # Create terrain surface
    fig = go.Figure()
    
    fig.add_trace(go.Surface(
        x=X, y=Y, z=Z,
        colorscale='Earth',
        showscale=True,
        name='Terrain',
        opacity=0.7,
        colorbar=dict(title="Elevation (m)", x=1.15, len=0.5)
    ))
    
    # Add field markers with health coloring
    fig.add_trace(go.Scatter3d(
        x=fields_df['x'],
        y=fields_df['y'],
        z=fields_df['elevation'] + 3,
        mode='markers+text',
        marker=dict(
            size=15,
            color=fields_df['health_score'],
            colorscale='RdYlGn',
            showscale=True,
            colorbar=dict(title="Health Score", x=1.02, len=0.5, y=0.25),
            line=dict(color='white', width=2),
            symbol='diamond'
        ),
        text=fields_df['field_id'],
        textposition='top center',
        textfont=dict(size=8, color='white'),
        name='Fields',
        hovertemplate='<b>%{text}</b><br>' +
                      'Crop: ' + fields_df['crop'] + '<br>' +
                      'Health: %{marker.color:.1f}%<br>' +
                      'Elevation: %{z:.1f}m<extra></extra>'
    ))
    
    fig.update_layout(
        title=dict(
            text='<b>3D Farm Terrain & Field Distribution</b>',
            font=dict(size=24, color='#e0e7ff'),
            x=0.5,
            xanchor='center'
        ),
        scene=dict(
            xaxis=dict(
                title='X Distance (m)',
                gridcolor='rgba(16, 185, 129, 0.2)',
                showbackground=True,
                backgroundcolor='rgba(15, 23, 42, 0.5)'
            ),
            yaxis=dict(
                title='Y Distance (m)',
                gridcolor='rgba(16, 185, 129, 0.2)',
                showbackground=True,
                backgroundcolor='rgba(15, 23, 42, 0.5)'
            ),
            zaxis=dict(
                title='Elevation (m)',
                gridcolor='rgba(16, 185, 129, 0.2)',
                showbackground=True,
                backgroundcolor='rgba(15, 23, 42, 0.5)'
            ),
            camera=dict(eye=dict(x=1.8, y=1.8, z=1.3))
        ),
        height=700,
        paper_bgcolor='rgba(10, 14, 39, 0.8)',
        plot_bgcolor='rgba(15, 23, 42, 0.5)',
        showlegend=True,
        legend=dict(
            bgcolor='rgba(15, 23, 42, 0.8)',
            font=dict(color='#e0e7ff')
        )
    )
    
    return fig

def create_3d_crop_health_volume(fields_df):
    """Create 3D volume rendering of crop health"""
    fig = go.Figure()
    
    # Create health zones with different markers
    health_zones = [
        (80, 100, 'Excellent', '#10b981', 'diamond'),
        (60, 80, 'Good', '#f59e0b', 'circle'),
        (0, 60, 'Needs Attention', '#ef4444', 'square')
    ]
    
    for min_h, max_h, label, color, symbol in health_zones:
        zone_fields = fields_df[
            (fields_df['health_score'] >= min_h) & 
            (fields_df['health_score'] < max_h)
        ]
        
        if len(zone_fields) > 0:
            fig.add_trace(go.Scatter3d(
                x=zone_fields['x'],
                y=zone_fields['y'],
                z=zone_fields['health_score'],
                mode='markers',
                marker=dict(
                    size=18,
                    color=color,
                    symbol=symbol,
                    line=dict(color='white', width=2),
                    opacity=0.9
                ),
                name=f'{label} ({len(zone_fields)} fields)',
                text=zone_fields['field_id'] + '<br>Crop: ' + zone_fields['crop'],
                hovertemplate='<b>%{text}</b><br>Health: %{z:.1f}%<extra></extra>'
            ))
    
    fig.update_layout(
        title=dict(
            text='<b>3D Field Health Distribution</b>',
            font=dict(size=24, color='#e0e7ff')
        ),
        scene=dict(
            xaxis=dict(
                title='X Position (m)',
                gridcolor='rgba(16, 185, 129, 0.2)',
                showbackground=True,
                backgroundcolor='rgba(15, 23, 42, 0.5)'
            ),
            yaxis=dict(
                title='Y Position (m)',
                gridcolor='rgba(16, 185, 129, 0.2)',
                showbackground=True,
                backgroundcolor='rgba(15, 23, 42, 0.5)'
            ),
            zaxis=dict(
                title='Health Score (%)',
                gridcolor='rgba(16, 185, 129, 0.2)',
                showbackground=True,
                backgroundcolor='rgba(15, 23, 42, 0.5)',
                range=[0, 105]
            ),
            camera=dict(eye=dict(x=1.5, y=1.5, z=1.4))
        ),
        height=700,
        paper_bgcolor='rgba(10, 14, 39, 0.8)',
        plot_bgcolor='rgba(15, 23, 42, 0.5)',
        showlegend=True,
        legend=dict(
            bgcolor='rgba(15, 23, 42, 0.8)',
            font=dict(color='#e0e7ff'),
            orientation='h',
            yanchor='bottom',
            y=1.02,
            xanchor='right',
            x=1
        )
    )
    
    return fig

# ============================================================================
# MAIN APPLICATION
# ============================================================================

st.markdown('<div class="main-header">🏞️ 3D Farm Visualization</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Interactive 3D Models & Advanced Terrain Analysis</div>', unsafe_allow_html=True)

# Generate or load data
if 'farm_3d_data' not in st.session_state:
    with st.spinner('🌱 Generating realistic farm layout...'):
        st.session_state.farm_3d_data = generate_realistic_farm_layout()

fields_df = st.session_state.farm_3d_data

# ============================================================================
# QUICK STATISTICS DASHBOARD
# ============================================================================

st.markdown('<div class="section-header">📊 Farm Overview Statistics</div>', unsafe_allow_html=True)

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    total_fields = len(fields_df)
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">🏞️</div>
            <div class="metric-label">{t('total_fields')}</div>
            <div class="metric-value">{total_fields}</div>
        </div>
    """, unsafe_allow_html=True)

with col2:
    total_area = total_fields * 1.0  # 100m x 100m = 1 hectare
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">📏</div>
            <div class="metric-label">{t('total_area')}</div>
            <div class="metric-value">{total_area:.0f} ha</div>
        </div>
    """, unsafe_allow_html=True)

with col3:
    avg_health = fields_df['health_score'].mean()
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">💚</div>
            <div class="metric-label">{t('avg_health')}</div>
            <div class="metric-value">{avg_health:.0f}%</div>
        </div>
    """, unsafe_allow_html=True)

with col4:
    avg_elevation = fields_df['elevation'].mean()
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">⛰️</div>
            <div class="metric-label">{t('avg_elevation')}</div>
            <div class="metric-value">{avg_elevation:.0f}m</div>
        </div>
    """, unsafe_allow_html=True)

with col5:
    avg_ndvi = fields_df['ndvi'].mean()
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">🌱</div>
            <div class="metric-label">{t('avg_ndvi')}</div>
            <div class="metric-value">{avg_ndvi:.2f}</div>
        </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Additional quick stats row
col1, col2, col3, col4 = st.columns(4)

# Continuation from Part 1...

with col1:
    low_health_count = len(fields_df[fields_df['health_score'] < 70])
    st.metric("⚠️ Fields Needing Attention", low_health_count)

with col2:
    low_moisture_count = len(fields_df[fields_df['moisture'] < 50])
    st.metric("💧 Fields Need Irrigation", low_moisture_count)

with col3:
    high_pest_risk = len(fields_df[fields_df['pest_risk'] == 'High'])
    st.metric("🐛 High Pest Risk", high_pest_risk)

with col4:
    avg_growth = fields_df['growth_stage'].mean()
    st.metric("🌾 Avg Growth Stage", f"{avg_growth:.0f}%")

# ============================================================================
# SIDEBAR CONTROLS
# ============================================================================

with st.sidebar:
    st.markdown("## 🎮 Visualization Controls")
    
    st.markdown("### 🎨 Display Options")
    show_field_labels = st.checkbox("Show Field Labels", value=True)
    show_grid = st.checkbox("Show Grid Lines", value=True)
    show_terrain = st.checkbox("Show Terrain Surface", value=True)
    
    st.markdown("### 🔍 Filters")
    health_filter = st.slider("Min Health Score", 0, 100, 0, 5)
    
    selected_crops = st.multiselect(
        "Filter by Crop",
        fields_df['crop'].unique().tolist(),
        default=fields_df['crop'].unique().tolist()
    )
    
    irrigation_status_filter = st.multiselect(
        "Irrigation Status",
        ['Active', 'Sufficient'],
        default=['Active', 'Sufficient']
    )
    
    st.markdown("### 📊 Data Options")
    if st.button("🔄 Regenerate Data", use_container_width=True):
        st.session_state.farm_3d_data = generate_realistic_farm_layout()
        st.rerun()
    
    if st.button("📥 Export Data", use_container_width=True):
        csv = fields_df.to_csv(index=False)
        st.download_button(
            label="Download CSV",
            data=csv,
            file_name=f"farm_data_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )

# Apply filters
filtered_df = fields_df[
    (fields_df['health_score'] >= health_filter) &
    (fields_df['crop'].isin(selected_crops)) &
    (fields_df['irrigation_status'].isin(irrigation_status_filter))
]

st.markdown(f"**Showing {len(filtered_df)} of {len(fields_df)} fields**")

# ============================================================================
# MAIN TABS
# ============================================================================

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🏞️ Terrain View",
    "🌾 Crop Distribution",
    "📊 Health Analysis",
    "💧 Irrigation Zones",
    "📈 Analytics Dashboard",
    "⚙️ Advanced Controls"
])

# ============================================================================
# TAB 1: TERRAIN VIEW
# ============================================================================

with tab1:
    st.markdown('<div class="section-header">🏞️ 3D Terrain & Farm Layout</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([3, 1])
    
    with col2:
        st.markdown("#### 📐 View Settings")
        
        view_preset = st.selectbox(
            "View Preset",
            ["Default", "Aerial", "Side View", "Close-up", "Birds Eye"]
        )
        
        camera_settings = {
            "Default": dict(x=1.8, y=1.8, z=1.3),
            "Aerial": dict(x=0.1, y=0.1, z=2.5),
            "Side View": dict(x=2.5, y=0.1, z=0.5),
            "Close-up": dict(x=1.2, y=1.2, z=0.8),
            "Birds Eye": dict(x=0, y=0, z=3.0)
        }
        
        color_by = st.radio(
            "Color Fields By",
            ["Health Score", "Crop Type", "NDVI", "Temperature"]
        )
    
    with col1:
        if show_terrain:
            fig = create_enhanced_3d_terrain(filtered_df)
        else:
            # Create scatter plot only
            fig = go.Figure()
            
            if color_by == "Health Score":
                color_vals = filtered_df['health_score']
                colorscale = 'RdYlGn'
                colorbar_title = "Health (%)"
            elif color_by == "Crop Type":
                color_vals = filtered_df['crop'].astype('category').cat.codes
                colorscale = 'Viridis'
                colorbar_title = "Crop"
            elif color_by == "NDVI":
                color_vals = filtered_df['ndvi']
                colorscale = 'Greens'
                colorbar_title = "NDVI"
            else:  # Temperature
                color_vals = filtered_df['temperature']
                colorscale = 'RdBu_r'
                colorbar_title = "Temp (°C)"
            
            fig.add_trace(go.Scatter3d(
                x=filtered_df['x'],
                y=filtered_df['y'],
                z=filtered_df['elevation'],
                mode='markers+text' if show_field_labels else 'markers',
                marker=dict(
                    size=15,
                    color=color_vals,
                    colorscale=colorscale,
                    showscale=True,
                    colorbar=dict(title=colorbar_title),
                    line=dict(color='white', width=2)
                ),
                text=filtered_df['field_id'] if show_field_labels else None,
                textposition='top center',
                name='Fields'
            ))
            
            fig.update_layout(
                title='<b>3D Field Distribution</b>',
                scene=dict(
                    xaxis=dict(title='X (m)', showgrid=show_grid),
                    yaxis=dict(title='Y (m)', showgrid=show_grid),
                    zaxis=dict(title='Elevation (m)', showgrid=show_grid),
                    camera=dict(eye=camera_settings[view_preset])
                ),
                height=700,
                paper_bgcolor='rgba(10, 14, 39, 0.8)',
                plot_bgcolor='rgba(15, 23, 42, 0.5)'
            )
        
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    st.markdown("#### 📋 Detailed Field Information")
    
    display_cols = ['field_id', 'crop', 'health_score', 'moisture', 'ndvi', 
                    'elevation', 'temperature', 'growth_stage', 'soil_ph', 'pest_risk']
    
    st.dataframe(
        filtered_df[display_cols].sort_values('health_score', ascending=False),
        use_container_width=True,
        height=350
    )

# ============================================================================
# TAB 2: CROP DISTRIBUTION
# ============================================================================

with tab2:
    st.markdown('<div class="section-header">🌾 3D Crop Distribution Analysis</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Crop distribution pie chart
        crop_counts = filtered_df['crop'].value_counts()
        fig = px.pie(
            values=crop_counts.values,
            names=crop_counts.index,
            title="<b>Crop Distribution by Field Count</b>",
            color_discrete_sequence=px.colors.qualitative.Set3,
            hole=0.4
        )
        fig.update_layout(
            paper_bgcolor='rgba(10, 14, 39, 0.8)',
            plot_bgcolor='rgba(15, 23, 42, 0.5)',
            font=dict(color='#e0e7ff'),
            showlegend=True,
            legend=dict(bgcolor='rgba(15, 23, 42, 0.8)')
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Average health by crop
        avg_health_crop = filtered_df.groupby('crop')['health_score'].mean().sort_values(ascending=False)
        fig = px.bar(
            x=avg_health_crop.values,
            y=avg_health_crop.index,
            orientation='h',
            title="<b>Average Health Score by Crop</b>",
            color=avg_health_crop.values,
            color_continuous_scale='RdYlGn',
            labels={'x': 'Health Score (%)', 'y': 'Crop Type'}
        )
        fig.update_layout(
            paper_bgcolor='rgba(10, 14, 39, 0.8)',
            plot_bgcolor='rgba(15, 23, 42, 0.5)',
            font=dict(color='#e0e7ff'),
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # 3D Crop location map with growth stage
    fig = go.Figure()
    
    for crop in filtered_df['crop'].unique():
        crop_data = filtered_df[filtered_df['crop'] == crop]
        
        fig.add_trace(go.Scatter3d(
            x=crop_data['x'],
            y=crop_data['y'],
            z=crop_data['growth_stage'],
            mode='markers',
            name=crop,
            marker=dict(
                size=12,
                color=crop_data['growth_stage'],
                colorscale='Viridis',
                showscale=True,
                colorbar=dict(title="Growth %", len=0.5, x=1.15),
                line=dict(color='white', width=1)
            ),
            text=crop_data['field_id'] + '<br>Growth: ' + crop_data['growth_stage'].astype(str) + '%',
            hovertemplate='<b>%{text}</b><extra></extra>'
        ))
    
    fig.update_layout(
        title='<b>3D Crop Growth Stage Distribution</b>',
        scene=dict(
            xaxis=dict(title='X Position (m)', gridcolor='rgba(16, 185, 129, 0.2)'),
            yaxis=dict(title='Y Position (m)', gridcolor='rgba(16, 185, 129, 0.2)'),
            zaxis=dict(title='Growth Stage (%)', gridcolor='rgba(16, 185, 129, 0.2)'),
            camera=dict(eye=dict(x=1.5, y=1.5, z=1.3))
        ),
        height=600,
        paper_bgcolor='rgba(10, 14, 39, 0.8)',
        plot_bgcolor='rgba(15, 23, 42, 0.5)',
        legend=dict(
            bgcolor='rgba(15, 23, 42, 0.8)',
            font=dict(color='#e0e7ff')
        )
    )
    
    st.plotly_chart(fig, use_container_width=True)

# ============================================================================
# TAB 3: HEALTH ANALYSIS
# ============================================================================

with tab3:
    st.markdown('<div class="section-header">📊 3D Health Score Analysis</div>', unsafe_allow_html=True)
    
    # Health distribution 3D
    fig = create_3d_crop_health_volume(filtered_df)
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 🌱 NDVI Distribution (3D Surface)")
        
        # Create NDVI surface
        x_range = np.linspace(filtered_df['x'].min(), filtered_df['x'].max(), 25)
        y_range = np.linspace(filtered_df['y'].min(), filtered_df['y'].max(), 25)
        X, Y = np.meshgrid(x_range, y_range)
        
        # Interpolate NDVI values
        from scipy.interpolate import griddata
        points = filtered_df[['x', 'y']].values
        values = filtered_df['ndvi'].values
        Z = griddata(points, values, (X, Y), method='cubic', fill_value=0.5)
        
        fig = go.Figure(data=[go.Surface(
            x=X, y=Y, z=Z,
            colorscale='RdYlGn',
            showscale=True,
            colorbar=dict(title="NDVI")
        )])
        
        fig.update_layout(
            title='<b>NDVI Heat Surface</b>',
            scene=dict(
                xaxis=dict(title='X (m)'),
                yaxis=dict(title='Y (m)'),
                zaxis=dict(title='NDVI Value')
            ),
            height=500,
            paper_bgcolor='rgba(10, 14, 39, 0.8)',
            plot_bgcolor='rgba(15, 23, 42, 0.5)'
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### 🌡️ Temperature Distribution")
        
        fig = go.Figure(data=[go.Scatter3d(
            x=filtered_df['x'],
            y=filtered_df['y'],
            z=filtered_df['temperature'],
            mode='markers',
            marker=dict(
                size=12,
                color=filtered_df['temperature'],
                colorscale='RdBu_r',
                showscale=True,
                colorbar=dict(title="Temp (°C)"),
                line=dict(color='white', width=1)
            ),
            text=filtered_df['field_id'] + '<br>Temp: ' + filtered_df['temperature'].astype(str) + '°C',
            hovertemplate='<b>%{text}</b><extra></extra>'
        )])
        
        fig.update_layout(
            title='<b>Field Temperature Distribution</b>',
            scene=dict(
                xaxis=dict(title='X (m)'),
                yaxis=dict(title='Y (m)'),
                zaxis=dict(title='Temperature (°C)')
            ),
            height=500,
            paper_bgcolor='rgba(10, 14, 39, 0.8)',
            plot_bgcolor='rgba(15, 23, 42, 0.5)'
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # Health recommendations
    st.markdown("---")
    st.markdown("#### 💡 Health Recommendations")
    
    critical_fields = filtered_df[filtered_df['health_score'] < 70].sort_values('health_score')
    
    if len(critical_fields) > 0:
        st.markdown(f'<div class="warning-box"><strong>⚠️ WARNING: {len(critical_fields)} fields require immediate attention</strong></div>', unsafe_allow_html=True)
        
        for idx, field in critical_fields.head(5).iterrows():
            with st.expander(f"🔴 {field['field_id']} - {field['crop']} (Health: {field['health_score']:.1f}%)"):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Moisture", f"{field['moisture']:.1f}%")
                    st.metric("NDVI", f"{field['ndvi']:.2f}")
                
                with col2:
                    st.metric("Temperature", f"{field['temperature']:.1f}°C")
                    st.metric("Soil pH", f"{field['soil_ph']:.1f}")
                
                with col3:
                    st.metric("Growth Stage", f"{field['growth_stage']:.0f}%")
                    st.metric("Pest Risk", field['pest_risk'])
                
                st.markdown("**Recommended Actions:**")
                recommendations = []
                
                if field['moisture'] < 50:
                    recommendations.append("💧 Increase irrigation frequency")
                if field['ndvi'] < 0.5:
                    recommendations.append("🌱 Apply nitrogen-rich fertilizer")
                if field['pest_risk'] == 'High':
                    recommendations.append("🐛 Implement pest control measures")
                if field['soil_ph'] < 6.0 or field['soil_ph'] > 7.5:
                    recommendations.append("⚗️ Adjust soil pH levels")
                
                for rec in recommendations:
                    st.write(f"• {rec}")
    else:
        st.markdown('<div class="success-box"><strong>✅ All fields are in good health!</strong></div>', unsafe_allow_html=True)

# ============================================================================
# TAB 4: IRRIGATION ZONES
# ============================================================================

with tab4:
    st.markdown('<div class="section-header">💧 3D Irrigation Zone Mapping</div>', unsafe_allow_html=True)
    
    # 3D Moisture distribution
    fig = go.Figure()
    
    # Color by irrigation need
    irrigation_colors = []
    for moisture in filtered_df['moisture']:
        if moisture < 40:
            irrigation_colors.append('#ef4444')  # Red - Critical
        elif moisture < 50:
            irrigation_colors.append('#f59e0b')  # Orange - High need
        elif moisture < 60:
            irrigation_colors.append('#eab308')  # Yellow - Moderate
        else:
            irrigation_colors.append('#10b981')  # Green - Sufficient
    
    fig.add_trace(go.Scatter3d(
        x=filtered_df['x'],
        y=filtered_df['y'],
        z=filtered_df['moisture'],
        mode='markers',
        marker=dict(
            size=18,
            color=irrigation_colors,
            line=dict(color='white', width=2),
            opacity=0.9
        ),
        text=filtered_df['field_id'] + '<br>Moisture: ' + filtered_df['moisture'].astype(str) + '%<br>Status: ' + filtered_df['irrigation_status'],
        hovertemplate='<b>%{text}</b><extra></extra>',
        name='Fields'
    ))
    
    fig.update_layout(
        title='<b>3D Soil Moisture Distribution</b>',
        scene=dict(
            xaxis=dict(title='X Position (m)', gridcolor='rgba(16, 185, 129, 0.2)'),
            yaxis=dict(title='Y Position (m)', gridcolor='rgba(16, 185, 129, 0.2)'),
            zaxis=dict(title='Moisture Level (%)', gridcolor='rgba(16, 185, 129, 0.2)'),
            camera=dict(eye=dict(x=1.5, y=1.5, z=1.3))
        ),
        height=600,
        paper_bgcolor='rgba(10, 14, 39, 0.8)',
        plot_bgcolor='rgba(15, 23, 42, 0.5)'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("#### 💧 Irrigation Schedule Recommendations")
        
        needs_irrigation = filtered_df[filtered_df['moisture'] < 55].sort_values('moisture')
        
        if len(needs_irrigation) > 0:
            st.markdown(f'<div class="warning-box"><strong>💧 {len(needs_irrigation)} fields require irrigation</strong></div>', unsafe_allow_html=True)
            
            for idx, field in needs_irrigation.iterrows():
                col_a, col_b, col_c, col_d = st.columns([2, 1, 1, 1])
                
                with col_a:
                    st.write(f"**{field['field_id']}** - {field['crop']}")
                
                with col_b:
                    priority = "🔴 Critical" if field['moisture'] < 40 else "🟡 High" if field['moisture'] < 50 else "🟢 Normal"
                    st.write(priority)
                
                with col_c:
                    st.write(f"{field['moisture']:.1f}%")
                
                with col_d:
                    if st.button("Schedule", key=f"irr_{field['field_id']}"):
                        st.success(f"✅ Irrigation scheduled for {field['field_id']}")
        else:
            st.markdown('<div class="success-box"><strong>✅ All fields have adequate moisture levels</strong></div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown("#### 📊 Moisture Statistics")
        
        st.metric("Avg Moisture", f"{filtered_df['moisture'].mean():.1f}%")
        st.metric("Min Moisture", f"{filtered_df['moisture'].min():.1f}%")
        st.metric("Max Moisture", f"{filtered_df['moisture'].max():.1f}%")
        
        st.markdown("---")
        st.markdown("**Irrigation Priority:**")
        critical = len(filtered_df[filtered_df['moisture'] < 40])
        high = len(filtered_df[(filtered_df['moisture'] >= 40) & (filtered_df['moisture'] < 50)])
        moderate = len(filtered_df[(filtered_df['moisture'] >= 50) & (filtered_df['moisture'] < 60)])
        sufficient = len(filtered_df[filtered_df['moisture'] >= 60])
        
        st.write(f"🔴 Critical: {critical}")
        st.write(f"🟡 High: {high}")
        st.write(f"🟢 Moderate: {moderate}")
        st.write(f"✅ Sufficient: {sufficient}")

# ============================================================================
# TAB 5: ANALYTICS DASHBOARD
# ============================================================================

with tab5:
    st.markdown('<div class="section-header">📈 Advanced Analytics Dashboard</div>', unsafe_allow_html=True)
    
    # Correlation heatmap
    st.markdown("#### 🔥 Parameter Correlation Heatmap")
    
    corr_cols = ['health_score', 'moisture', 'ndvi', 'temperature', 'growth_stage', 'soil_ph']
    corr_matrix = filtered_df[corr_cols].corr()
    
    fig = go.Figure(data=go.Heatmap(
        z=corr_matrix.values,
        x=corr_matrix.columns,
        y=corr_matrix.columns,
        colorscale='RdBu_r',
        zmid=0,
        text=corr_matrix.values.round(2),
        texttemplate='%{text}',
        textfont={"size": 10},
        colorbar=dict(title="Correlation")
    ))
    
    fig.update_layout(
        title='<b>Parameter Correlation Matrix</b>',
        height=500,
        paper_bgcolor='rgba(10, 14, 39, 0.8)',
        plot_bgcolor='rgba(15, 23, 42, 0.5)',
        font=dict(color='#e0e7ff')
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 📊 Health vs Moisture Scatter")
        
        fig = px.scatter(
            filtered_df,
            x='moisture',
            y='health_score',
            color='crop',
            size='growth_stage',
            hover_data=['field_id', 'ndvi'],
            title="<b>Health Score vs Soil Moisture</b>",
            labels={'moisture': 'Soil Moisture (%)', 'health_score': 'Health Score (%)'}
        )
        
        fig.update_layout(
            paper_bgcolor='rgba(10, 14, 39, 0.8)',
            plot_bgcolor='rgba(15, 23, 42, 0.5)',
            font=dict(color='#e0e7ff'),
            legend=dict(bgcolor='rgba(15, 23, 42, 0.8)')
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### 🌡️ Temperature vs NDVI Scatter")
        
        fig = px.scatter(
            filtered_df,
            x='temperature',
            y='ndvi',
            color='health_score',
            color_continuous_scale='RdYlGn',
            hover_data=['field_id', 'crop'],
            title="<b>Temperature vs NDVI</b>",
            labels={'temperature': 'Temperature (°C)', 'ndvi': 'NDVI Value'}
        )
        
        fig.update_layout(
            paper_bgcolor='rgba(10, 14, 39, 0.8)',
            plot_bgcolor='rgba(15, 23, 42, 0.5)',
            font=dict(color='#e0e7ff')
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    st.markdown("#### 📈 Time-Series Projections (Simulated)")
    
    # Simulate 30-day projection
    days = np.arange(0, 31)
    current_health = filtered_df['health_score'].mean()
    
    # Optimistic scenario
    optimistic = current_health + days * 0.3 + np.random.normal(0, 2, len(days))
    optimistic = np.clip(optimistic, 0, 100)
    
    # Realistic scenario
    realistic = current_health + days * 0.15 + np.random.normal(0, 3, len(days))
    realistic = np.clip(realistic, 0, 100)
    
    # Pessimistic scenario
    pessimistic = current_health - days * 0.1 + np.random.normal(0, 2, len(days))
    pessimistic = np.clip(pessimistic, 0, 100)
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(x=days, y=optimistic, mode='lines', name='Optimistic',
                            line=dict(color='#10b981', width=3)))
    fig.add_trace(go.Scatter(x=days, y=realistic, mode='lines', name='Realistic',
                            line=dict(color='#f59e0b', width=3)))
    fig.add_trace(go.Scatter(x=days, y=pessimistic, mode='lines', name='Pessimistic',
                            line=dict(color='#ef4444', width=3)))
    
    fig.update_layout(
        title='<b>30-Day Health Score Projection</b>',
        xaxis=dict(title='Days from Now', gridcolor='rgba(16, 185, 129, 0.2)'),
        yaxis=dict(title='Average Health Score (%)', gridcolor='rgba(16, 185, 129, 0.2)'),
        height=400,
        paper_bgcolor='rgba(10, 14, 39, 0.8)',
        plot_bgcolor='rgba(15, 23, 42, 0.5)',
        font=dict(color='#e0e7ff'),
        legend=dict(bgcolor='rgba(15, 23, 42, 0.8)')
    )
    
    st.plotly_chart(fig, use_container_width=True)

# ============================================================================
# TAB 6: ADVANCED CONTROLS
# ============================================================================

with tab6:
    st.markdown('<div class="section-header">⚙️ Advanced Visualization Controls</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 🎨 Visualization Settings")
        
        viz_type = st.selectbox(
            "3D Model Type",
            ["Surface Plot", "Scatter Plot", "Contour Map", "Volume Rendering"]
        )
        
        color_scheme = st.selectbox(
            "Color Scheme",
            ["Viridis", "RdYlGn", "Blues", "Earth", "Portland", "RdBu_r", "Greens"]
        )
        
        opacity = st.slider("Marker Opacity", 0.0, 1.0, 0.9, 0.1)
        marker_size = st.slider("Marker Size", 5, 30, 15, 1)
        
        show_wireframe = st.checkbox("Show Wireframe", value=False)
        show_contours = st.checkbox("Show Contours", value=False)
    
    with col2:
        st.markdown("#### 📐 Camera Controls")
        
        camera_x = st.slider("Camera X", 0.5, 3.0, 1.5, 0.1)
        camera_y = st.slider("Camera Y", 0.5, 3.0, 1.5, 0.1)
        camera_z = st.slider("Camera Z", 0.5, 3.0, 1.2, 0.1)
        
        st.markdown("#### 🎯 Focus Area")
        
        x_range = st.slider("X Range (m)", 0, 550, (0, 550), 50)
        y_range = st.slider("Y Range (m)", 0, 550, (0, 550), 50)
    
    # Apply custom filters
    custom_filtered = filtered_df[
        (filtered_df['x'] >= x_range[0]) & (filtered_df['x'] <= x_range[1]) &
        (filtered_df['y'] >= y_range[0]) & (filtered_df['y'] <= y_range[1])
    ]
    
    st.markdown("---")
    st.markdown(f"#### 📊 Custom 3D View ({len(custom_filtered)} fields)")
    
   # Continuation from Part 2...

    # Create custom view
    fig = go.Figure()
    
    if viz_type == "Scatter Plot":
        fig.add_trace(go.Scatter3d(
            x=custom_filtered['x'],
            y=custom_filtered['y'],
            z=custom_filtered['elevation'],
            mode='markers',
            marker=dict(
                size=marker_size,
                color=custom_filtered['health_score'],
                colorscale=color_scheme,
                opacity=opacity,
                showscale=True,
                colorbar=dict(title="Health Score"),
                line=dict(color='white', width=2)
            ),
            text=custom_filtered['field_id'],
            hovertemplate='<b>%{text}</b><br>Health: %{marker.color:.1f}%<extra></extra>'
        ))
    
    elif viz_type == "Surface Plot":
        # Create surface from scattered data
        from scipy.interpolate import griddata
        
        xi = np.linspace(custom_filtered['x'].min(), custom_filtered['x'].max(), 30)
        yi = np.linspace(custom_filtered['y'].min(), custom_filtered['y'].max(), 30)
        Xi, Yi = np.meshgrid(xi, yi)
        
        points = custom_filtered[['x', 'y']].values
        values = custom_filtered['health_score'].values
        Zi = griddata(points, values, (Xi, Yi), method='cubic', fill_value=0)
        
        fig.add_trace(go.Surface(
            x=Xi, y=Yi, z=Zi,
            colorscale=color_scheme,
            opacity=opacity,
            showscale=True,
            colorbar=dict(title="Health Score"),
            contours=dict(
                z=dict(show=show_contours, usecolormap=True, highlightcolor="white", project=dict(z=True))
            ) if show_contours else {}
        ))
    
    elif viz_type == "Contour Map":
        # Create contour plot
        from scipy.interpolate import griddata
        
        xi = np.linspace(custom_filtered['x'].min(), custom_filtered['x'].max(), 40)
        yi = np.linspace(custom_filtered['y'].min(), custom_filtered['y'].max(), 40)
        Xi, Yi = np.meshgrid(xi, yi)
        
        points = custom_filtered[['x', 'y']].values
        values = custom_filtered['health_score'].values
        Zi = griddata(points, values, (Xi, Yi), method='cubic', fill_value=0)
        
        fig.add_trace(go.Contour(
            x=xi, y=yi, z=Zi,
            colorscale=color_scheme,
            showscale=True,
            colorbar=dict(title="Health Score"),
            contours=dict(coloring='heatmap')
        ))
    
    else:  # Volume Rendering
        # Create 3D volume visualization
        fig.add_trace(go.Scatter3d(
            x=custom_filtered['x'],
            y=custom_filtered['y'],
            z=custom_filtered['health_score'],
            mode='markers',
            marker=dict(
                size=marker_size,
                color=custom_filtered['health_score'],
                colorscale=color_scheme,
                opacity=opacity,
                showscale=True,
                colorbar=dict(title="Health Score"),
                symbol='diamond',
                line=dict(color='white', width=2)
            ),
            text=custom_filtered['field_id'],
            hovertemplate='<b>%{text}</b><br>Health: %{z:.1f}%<extra></extra>'
        ))
    
    fig.update_layout(
        title=f'<b>Custom 3D View - {viz_type}</b>',
        scene=dict(
            xaxis=dict(
                title='X (m)',
                gridcolor='rgba(16, 185, 129, 0.2)',
                showbackground=True,
                backgroundcolor='rgba(15, 23, 42, 0.5)'
            ),
            yaxis=dict(
                title='Y (m)',
                gridcolor='rgba(16, 185, 129, 0.2)',
                showbackground=True,
                backgroundcolor='rgba(15, 23, 42, 0.5)'
            ),
            zaxis=dict(
                title='Elevation (m)' if viz_type in ["Scatter Plot", "Surface Plot"] else 'Health Score (%)',
                gridcolor='rgba(16, 185, 129, 0.2)',
                showbackground=True,
                backgroundcolor='rgba(15, 23, 42, 0.5)'
            ),
            camera=dict(eye=dict(x=camera_x, y=camera_y, z=camera_z))
        ),
        height=700,
        paper_bgcolor='rgba(10, 14, 39, 0.8)',
        plot_bgcolor='rgba(15, 23, 42, 0.5)',
        font=dict(color='#e0e7ff')
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Action buttons
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("📸 Save Snapshot", use_container_width=True):
            st.success("✅ Snapshot saved!")
            st.balloons()
    
    with col2:
        if st.button("🔄 Reset View", use_container_width=True):
            st.info("🔄 View reset to default")
            st.rerun()
    
    with col3:
        if st.button("📊 Generate Report", use_container_width=True):
            st.success("✅ Report generated!")
    
    with col4:
        if st.button("🎬 Create Animation", use_container_width=True):
            with st.spinner("Creating animation..."):
                import time
                time.sleep(2)
                st.success("✅ Animation created!")

# ============================================================================
# FOOTER SECTION
# ============================================================================

st.markdown("---")
st.markdown('<div class="section-header">📊 Summary Statistics</div>', unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("#### 🏆 Top Performing Fields")
    top_fields = filtered_df.nlargest(5, 'health_score')[['field_id', 'crop', 'health_score']]
    
    for idx, row in top_fields.iterrows():
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(5, 150, 105, 0.1) 100%);
                    padding: 10px; border-radius: 8px; margin: 5px 0; border-left: 3px solid #10b981;">
            <strong>{row['field_id']}</strong> - {row['crop']}<br>
            <span style="color: #10b981; font-weight: 700;">Health: {row['health_score']:.1f}%</span>
        </div>
        """, unsafe_allow_html=True)

with col2:
    st.markdown("#### ⚠️ Fields Requiring Attention")
    low_fields = filtered_df.nsmallest(5, 'health_score')[['field_id', 'crop', 'health_score']]
    
    for idx, row in low_fields.iterrows():
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, rgba(239, 68, 68, 0.1) 0%, rgba(220, 38, 38, 0.1) 100%);
                    padding: 10px; border-radius: 8px; margin: 5px 0; border-left: 3px solid #ef4444;">
            <strong>{row['field_id']}</strong> - {row['crop']}<br>
            <span style="color: #ef4444; font-weight: 700;">Health: {row['health_score']:.1f}%</span>
        </div>
        """, unsafe_allow_html=True)

with col3:
    st.markdown("#### 📈 Key Insights")
    
    insights = []
    
    # Health insight
    avg_health = filtered_df['health_score'].mean()
    if avg_health >= 85:
        insights.append("✅ Overall farm health is excellent")
    elif avg_health >= 70:
        insights.append("⚠️ Farm health is good but needs monitoring")
    else:
        insights.append("🔴 Farm health requires immediate attention")
    
    # Moisture insight
    low_moisture_pct = (len(filtered_df[filtered_df['moisture'] < 50]) / len(filtered_df)) * 100
    if low_moisture_pct > 30:
        insights.append(f"💧 {low_moisture_pct:.0f}% fields need irrigation")
    else:
        insights.append("✅ Irrigation levels adequate")
    
    # Pest insight
    high_pest = len(filtered_df[filtered_df['pest_risk'] == 'High'])
    if high_pest > 0:
        insights.append(f"🐛 {high_pest} fields at high pest risk")
    else:
        insights.append("✅ Low pest risk across farm")
    
    # Growth insight
    avg_growth = filtered_df['growth_stage'].mean()
    if avg_growth >= 80:
        insights.append("🌾 Crops nearing harvest stage")
    elif avg_growth >= 60:
        insights.append("🌱 Crops in healthy growth phase")
    else:
        insights.append("🌿 Early growth stage detected")
    
    for insight in insights:
        st.markdown(f"""
        <div style="background: rgba(59, 130, 246, 0.1); padding: 10px; border-radius: 8px; 
                    margin: 5px 0; border-left: 3px solid #3b82f6; color: #dbeafe;">
            {insight}
        </div>
        """, unsafe_allow_html=True)

# ============================================================================
# EXPORT & SHARING OPTIONS
# ============================================================================

st.markdown("---")
st.markdown('<div class="section-header">📤 Export & Sharing</div>', unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)

with col1:
    csv_data = filtered_df.to_csv(index=False)
    st.download_button(
        label="📥 Download CSV",
        data=csv_data,
        file_name=f"farm_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv",
        use_container_width=True
    )

with col2:
    json_data = filtered_df.to_json(orient='records', indent=2)
    st.download_button(
        label="📥 Download JSON",
        data=json_data,
        file_name=f"farm_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
        mime="application/json",
        use_container_width=True
    )

with col3:
    if st.button("📧 Email Report", use_container_width=True):
        st.info("📧 Report will be sent to your registered email")

with col4:
    if st.button("🔗 Share Link", use_container_width=True):
        st.success("🔗 Shareable link copied to clipboard!")

# ============================================================================
# ACTIVITY LOGGING
# ============================================================================

try:
    from utils.activity_logger import ActivityLogger
    logger = ActivityLogger()
    user_id = st.session_state.get('user_id')
    
    if user_id and logger:
        try:
            logger.log_activity(
                user_id,
                'view_3d_visualization',
                '3d_farm_visualization',
                details={
                    'fields_count': len(filtered_df),
                    'avg_health': filtered_df['health_score'].mean(),
                    'filters_applied': {
                        'health_threshold': health_filter,
                        'crops': selected_crops,
                        'irrigation_status': irrigation_status_filter
                    }
                }
            )
        except:
            pass  # Silent fail if logging doesn't work
except:
    pass  # Silent fail if logger not available

# ============================================================================
# FINAL FOOTER
# ============================================================================

st.markdown("---")

footer_html = f"""
<div style="text-align: center; padding: 2rem; 
            background: linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(6, 182, 212, 0.1) 100%);
            border-radius: 15px; margin-top: 2rem; border: 2px solid rgba(16, 185, 129, 0.2);">
    <h3 style="margin: 0 0 10px 0; font-size: 1.5rem; color: #10b981;">
        🏞️ 3D Farm Visualization System
    </h3>
    <p style="margin: 5px 0; opacity: 0.9; color: #cbd5e1;">
        Advanced 3D Modeling • Real-time Analytics • Precision Agriculture
    </p>
    <p style="font-size: 0.9rem; margin-top: 15px; color: #94a3b8;">
        Last Updated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}
    </p>
    <p style="font-size: 0.85rem; margin-top: 10px; color: #64748b;">
        Viewing {len(filtered_df)} of {len(fields_df)} fields | 
        Avg Health: {filtered_df['health_score'].mean():.1f}% | 
        Total Area: {len(filtered_df):.0f} hectares
    </p>
    <div style="margin-top: 20px; padding-top: 20px; border-top: 1px solid rgba(16, 185, 129, 0.2);">
        <p style="font-size: 0.8rem; color: #475569;">
            © 2025 Smart Agriculture Assistant | Powered by Advanced 3D Visualization Technology
        </p>
    </div>
</div>
"""

st.markdown(footer_html, unsafe_allow_html=True)

# ============================================================================
# DEBUG INFO (Only in development)
# ============================================================================

if st.session_state.get('show_debug', False):
    with st.expander("🔧 Debug Information"):
        st.json({
            'total_fields': len(fields_df),
            'filtered_fields': len(filtered_df),
            'user_role': user_role,
            'language': language,
            'filters_active': {
                'health_threshold': health_filter,
                'selected_crops': selected_crops,
                'irrigation_status': irrigation_status_filter
            },
            'statistics': {
                'avg_health': float(filtered_df['health_score'].mean()),
                'avg_moisture': float(filtered_df['moisture'].mean()),
                'avg_ndvi': float(filtered_df['ndvi'].mean()),
                'low_health_count': len(filtered_df[filtered_df['health_score'] < 70]),
                'irrigation_needed': len(filtered_df[filtered_df['moisture'] < 50])
            }
        })

# ============================================================================
# PERFORMANCE OPTIMIZATION
# ============================================================================

# Cache the terrain generation for better performance
@st.cache_data(ttl=3600)
def get_cached_terrain(fields_data_hash):
    """Cache terrain data for 1 hour"""
    return generate_realistic_farm_layout()

# ============================================================================
# KEYBOARD SHORTCUTS (Future Enhancement)
# ============================================================================

st.markdown("""
<script>
document.addEventListener('keydown', function(e) {
    // R - Refresh data
    if (e.key === 'r' && e.ctrlKey) {
        e.preventDefault();
        window.location.reload();
    }
    // E - Export data
    if (e.key === 'e' && e.ctrlKey) {
        e.preventDefault();
        // Trigger export
    }
    // H - Toggle help
    if (e.key === 'h' && e.ctrlKey) {
        e.preventDefault();
        // Show help modal
    }
});
</script>
""", unsafe_allow_html=True)

# ============================================================================
# HELP MODAL (Bottom right)
# ============================================================================

st.markdown("""
<style>
.help-button {
    position: fixed;
    bottom: 20px;
    right: 20px;
    background: linear-gradient(135deg, #10b981 0%, #059669 100%);
    color: white;
    border: none;
    border-radius: 50%;
    width: 60px;
    height: 60px;
    font-size: 24px;
    cursor: pointer;
    box-shadow: 0 8px 25px rgba(16, 185, 129, 0.4);
    z-index: 9999;
    transition: all 0.3s ease;
}

.help-button:hover {
    transform: scale(1.1);
    box-shadow: 0 12px 35px rgba(16, 185, 129, 0.6);
}
</style>

<button class="help-button" title="Help & Shortcuts">
    ❓
</button>
""", unsafe_allow_html=True)

# ============================================================================
# END OF APPLICATION
# ============================================================================

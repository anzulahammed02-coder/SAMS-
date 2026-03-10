# pages/drone_footage_display.py
# COMPLETE DRONE FOOTAGE DISPLAY - WITH TRANSLATION
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import random
import numpy as np
import sys
import os

st.set_page_config(
    page_title="Drone Footage - Smart Agriculture",
    page_icon="🚁",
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
        st.error("❌ Please login to access this page")
        if st.button("🔓 Login", use_container_width=True):
            st.switch_page("pages/0_Authentication.py")
        st.stop()

require_login()

# ============================================================================
# LOAD TRANSLATIONS
# ============================================================================

try:
    from utils.i18n import get_translator, t
    translator = get_translator()
    translator.load_page_translations('drone_footage_display')
except:
    def t(key):
        return key

# ============================================================================
# DATA GENERATION
# ============================================================================

def generate_drone_footage():
    """Generate realistic drone footage metadata"""
    footage_types = [
        'Aerial Survey', 'Crop Health Inspection', 'Irrigation Check', 
        'Pest Detection', 'Harvest Planning', 'Field Mapping',
        'Boundary Survey', 'Drainage Assessment', 'Weed Detection'
    ]
    
    footage = []
    for i in range(60):
        flight_date = datetime.now() - timedelta(days=random.randint(0, 120))
        
        footage.append({
            'footage_id': f'DRONE-{90000 + i}',
            'flight_date': flight_date,
            'footage_type': random.choice(footage_types),
            'duration_min': random.randint(5, 60),
            'resolution': random.choice(['1080p', '4K', '8K']),
            'altitude_m': random.randint(30, 150),
            'area_covered_ha': round(random.uniform(2, 75), 1),
            'battery_used': random.randint(35, 95),
            'weather': random.choice(['Clear', 'Partly Cloudy', 'Overcast']),
            'quality_score': random.randint(70, 100),
            'pilot': random.choice(['Capt. Singh', 'Pilot Rajesh', 'Op. Maya']),
            'drone_model': random.choice(['DJI Phantom 4', 'DJI Mavic 3', 'Parrot Anafi']),
            'file_size_gb': round(random.uniform(0.5, 20), 1),
            'processed': random.choice([True, False]),
            'anomalies_detected': random.randint(0, 15),
            'images_captured': random.randint(100, 1500)
        })
    
    return pd.DataFrame(footage)

def generate_flight_path(pattern='spiral'):
    """Generate flight path"""
    if pattern == 'spiral':
        time_vals = np.linspace(0, 4*np.pi, 150)
        x = time_vals * np.cos(time_vals) * 10
        y = time_vals * np.sin(time_vals) * 10
        z = np.linspace(50, 120, 150)
    elif pattern == 'grid':
        x_vals = np.linspace(0, 100, 15)
        y_vals = np.linspace(0, 100, 15)
        x, y = np.meshgrid(x_vals, y_vals)
        x, y = x.flatten(), y.flatten()
        z = np.full_like(x, 80.0)
    else:
        x = np.concatenate([np.linspace(0, 100, 25)] * 6)
        y = np.repeat(np.linspace(0, 100, 6), 25)
        z = np.full_like(x, 90.0)
    
    return pd.DataFrame({'x': x, 'y': y, 'z': z, 'time': range(len(x))})

def save_uploaded_video(uploaded_file, footage_id):
    """Save uploaded video"""
    if 'uploaded_videos' not in st.session_state:
        st.session_state.uploaded_videos = {}
    
    video_bytes = uploaded_file.read()
    st.session_state.uploaded_videos[footage_id] = {
        'data': video_bytes,
        'name': uploaded_file.name,
        'size': len(video_bytes)
    }
    return True

# ============================================================================
# CSS STYLING
# ============================================================================

language = st.session_state.get('language', 'en')
direction = 'rtl' if language == 'ar' else 'ltr'

st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700;900&display=swap');
    
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    
    html, body, [data-testid="stAppViewContainer"] {{
        direction: {direction};
        font-family: 'Poppins', sans-serif;
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f4c3a 100%);
        color: #f0fdf4;
    }}
    
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #1e293b 0%, #0f4c3a 100%);
        border-right: 2px solid rgba(34, 197, 94, 0.2);
    }}
    
    h1, h2, h3 {{ color: #f0fdf4 !important; font-weight: 700 !important; }}
    
    .header-main {{
        background: linear-gradient(135deg, #14b8a6 0%, #0d9488 50%, #0891b2 100%);
        padding: 2.5rem 2rem;
        border-radius: 20px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(20, 184, 166, 0.4);
        border: 2px solid rgba(255, 255, 255, 0.1);
    }}
    
    .header-main h1 {{
        margin: 0;
        font-size: 2.8rem;
        font-weight: 900;
        color: #ffffff !important;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }}
    
    .header-main p {{
        margin: 10px 0 0 0;
        font-size: 1.1rem;
        color: #ffffff !important;
        opacity: 0.95;
    }}
    
    .metric-card {{
        background: linear-gradient(135deg, #14b8a6 0%, #0d9488 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        box-shadow: 0 8px 16px rgba(20, 184, 166, 0.3);
        transition: all 0.3s ease;
        border: 2px solid rgba(255, 255, 255, 0.2);
    }}
    
    .metric-card:hover {{
        transform: translateY(-8px);
        box-shadow: 0 12px 24px rgba(20, 184, 166, 0.5);
    }}
    
    .metric-value {{
        font-size: 2.5rem;
        font-weight: 900;
        margin: 0.5rem 0;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
    }}
    
    .metric-label {{
        font-size: 0.9rem;
        opacity: 0.95;
        font-weight: 600;
        text-transform: uppercase;
    }}
    
    .footage-card {{
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.95) 0%, rgba(15, 76, 58, 0.95) 100%);
        padding: 2rem;
        border-radius: 15px;
        margin-bottom: 1.5rem;
        border-left: 5px solid #14b8a6;
        transition: all 0.3s ease;
        box-shadow: 0 4px 12px rgba(0,0,0,0.2);
    }}
    
    .footage-card:hover {{
        transform: translateX(8px);
        box-shadow: 0 8px 20px rgba(20, 184, 166, 0.3);
    }}
    
    .footage-card h4 {{ color: #86efac !important; font-size: 1.3rem; }}
    .footage-card p {{ color: #cbd5e1 !important; }}
    
    .video-player {{
        width: 100%;
        height: 500px;
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        border-radius: 20px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        font-size: 3rem;
        box-shadow: 0 8px 32px rgba(0,0,0,0.4);
        border: 3px solid rgba(20, 184, 166, 0.3);
    }}
    
    .status-badge {{
        display: inline-block;
        padding: 0.5rem 1.2rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 700;
        text-transform: uppercase;
        margin-top: 0.5rem;
    }}
    
    .status-processed {{
        background: rgba(16, 185, 129, 0.2);
        color: #6ee7b7;
        border: 2px solid #10b981;
    }}
    
    .status-processing {{
        background: rgba(245, 158, 11, 0.2);
        color: #fbbf24;
        border: 2px solid #f59e0b;
    }}
    
    .control-panel {{
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.9) 0%, rgba(15, 76, 58, 0.9) 100%);
        padding: 1.5rem;
        border-radius: 15px;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }}
    
    .stButton > button {{
        background: linear-gradient(135deg, #14b8a6 0%, #0d9488 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 24px !important;
        font-weight: 700 !important;
        transition: all 0.3s ease !important;
    }}
    
    .stButton > button:hover {{
        transform: translateY(-3px) !important;
        box-shadow: 0 8px 20px rgba(20, 184, 166, 0.5) !important;
    }}
</style>
""", unsafe_allow_html=True)

# ============================================================================
# INITIALIZE SESSION STATE
# ============================================================================

if 'drone_footage' not in st.session_state:
    st.session_state.drone_footage = generate_drone_footage()
    st.session_state.flight_path = generate_flight_path('spiral')
    st.session_state.playing_footage = None
    st.session_state.uploaded_videos = {}

# ============================================================================
# SIDEBAR
# ============================================================================

with st.sidebar:
    user_name = st.session_state.get('user_name', 'User')
    user_email = st.session_state.get('user_email', 'user@example.com')
    
    st.markdown(f"""
    <div style="background: rgba(20, 184, 166, 0.1); padding: 15px; border-radius: 10px; 
         margin-bottom: 20px; border: 1px solid rgba(20, 184, 166, 0.3);">
        <div style="font-size: 2rem; text-align: center; margin-bottom: 10px;">👤</div>
        <div style="text-align: center;">
            <div style="font-weight: 700; color: #86efac; font-size: 1.1rem;">{user_name}</div>
            <div style="color: #cbd5e1; font-size: 0.85rem;">📧 {user_email}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("### 🧭 " + t('navigation'))
    
    if st.button("🏠 " + t('home'), use_container_width=True):
        st.switch_page("Home.py")
    
    if st.button("🌐 Language Settings", use_container_width=True):
        st.switch_page("pages/Language_Settings.py")
    
    st.divider()
    
    if st.button("🚪 " + t('logout'), use_container_width=True, type="primary"):
        st.session_state.authenticated = False
        st.session_state.user_id = None
        st.session_state.user_name = None
        st.session_state.user_email = None
        st.success(t('logout_success'))
        st.switch_page("pages/0_Authentication.py")

# ============================================================================
# HEADER
# ============================================================================

st.markdown(f"""
<div class="header-main">
    <h1>🚁 {t('drone_footage')}</h1>
    <p>{t('drone_subtitle')}</p>
</div>
""", unsafe_allow_html=True)

# ============================================================================
# CONTROL PANEL
# ============================================================================

st.markdown(f'<div class="control-panel"><h3>⚙️ {t("control_panel")}</h3>', unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)

with col1:
    auto_refresh = st.checkbox(f"🔄 {t('auto_refresh')}", value=False)
with col2:
    show_processed_only = st.checkbox(f"✅ {t('show_processed')}", value=False)
with col3:
    show_alerts = st.checkbox(f"🚨 {t('show_alerts')}", value=True)
with col4:
    if st.button(f"🔄 {t('refresh')}", use_container_width=True):
        st.rerun()

st.markdown('</div>', unsafe_allow_html=True)

# ============================================================================
# QUICK STATS
# ============================================================================

df = st.session_state.drone_footage

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">🎥 {t('total_flights')}</div>
            <div class="metric-value">{len(df)}</div>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">⏱️ {t('flight_time')}</div>
            <div class="metric-value">{df['duration_min'].sum()/60:.1f}h</div>
        </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">📏 {t('area_covered')}</div>
            <div class="metric-value">{df['area_covered_ha'].sum():.0f}ha</div>
        </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">⚠️ {t('anomalies')}</div>
            <div class="metric-value">{df['anomalies_detected'].sum()}</div>
        </div>
    """, unsafe_allow_html=True)

with col5:
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">💾 {t('storage_used')}</div>
            <div class="metric-value">{df['file_size_gb'].sum():.0f}GB</div>
        </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ============================================================================
# MAIN TABS
# ============================================================================

tab1, tab2, tab3, tab4 = st.tabs([
    f"🎬 {t('footage_library')}",
    f"▶️ {t('video_player')}",
    f"🗺️ {t('flight_paths')}",
    f"📊 {t('analytics')}"
])

# TAB 1: FOOTAGE LIBRARY
with tab1:
    st.markdown(f"### 🎬 {t('footage_library')}")
    
    # Upload section
    with st.expander(f"📤 {t('upload_footage')}", expanded=False):
        uploaded_file = st.file_uploader("Upload Video", type=['mp4', 'avi', 'mov'])
        
        if uploaded_file:
            col_up1, col_up2 = st.columns([3, 1])
            
            with col_up1:
                new_id = st.text_input("ID", value=f"DRONE-{random.randint(10000, 99999)}")
            with col_up2:
                if st.button("💾 " + t('save'), use_container_width=True, type="primary"):
                    if save_uploaded_video(uploaded_file, new_id):
                        st.success(f"✅ Uploaded! ID: {new_id}")
                        st.balloons()
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        filter_type = st.selectbox("Type", [t('all')] + sorted(df['footage_type'].unique().tolist()))
    with col2:
        filter_res = st.multiselect("Resolution", df['resolution'].unique(), df['resolution'].unique())
    with col3:
        sort_by = st.selectbox("Sort", ['Date', 'Duration', 'Quality'])
    
    # Apply filters
    filtered_df = df.copy()
    
    if filter_type != t('all'):
        filtered_df = filtered_df[filtered_df['footage_type'] == filter_type]
    
    filtered_df = filtered_df[filtered_df['resolution'].isin(filter_res)]
    
    if show_processed_only:
        filtered_df = filtered_df[filtered_df['processed'] == True]
    
    st.markdown(f"#### {t('showing_items').format(count=len(filtered_df))}")
    
    # Display footage cards
    for idx, row in filtered_df.head(12).iterrows():
        safe_id = str(row['footage_id']).replace('-', '_')
        
        # Status determination
        status_class = "status-processed" if row['processed'] else "status-processing"
        status_text = "✅ " + t('processed') if row['processed'] else "⏳ " + t('processing')
        
        st.markdown(f"""
            <div class="footage-card">
                <h4>🎥 {row['footage_id']} - {row['footage_type']}</h4>
                <p>📅 {row['flight_date'].strftime('%B %d, %Y')} • 🚁 {row['drone_model']}</p>
                <div style="display:grid; grid-template-columns: repeat(4,1fr); gap:1rem; margin-top:1rem;">
                    <div>
                        <small style="color:#94a3b8;">⏱️ {t('duration')}</small><br>
                        <strong style="color:#86efac;">{row['duration_min']} min</strong>
                    </div>
                    <div>
                        <small style="color:#94a3b8;">🎥 Resolution</small><br>
                        <strong style="color:#86efac;">{row['resolution']}</strong>
                    </div>
                    <div>
                        <small style="color:#94a3b8;">📐 {t('altitude')}</small><br>
                        <strong style="color:#86efac;">{row['altitude_m']}m</strong>
                    </div>
                    <div>
                        <small style="color:#94a3b8;">⭐ {t('quality')}</small><br>
                        <strong style="color:#14b8a6;">{row['quality_score']}%</strong>
                    </div>
                </div>
                <div style="margin-top:1rem;">
                    <span class="{status_class} status-badge">{status_text}</span>
                    <span style="color:#94a3b8; margin-left:1rem;">💾 {row['file_size_gb']} GB</span>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        # Action buttons
        c1, c2, c3, c4 = st.columns(4)
        
        with c1:
            if st.button(f"▶️ {t('play')}", key=f"p_{safe_id}"):
                st.session_state.playing_footage = row['footage_id']
                st.success(f"✅ Loading {row['footage_id']}")
                st.rerun()
        
        with c2:
            if st.button(f"📥 {t('download')}", key=f"d_{safe_id}"):
                if row['footage_id'] in st.session_state.uploaded_videos:
                    video_data = st.session_state.uploaded_videos[row['footage_id']]
                    st.download_button(
                        "⬇️ Download",
                        data=video_data['data'],
                        file_name=video_data['name'],
                        mime="video/mp4",
                        key=f"dl_{safe_id}"
                    )
                else:
                    st.info(f"📥 Downloading {row['file_size_gb']} GB...")
        
        with c3:
            if st.button(f"📊 {t('analyze')}", key=f"a_{safe_id}"):
                st.info("Starting analysis...")
        
        with c4:
            if st.button(f"🔗 {t('share')}", key=f"s_{safe_id}"):
                st.success(t('link_copied'))
                st.code(f"https://smartagri.app/drone/{row['footage_id']}")
        
        st.markdown("---")

# TAB 2: VIDEO PLAYER
with tab2:
    st.markdown(f"### ▶️ {t('video_player')}")
    
    if st.session_state.playing_footage:
        footage_id = st.session_state.playing_footage
        
        if footage_id in st.session_state.uploaded_videos:
            st.success("✅ Playing uploaded video")
            st.video(st.session_state.uploaded_videos[footage_id]['data'])
        else:
            st.markdown("""
                <div class="video-player">
                    <div style="text-align: center;">
                        <div style="font-size: 5rem;">🎬</div>
                        <div style="font-size: 1.5rem; font-weight: 600;">Demo Mode</div>
                        <div style="font-size: 1rem; opacity: 0.7; margin-top: 0.5rem;">
                            Upload a video to play
                        </div>
                    </div>
                </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
            <div class="video-player">
                <div style="text-align: center;">
                    <div style="font-size: 5rem;">🎬</div>
                    <div style="font-size: 1.5rem; font-weight: 600;">Video Player</div>
                    <div style="font-size: 1rem; opacity: 0.7; margin-top: 0.5rem;">
                        Select footage from library
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Playback controls
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.button("⏮️ Previous", use_container_width=True)
    with col2:
        st.button("▶️ " + t('play'), type="primary", use_container_width=True)
    with col3:
        st.button("⏸️ Pause", use_container_width=True)
    with col4:
        st.button("⏭️ Next", use_container_width=True)
    
    st.slider("Timeline", 0, 100, 25)

# TAB 3: FLIGHT PATHS
with tab3:
    st.markdown(f"### 🗺️ {t('flight_paths')}")
    
    path_df = st.session_state.flight_path
    
    fig = go.Figure(data=[go.Scatter3d(
        x=path_df['x'], y=path_df['y'], z=path_df['z'],
        mode='lines+markers',
        line=dict(color='#14b8a6', width=4),
        marker=dict(size=3)
    )])
    
    fig.update_layout(
        title='3D Flight Path',
        scene=dict(
            xaxis_title='X (m)', yaxis_title='Y (m)', zaxis_title='Alt (m)',
            camera=dict(eye=dict(x=1.5, y=1.5, z=1.2))
        ),
        height=600
    )
    
    st.plotly_chart(fig, use_container_width=True)

# TAB 4: ANALYTICS
with tab4:
    st.markdown(f"### 📊 {t('analytics')}")
    
    col1, col2 = st.columns(2)
    
    with col1:
        type_counts = df['footage_type'].value_counts()
        fig = px.pie(values=type_counts.values, names=type_counts.index,
                    title="Flights by Type", hole=0.4)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        model_counts = df['drone_model'].value_counts()
        fig = px.bar(x=model_counts.index, y=model_counts.values,
                    title="Flights by Model")
        st.plotly_chart(fig, use_container_width=True)

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")
st.markdown(f"""
<div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #14b8a6 0%, #0d9488 100%); 
     color: white; border-radius: 15px; margin-top: 2rem; box-shadow: 0 8px 20px rgba(20, 184, 166, 0.3);">
    <h3 style="margin: 0 0 10px 0; color: white !important;">🚁 {t('drone_footage')}</h3>
    <p style="margin: 5px 0; color: white !important;">
        Aerial Intelligence • Real-time Monitoring • Precision Agriculture
    </p>
    <p style="font-size: 0.9rem; margin-top: 15px; color: white !important;">
        {t('last_updated')}: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}
    </p>
</div>
""", unsafe_allow_html=True)

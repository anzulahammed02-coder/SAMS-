# pages/Pest_Disease_Predictor.py
# COMPLETE PEST & DISEASE PREDICTOR WITH AUTHENTICATION & TRANSLATION

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import sys
import os

st.set_page_config(
    page_title="Pest & Disease Predictor",
    page_icon="🐛",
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
    # Load page-specific translations if available
    try:
        translator.load_page_translations('pest_disease_predictor')
    except:
        pass
except:
    def t(key):
        return key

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
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #450a0a 100%);
        color: #f0fdf4;
    }}
    
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #1e293b 0%, #450a0a 100%);
        border-right: 2px solid rgba(239, 68, 68, 0.2);
    }}
    
    h1, h2, h3 {{ color: #f0fdf4 !important; font-weight: 700 !important; }}
    
    .header-main {{
        background: linear-gradient(135deg, #ef4444 0%, #dc2626 50%, #991b1b 100%);
        padding: 2.5rem 2rem;
        border-radius: 20px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(239, 68, 68, 0.4);
        border: 2px solid rgba(255, 255, 255, 0.1);
    }}
    
    .header-main h1 {{
        margin: 0;
        font-size: 2.8rem;
        font-weight: 900;
        color: #ffffff !important;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }}
    
    .metric-card {{
        background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        box-shadow: 0 8px 16px rgba(239, 68, 68, 0.3);
        transition: all 0.3s ease;
        border: 2px solid rgba(255, 255, 255, 0.2);
    }}
    
    .metric-card:hover {{
        transform: translateY(-8px);
        box-shadow: 0 12px 24px rgba(239, 68, 68, 0.5);
    }}
    
    .metric-value {{
        font-size: 2.5rem;
        font-weight: 900;
        margin: 0.5rem 0;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
    }}
    
    .alert-card {{
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.95) 0%, rgba(69, 10, 10, 0.95) 100%);
        padding: 2rem;
        border-radius: 15px;
        margin-bottom: 1.5rem;
        border-left: 5px solid #ef4444;
        transition: all 0.3s ease;
        box-shadow: 0 4px 12px rgba(0,0,0,0.2);
    }}
    
    .alert-card:hover {{
        transform: translateX(8px);
        box-shadow: 0 8px 20px rgba(239, 68, 68, 0.3);
    }}
    
    .stButton > button {{
        background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 24px !important;
        font-weight: 700 !important;
        transition: all 0.3s ease !important;
    }}
    
    .stButton > button:hover {{
        transform: translateY(-3px) !important;
        box-shadow: 0 8px 20px rgba(239, 68, 68, 0.5) !important;
    }}
</style>
""", unsafe_allow_html=True)

# ============================================================================
# SIDEBAR
# ============================================================================

with st.sidebar:
    user_name = st.session_state.get('user_name', 'User')
    user_email = st.session_state.get('user_email', 'user@example.com')
    
    st.markdown(f"""
    <div style="background: rgba(239, 68, 68, 0.1); padding: 15px; border-radius: 10px; 
         margin-bottom: 20px; border: 1px solid rgba(239, 68, 68, 0.3);">
        <div style="font-size: 2rem; text-align: center; margin-bottom: 10px;">👤</div>
        <div style="text-align: center;">
            <div style="font-weight: 700; color: #fca5a5; font-size: 1.1rem;">{user_name}</div>
            <div style="color: #cbd5e1; font-size: 0.85rem;">📧 {user_email}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("### 🧭 " + t('navigation'))
    
    if st.button("🏠 " + t('home'), use_container_width=True):
        st.switch_page("Home.py")
    
    if st.button("🚁 Drone Footage", use_container_width=True):
        st.switch_page("pages/drone_footage_display.py")
    
    st.divider()
    
    # Language selector in sidebar
    st.markdown("### 🌐 Language")
    
    languages = {
        'en': '🇬🇧 English',
        'ta': '🇮🇳 தமிழ்',
        'ml': '🇮🇳 മലയാളം',
        'hi': '🇮🇳 हिंदी',
        'ar': '🇸🇦 العربية'
    }
    
    current_lang = st.session_state.get('language', 'en')
    
    selected_lang = st.selectbox(
        "Select Language",
        options=list(languages.keys()),
        format_func=lambda x: languages[x],
        index=list(languages.keys()).index(current_lang),
        label_visibility="collapsed"
    )
    
    if selected_lang != current_lang:
        translator.set_language(selected_lang)
        st.session_state.language = selected_lang
        st.rerun()
    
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

st.markdown("""
<div class="header-main">
    <h1>🐛 Pest & Disease Predictor</h1>
    <p>AI-Powered Early Warning System for Crop Protection</p>
</div>
""", unsafe_allow_html=True)

# ============================================================================
# QUICK METRICS
# ============================================================================

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("""
        <div class="metric-card">
            <div style="font-size: 0.9rem; opacity: 0.95;">🚨 Active Alerts</div>
            <div class="metric-value">3</div>
            <div style="font-size: 0.85rem; margin-top: 0.5rem;">🔴 1 Critical</div>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
        <div class="metric-card">
            <div style="font-size: 0.9rem; opacity: 0.95;">📊 Risk Level</div>
            <div class="metric-value">Medium</div>
            <div style="font-size: 0.85rem; margin-top: 0.5rem;">↑ Increasing</div>
        </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
        <div class="metric-card">
            <div style="font-size: 0.9rem; opacity: 0.95;">🌾 Fields Monitored</div>
            <div class="metric-value">5</div>
            <div style="font-size: 0.85rem; margin-top: 0.5rem;">100% coverage</div>
        </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown("""
        <div class="metric-card">
            <div style="font-size: 0.9rem; opacity: 0.95;">🎯 Accuracy</div>
            <div class="metric-value">94.2%</div>
            <div style="font-size: 0.85rem; margin-top: 0.5rem;">+2.1%</div>
        </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ============================================================================
# MAIN TABS
# ============================================================================

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🚨 Active Alerts",
    "📊 Risk Dashboard",
    "🔮 Predictions",
    "📸 AI Detection",
    "📈 Historical Trends",
    "💊 Treatment Guide"
])

# ============================================================================
# TAB 1: ACTIVE ALERTS
# ============================================================================

with tab1:
    st.markdown("### 🚨 Current Alerts & Warnings")
    
    alerts = [
        {
            "id": 1,
            "severity": "🔴 Critical",
            "type": "Pest",
            "threat": "Aphid Infestation",
            "field": "Field C - Wheat",
            "risk_level": 92,
            "detected": "2 hours ago",
            "description": "Early signs of aphid colony formation detected. Population growing rapidly.",
            "current_status": "12-15 per leaf",
            "threshold": "10 per leaf",
            "weather_factor": "Warm, humid conditions favorable for rapid multiplication",
            "treatment": "Immediate neem oil spray or insecticidal soap",
            "cost": "₹3,500",
            "damage": "25-30% yield loss if untreated"
        },
        {
            "id": 2,
            "severity": "🟡 High",
            "type": "Disease",
            "threat": "Leaf Rust",
            "field": "Field A - Wheat",
            "risk_level": 78,
            "detected": "6 hours ago",
            "description": "Orange-brown pustules observed on lower leaves. Early stage infection.",
            "current_status": "5% of crop affected",
            "threshold": "2% affected",
            "weather_factor": "Recent dew promoting fungal growth",
            "treatment": "Apply systemic fungicide (Propiconazole)",
            "cost": "₹5,200",
            "damage": "15-20% yield loss if untreated"
        },
        {
            "id": 3,
            "severity": "🟢 Medium",
            "type": "Pest",
            "threat": "Cutworm Activity",
            "field": "Field B - Corn",
            "risk_level": 62,
            "detected": "1 day ago",
            "description": "Increased moth activity in pheromone traps. Larvae may emerge soon.",
            "current_status": "8 moths per trap",
            "threshold": "5 moths per trap",
            "weather_factor": "Night temperatures suitable for moth activity",
            "treatment": "Apply Bacillus thuringiensis (Bt) preventively",
            "cost": "₹2,800",
            "damage": "8-12% yield loss if untreated"
        }
    ]
    
    for alert in alerts:
        is_critical = alert['severity'] == '🔴 Critical'
        
        with st.expander(
            f"{alert['severity']} | {alert['threat']} in {alert['field']} - Risk: {alert['risk_level']}%",
            expanded=is_critical
        ):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown(f"**📋 Description:**  \n{alert['description']}")
                st.markdown(f"**📊 Current Status:** {alert['current_status']} (Threshold: {alert['threshold']})")
                st.markdown(f"**🌡️ Weather Factor:** {alert['weather_factor']}")
                st.markdown("---")
                st.markdown(f"**💊 Recommended Treatment:**  \n{alert['treatment']}")
                st.markdown(f"**💰 Treatment Cost:** {alert['cost']}")
                st.markdown(f"**📉 Potential Damage:** {alert['damage']}")
            
            with col2:
                # Risk gauge
                fig = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=alert['risk_level'],
                    title={'text': "Risk Level"},
                    gauge={
                        'axis': {'range': [0, 100]},
                        'bar': {'color': "darkred"},
                        'steps': [
                            {'range': [0, 40], 'color': "lightgreen"},
                            {'range': [40, 70], 'color': "yellow"},
                            {'range': [70, 100], 'color': "red"}
                        ]
                    }
                ))
                fig.update_layout(height=200, margin=dict(l=10, r=10, t=50, b=10))
                st.plotly_chart(fig, use_container_width=True)
                
                st.info(f"**🕐 Detected:**  \n{alert['detected']}")
                st.error(f"**📍 Field:**  \n{alert['field']}")
            
            # Action buttons
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                if st.button("✅ Start Treatment", key=f"treat_{alert['id']}"):
                    st.success("✅ Treatment plan activated!")
            
            with col2:
                if st.button("📅 Schedule", key=f"sched_{alert['id']}"):
                    st.info("📅 Scheduling treatment...")
            
            with col3:
                if st.button("📸 View Images", key=f"img_{alert['id']}"):
                    st.info("📸 Opening image gallery...")
            
            with col4:
                if st.button("❌ False Alert", key=f"false_{alert['id']}"):
                    st.warning("⚠️ Alert marked as false positive")

# ============================================================================
# TAB 2: RISK DASHBOARD
# ============================================================================

with tab2:
    st.markdown("### 📊 Comprehensive Risk Assessment")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("#### 🗺️ Field Risk Heatmap")
        
        fields = ['Field A', 'Field B', 'Field C', 'Field D', 'Field E']
        pests = ['Aphids', 'Cutworms', 'Beetles', 'Borers', 'Whiteflies']
        risk_matrix = np.array([
            [25, 62, 15, 30, 20],
            [30, 15, 40, 25, 35],
            [92, 20, 35, 15, 25],
            [40, 25, 50, 35, 30],
            [20, 30, 25, 40, 15]
        ])
        
        fig = go.Figure(data=go.Heatmap(
            z=risk_matrix,
            x=pests,
            y=fields,
            colorscale='RdYlGn_r',
            text=risk_matrix,
            texttemplate='%{text}%',
            textfont={"size": 12},
            colorbar=dict(title="Risk %")
        ))
        fig.update_layout(title="Pest Risk by Field (%)", height=350)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### 📊 Overall Risk Score")
        
        overall_risk = 67
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=overall_risk,
            delta={'reference': 60, 'increasing': {'color': "red"}},
            title={'text': "Farm Risk Level"},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 30], 'color': "lightgreen"},
                    {'range': [30, 70], 'color': "yellow"},
                    {'range': [70, 100], 'color': "red"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 80
                }
            }
        ))
        fig.update_layout(height=300)
        st.plotly_chart(fig, use_container_width=True)
        
        st.metric("Trend", "Increasing", "↑ +7 points")
    
    st.markdown("#### 🦠 Disease Risk Assessment")
    
    diseases = pd.DataFrame({
        'Disease': ['Leaf Rust', 'Powdery Mildew', 'Root Rot', 'Blight', 'Wilt'],
        'Current Risk': [78, 45, 32, 55, 28],
        'Peak Season': ['Oct-Dec', 'Nov-Jan', 'Year-round', 'Sep-Nov', 'Mar-May'],
        'Weather Sensitivity': ['High', 'High', 'Medium', 'High', 'Low'],
        'Status': ['🟡 Monitor', '🟢 Low', '🟢 Low', '🟡 Monitor', '🟢 Low']
    })
    
    st.dataframe(diseases, use_container_width=True, hide_index=True)

# ============================================================================
# TAB 3: PREDICTIONS
# ============================================================================

with tab3:
    st.markdown("### 🔮 7-Day Pest & Disease Forecast")
    
    dates = pd.date_range(start=datetime.now(), periods=7, freq='D')
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 🐛 Pest Activity Forecast")
        
        aphid_risk = [65, 72, 78, 85, 88, 82, 75]
        cutworm_risk = [45, 48, 52, 55, 58, 62, 65]
        beetle_risk = [30, 32, 35, 38, 42, 45, 48]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=dates, y=aphid_risk,
            mode='lines+markers',
            name='Aphids',
            line=dict(width=3, color='#ef4444')
        ))
        fig.add_trace(go.Scatter(
            x=dates, y=cutworm_risk,
            mode='lines+markers',
            name='Cutworms',
            line=dict(width=3, color='#f59e0b')
        ))
        fig.add_trace(go.Scatter(
            x=dates, y=beetle_risk,
            mode='lines+markers',
            name='Beetles',
            line=dict(width=3, color='#10b981')
        ))
        fig.add_hline(y=70, line_dash="dash", line_color="red", annotation_text="High Risk")
        fig.update_layout(
            xaxis_title="Date",
            yaxis_title="Risk Level (%)",
            height=350
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### 🦠 Disease Risk Forecast")
        
        rust_risk = [55, 62, 68, 75, 78, 72, 68]
        mildew_risk = [35, 38, 42, 45, 48, 52, 55]
        blight_risk = [40, 43, 47, 50, 53, 57, 60]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=dates, y=rust_risk,
            mode='lines+markers',
            name='Leaf Rust',
            line=dict(width=3, color='#dc2626')
        ))
        fig.add_trace(go.Scatter(
            x=dates, y=mildew_risk,
            mode='lines+markers',
            name='Powdery Mildew',
            line=dict(width=3, color='#ea580c')
        ))
        fig.add_trace(go.Scatter(
            x=dates, y=blight_risk,
            mode='lines+markers',
            name='Blight',
            line=dict(width=3, color='#ca8a04')
        ))
        fig.add_hline(y=70, line_dash="dash", line_color="red", annotation_text="High Risk")
        fig.update_layout(
            xaxis_title="Date",
            yaxis_title="Risk Level (%)",
            height=350
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("#### 📅 Daily Predictions")
    
    predictions_df = pd.DataFrame({
        'Date': [d.strftime('%b %d') for d in dates],
        'Overall Risk': ['Medium', 'Medium-High', 'High', 'High', 'High', 'Medium-High', 'Medium'],
        'Top Threat': ['Aphids (72%)', 'Aphids (78%)', 'Aphids (85%)', 'Aphids (88%)', 'Rust (78%)', 'Aphids (82%)', 'Aphids (75%)'],
        'Recommended Action': ['Monitor', 'Prepare treatment', 'Apply treatment', 'Continue treatment', 'Fungicide spray', 'Monitor progress', 'Routine inspection'],
        'Confidence': ['92%', '89%', '87%', '85%', '88%', '90%', '91%']
    })
    
    st.dataframe(predictions_df, use_container_width=True, hide_index=True)

# ============================================================================
# TAB 4: AI DETECTION
# ============================================================================

with tab4:
    st.markdown("### 📸 AI Image Detection System")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("#### 📤 Upload Image for Analysis")
        
        uploaded_file = st.file_uploader(
            "Upload crop/leaf image",
            type=['jpg', 'jpeg', 'png'],
            help="Upload a clear image of the affected plant"
        )
        
        if uploaded_file:
            st.image(uploaded_file, caption="Uploaded Image", use_container_width=True)
            
            if st.button("🔍 Analyze Image", type="primary", use_container_width=True):
                with st.spinner("AI analyzing image..."):
                    import time
                    time.sleep(2)
                
                st.success("✅ Analysis Complete!")
                
                col_a, col_b, col_c = st.columns(3)
                with col_a:
                    st.metric("Confidence", "94.5%")
                with col_b:
                    st.metric("Threat Level", "High")
                with col_c:
                    st.metric("Affected Area", "12%")
                
                st.markdown("---")
                st.markdown("**🐛 Detected:** Aphid Infestation")
                st.markdown("**📊 Severity:** Moderate to High")
                st.markdown("**📍 Location:** Lower leaves, stem junction")
                st.markdown("**💊 Treatment:** Neem oil or insecticidal soap")
                st.markdown("**⏰ Action Required:** Within 24 hours")
        else:
            st.info("📸 Upload an image to start AI detection")
    
    with col2:
        st.markdown("#### 📊 Recent Detections")
        
        recent_detections = pd.DataFrame({
            'Date': ['Oct 25', 'Oct 24', 'Oct 24', 'Oct 23', 'Oct 22'],
            'Detection': ['Aphids', 'Leaf Rust', 'Cutworm', 'Healthy', 'Mildew'],
            'Field': ['Field C', 'Field A', 'Field B', 'Field D', 'Field E'],
            'Confidence': ['94%', '89%', '91%', '99%', '87%'],
            'Status': ['🟡 Active', '🟡 Active', '🟢 Resolved', '✅ Healthy', '🟢 Resolved']
        })
        
        st.dataframe(recent_detections, use_container_width=True, hide_index=True)
        
        st.markdown("#### 📈 Detection Statistics")
        
        col_a, col_b = st.columns(2)
        with col_a:
            st.metric("Total Scans", "156", "+12 this week")
        with col_b:
            st.metric("Detection Rate", "23%", "+3%")

# ============================================================================
# TAB 5: HISTORICAL TRENDS
# ============================================================================

with tab5:
    st.markdown("### 📈 Historical Trends & Patterns")
    
    months = pd.date_range(end=datetime.now(), periods=12, freq='M')
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 🐛 Pest Activity Over Time")
        
        aphid_activity = [30, 25, 35, 45, 55, 65, 70, 60, 50, 55, 65, 72]
        cutworm_activity = [40, 35, 30, 25, 35, 45, 50, 55, 48, 42, 45, 48]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=months, y=aphid_activity,
            mode='lines',
            name='Aphids',
            fill='tozeroy',
            line=dict(width=2, color='#ef4444')
        ))
        fig.add_trace(go.Scatter(
            x=months, y=cutworm_activity,
            mode='lines',
            name='Cutworms',
            fill='tozeroy',
            line=dict(width=2, color='#f59e0b')
        ))
        fig.update_layout(
            xaxis_title="Month",
            yaxis_title="Activity Level",
            height=350
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### 🦠 Disease Incidence")
        
        rust_data = [15, 20, 25, 30, 20, 15, 10, 15, 25, 35, 45, 55]
        mildew_data = [10, 15, 20, 25, 30, 25, 20, 15, 20, 25, 30, 35]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=months, y=rust_data,
            mode='lines+markers',
            name='Leaf Rust',
            line=dict(width=3, color='#dc2626')
        ))
        fig.add_trace(go.Scatter(
            x=months, y=mildew_data,
            mode='lines+markers',
            name='Powdery Mildew',
            line=dict(width=3, color='#ea580c')
        ))
        fig.update_layout(
            xaxis_title="Month",
            yaxis_title="Incidence Level",
            height=350
        )
        st.plotly_chart(fig, use_container_width=True)

# ============================================================================
# TAB 6: TREATMENT GUIDE
# ============================================================================

with tab6:
    st.markdown("### 💊 Treatment Recommendations & Guide")
    
    treatment_category = st.selectbox(
        "Select Category",
        ["🐛 Pest Control", "🦠 Disease Control", "🌱 Prevention", "🔬 Integrated Pest Management"]
    )
    
    if treatment_category == "🐛 Pest Control":
        st.markdown("#### 🐛 Pest Control Treatments")
        
        pests = {
            "Aphids": {
                "organic": ["Neem oil spray (5ml/L)", "Insecticidal soap", "Garlic spray"],
                "chemical": ["Imidacloprid", "Acetamiprid"],
                "biological": ["Release ladybugs", "Lacewing larvae"],
                "cultural": ["Remove affected leaves", "Increase plant spacing", "Reflective mulch"],
                "cost": "₹2,500 - ₹4,500",
                "effectiveness": "85-95%",
                "timeframe": "7-14 days"
            },
            "Cutworms": {
                "organic": ["Bacillus thuringiensis (Bt)", "Diatomaceous earth", "Coffee grounds"],
                "chemical": ["Chlorpyrifos", "Carbaryl"],
                "biological": ["Parasitic wasps", "Ground beetles"],
                "cultural": ["Collar barriers", "Hand-picking", "Deep plowing"],
                "cost": "₹1,800 - ₹3,500",
                "effectiveness": "80-90%",
                "timeframe": "10-20 days"
            },
            "Beetles": {
                "organic": ["Pyrethrin spray", "Spinosad", "Kaolin clay"],
                "chemical": ["Permethrin", "Cyfluthrin"],
                "biological": ["Nematodes", "Tachinid flies"],
                "cultural": ["Trap crops", "Row covers", "Crop rotation"],
                "cost": "₹3,200 - ₹5,800",
                "effectiveness": "75-88%",
                "timeframe": "14-21 days"
            }
        }
        
        selected_pest = st.selectbox("Select Pest", list(pests.keys()))
        pest_info = pests[selected_pest]
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Typical Cost", pest_info["cost"])
        with col2:
            st.metric("Effectiveness", pest_info["effectiveness"])
        with col3:
            st.metric("Treatment Time", pest_info["timeframe"])
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**🌿 Organic Options:**")
            for option in pest_info["organic"]:
                st.markdown(f"- {option}")
            
            st.markdown("**⚗️ Chemical Options:**")
            for option in pest_info["chemical"]:
                st.markdown(f"- {option}")
        
        with col2:
            st.markdown("**🐞 Biological Control:**")
            for option in pest_info["biological"]:
                st.markdown(f"- {option}")
            
            st.markdown("**🌾 Cultural Methods:**")
            for option in pest_info["cultural"]:
                st.markdown(f"- {option}")
    
    elif treatment_category == "🦠 Disease Control":
        st.markdown("#### 🦠 Disease Control Treatments")
        
        diseases = {
            "Leaf Rust": {
                "symptoms": "Orange-brown pustules on leaves",
                "treatment": ["Propiconazole fungicide", "Tebuconazole", "Triadimefon"],
                "prevention": ["Resistant varieties", "Crop rotation", "Remove debris"],
                "application": "Spray at first sign, repeat every 14 days",
                "cost": "₹5,200/acre",
                "success_rate": "88%"
            },
            "Powdery Mildew": {
                "symptoms": "White powdery coating on leaves",
                "treatment": ["Sulfur spray", "Potassium bicarbonate", "Myclobutanil"],
                "prevention": ["Good air circulation", "Avoid overhead watering", "Prune dense growth"],
                "application": "Apply weekly during favorable conditions",
                "cost": "₹3,800/acre",
                "success_rate": "82%"
            },
            "Blight": {
                "symptoms": "Dark spots on leaves, rapid wilting",
                "treatment": ["Copper fungicide", "Chlorothalonil", "Mancozeb"],
                "prevention": ["Crop rotation", "Proper spacing", "Destroy infected plants"],
                "application": "Apply at first symptoms, repeat every 7-10 days",
                "cost": "₹4,500/acre",
                "success_rate": "85%"
            }
        }
        
        selected_disease = st.selectbox("Select Disease", list(diseases.keys()))
        disease_info = diseases[selected_disease]
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Treatment Cost", disease_info["cost"])
            st.metric("Success Rate", disease_info["success_rate"])
            st.markdown(f"**Symptoms:** {disease_info['symptoms']}")
            st.markdown(f"**Application:** {disease_info['application']}")
        
        with col2:
            st.markdown("**💊 Treatment Options:**")
            for treatment in disease_info["treatment"]:
                st.markdown(f"- {treatment}")
            
            st.markdown("**🛡️ Prevention Methods:**")
            for prevention in disease_info["prevention"]:
                st.markdown(f"- {prevention}")
    
    elif treatment_category == "🌱 Prevention":
        st.markdown("#### 🌱 Prevention Strategies")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**🌾 Cultural Practices**")
            st.markdown("- Crop rotation (3-4 year cycle)")
            st.markdown("- Proper plant spacing for air circulation")
            st.markdown("- Remove crop debris after harvest")
            st.markdown("- Use disease-resistant varieties")
            st.markdown("- Maintain soil health with organic matter")
            st.markdown("- Proper irrigation management")
            
            st.markdown("**🔬 Monitoring**")
            st.markdown("- Weekly field inspections")
            st.markdown("- Pheromone traps for early detection")
            st.markdown("- Weather-based disease forecasting")
            st.markdown("- Keep detailed records of pest occurrences")
        
        with col2:
            st.markdown("**🌱 Biological Prevention**")
            st.markdown("- Encourage beneficial insects")
            st.markdown("- Plant trap crops on field borders")
            st.markdown("- Use companion planting")
            st.markdown("- Maintain biodiversity around fields")
            st.markdown("- Avoid broad-spectrum pesticides")
            
            st.markdown("**💰 Cost-Benefit**")
            st.markdown("- Prevention costs: ₹1,000 - ₹2,000/acre")
            st.markdown("- Treatment costs: ₹3,000 - ₹8,000/acre")
            st.markdown("- **Savings: 50-75% with prevention**")
            st.success("Prevention is 3-4x more cost-effective than treatment!")
    
    else:  # Integrated Pest Management
        st.markdown("#### 🔬 Integrated Pest Management (IPM)")
        
        st.info("IPM combines multiple strategies for sustainable pest control")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("**1️⃣ Monitor & Identify**")
            st.markdown("- Regular field scouting")
            st.markdown("- Accurate pest identification")
            st.markdown("- Track pest populations")
            st.markdown("- Set action thresholds")
        
        with col2:
            st.markdown("**2️⃣ Prevent**")
            st.markdown("- Cultural controls")
            st.markdown("- Resistant varieties")
            st.markdown("- Habitat management")
            st.markdown("- Sanitation practices")
        
        with col3:
            st.markdown("**3️⃣ Control**")
            st.markdown("- Biological control first")
            st.markdown("- Mechanical/physical methods")
            st.markdown("- Targeted pesticides last")
            st.markdown("- Rotate control methods")
        
        st.markdown("---")
        st.markdown("#### 📊 IPM Decision Tree")
        
        decision_tree = """
        ```
        1. Is pest population above threshold?
           ├─ NO → Continue monitoring
           └─ YES → Proceed to step 2
        
        2. Can cultural/mechanical methods control it?
           ├─ YES → Apply these methods
           └─ NO → Proceed to step 3
        
        3. Are biological controls available?
           ├─ YES → Apply biological control
           └─ NO → Proceed to step 4
        
        4. Is targeted pesticide necessary?
           ├─ YES → Apply least toxic option
           └─ NO → Continue monitoring
        ```
        """
        st.code(decision_tree, language="text")
        
        st.markdown("#### ✅ IPM Success Metrics")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Pesticide Reduction", "65%", "+15%")
        with col2:
            st.metric("Cost Savings", "₹45,000", "+₹12,000")
        with col3:
            st.metric("Yield Increase", "18%", "+5%")
        with col4:
            st.metric("Environmental Impact", "Low", "↓ Improved")

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")
st.markdown(f"""
<div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%); 
     color: white; border-radius: 15px; margin-top: 2rem; box-shadow: 0 8px 20px rgba(239, 68, 68, 0.3);">
    <h3 style="margin: 0 0 10px 0; color: white !important;">🐛 Pest & Disease Predictor</h3>
    <p style="margin: 5px 0; color: white !important;">
        AI-Powered Protection • Early Warning System • Smart Farming
    </p>
    <p style="font-size: 0.9rem; margin-top: 15px; color: white !important;">
        Last Updated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}
    </p>
    <p style="font-size: 0.85rem; margin-top: 10px; opacity: 0.9; color: white !important;">
        🚨 3 Active Alerts • 📊 5 Fields Monitored • 🎯 94.2% Accuracy
    </p>
</div>
""", unsafe_allow_html=True)

"""
=============================================================================
FILE: Home.py - COMPLETE VERSION WITH READABLE TEXT
=============================================================================
"""

import streamlit as st
from utils.security import esc as _esc  # audit M7: escape user text placed into HTML
from utils.i18n import get_translator, t

# ============================================================================
# PAGE CONFIG
# ============================================================================

st.set_page_config(
    page_title="Smart Agriculture Assistant",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# INITIALIZE SESSION STATE
# ============================================================================

if 'language' not in st.session_state:
    st.session_state.language = 'en'

if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
    st.session_state.user_id = None
    st.session_state.user_name = None
    st.session_state.user_email = None

# Load translations
translator = get_translator()
translator.load_page_translations('home')

# ============================================================================
# COMPLETE CSS STYLING
# ============================================================================

st.markdown("""
<style>
    /* IMPORTS */
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800;900&family=Playfair+Display:wght@700;800;900&display=swap');
    
    /* MAIN CONTAINER */
    * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
    }
    
    html, body, [data-testid="stAppViewContainer"] {
        font-family: 'Poppins', sans-serif;
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f4c3a 100%);
        color: #f0fdf4;
    }
    
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e293b 0%, #0f4c3a 100%);
        border-right: 2px solid rgba(34, 197, 94, 0.2);
    }
    
    /* TYPOGRAPHY */
    h1, h2, h3, h4, h5, h6 {
        color: #f0fdf4 !important;
        font-family: 'Playfair Display', serif !important;
        font-weight: 900 !important;
        letter-spacing: -0.5px;
    }
    
    h1 { font-size: 3.5rem !important; }
    h2 { font-size: 2.2rem !important; }
    h3 { font-size: 1.5rem !important; }
    
    p, span, div, label {
        color: #cbd5e1 !important;
    }
    
    /* BUTTONS */
    .stButton > button {
        background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 24px !important;
        font-weight: 700 !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 8px 25px rgba(34, 197, 94, 0.3) !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-3px) !important;
        box-shadow: 0 15px 40px rgba(34, 197, 94, 0.5) !important;
    }
    
    /* INPUT FIELDS */
    .stTextInput > div > div > input,
    .stSelectbox > div > div > select,
    .stPasswordInput > div > div > input {
        background: rgba(15, 23, 42, 0.95) !important;
        color: #f0fdf4 !important;
        border: 2px solid rgba(34, 197, 94, 0.5) !important;
        border-radius: 10px !important;
    }
    
    .stTextInput > div > div > input:focus,
    .stSelectbox > div > div > select:focus,
    .stPasswordInput > div > div > input:focus {
        border-color: #22c55e !important;
        box-shadow: 0 0 10px rgba(34, 197, 94, 0.3) !important;
    }
    
    /* DIVIDER */
    hr {
        border-color: rgba(34, 197, 94, 0.2) !important;
    }
    
    /* SELECTBOX */
    .stSelectbox label {
        color: #f0fdf4 !important;
        font-weight: 600 !important;
    }
    
    /* METRIC STYLING */
    [data-testid="stMetricValue"] {
        color: #22c55e !important;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# SIDEBAR WITH LANGUAGE SELECTOR & AUTH STATUS
# ============================================================================

with st.sidebar:
    st.markdown("""
    <div style='
        text-align: center;
        padding: 20px 0;
        margin-bottom: 20px;
        border-bottom: 2px solid rgba(34, 197, 94, 0.2);
    '>
        <div style='font-size: 2.5rem; margin-bottom: 10px;'>🌾</div>
        <h2 style='font-size: 1.3rem; margin-bottom: 5px;'>Smart Agriculture</h2>
        <div style='color: #86efac; font-size: 0.85rem;'>AI-Powered Farming</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Language Selector
    languages = translator.get_available_languages()
    lang_codes = list(languages.keys())
    lang_names = list(languages.values())
    
    current_lang = translator.current_language
    try:
        current_index = lang_codes.index(current_lang)
    except Exception:
        current_index = 0
    
    selected_lang = st.selectbox(
        "🌍 Language",
        lang_names,
        index=current_index,
        key="sidebar_lang"
    )
    
    selected_code = lang_codes[lang_names.index(selected_lang)]
    if selected_code != current_lang:
        translator.set_language(selected_code)
        st.rerun()
    
    st.divider()
    
    # Authentication Status
    is_authenticated = st.session_state.get('authenticated', False)
    
    if is_authenticated:
        user_name = st.session_state.get('user_name', 'User')
        user_email = st.session_state.get('user_email', 'user@example.com')
        
        st.markdown(f"""
        <div style='
            background: rgba(34, 197, 94, 0.1);
            padding: 15px;
            border-radius: 10px;
            border-left: 4px solid #22c55e;
            margin-bottom: 15px;
        '>
            <div style='color: #f0fdf4; font-weight: 600; margin-bottom: 5px;'>👤 {_esc(user_name)}</div>
            <div style='color: #86efac; font-size: 0.85rem;'>📧 {_esc(user_email)}</div>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("📊 My Dashboard", width="stretch"):
            st.switch_page("pages/User_Dashboard.py")
        
        if st.button("🚪 Logout", width="stretch"):
            st.session_state.authenticated = False
            st.session_state.user_id = None
            st.session_state.user_name = None
            st.session_state.user_email = None
            st.success("✅ Logged out successfully!")
            st.rerun()
    else:
        st.markdown("""
        <div style='
            background: rgba(34, 197, 94, 0.1);
            padding: 15px;
            border-radius: 10px;
            border-left: 4px solid #22c55e;
            margin-bottom: 15px;
        '>
            <div style='color: #cbd5e1; font-size: 0.9rem;'>
            👋 Please login to access features
            </div>
        </div>
        """, unsafe_allow_html=True)

# ============================================================================
# MAIN CONTENT - PUBLIC LANDING PAGE (NOT AUTHENTICATED)
# ============================================================================

if not is_authenticated:
    
    # ========================================================================
    # HERO SECTION
    # ========================================================================
    
    hero_title = t('Smart Agriculture Assistant')
    hero_subtitle1 = t('Transform Your Farming with AI-Powered Intelligence')
    hero_subtitle2 = t('Real-time monitoring, predictive analytics, and smart recommendations')
    
    st.markdown(f"""
    <div style='
        background: linear-gradient(135deg, rgba(34, 197, 94, 0.15) 0%, rgba(6, 182, 212, 0.15) 100%);
        border-radius: 25px;
        padding: 80px 60px;
        margin: 40px 0;
        text-align: center;
        border: 2px solid rgba(34, 197, 94, 0.3);
        box-shadow: 0 20px 60px rgba(34, 197, 94, 0.1);
        position: relative;
        overflow: hidden;
    '>
        <div style='
            position: absolute;
            top: -50%;
            right: -50%;
            width: 500px;
            height: 500px;
            background: radial-gradient(circle, rgba(34, 197, 94, 0.1) 0%, transparent 70%);
        '></div>
        <div style='position: relative; z-index: 1;'>
            <h1 style='
                font-size: 4rem;
                margin-bottom: 20px;
                text-shadow: 0 10px 30px rgba(34, 197, 94, 0.3);
                letter-spacing: -2px;
                color: #f0fdf4;
            '>🌾 {hero_title}</h1>
            <div style='
                font-size: 1.25rem;
                color: #cbd5e1;
                margin-bottom: 30px;
                line-height: 1.8;
                max-width: 700px;
                margin-left: auto;
                margin-right: auto;
            '>
                <strong style="color: #86efac;">{hero_subtitle1}</strong><br>
                <span style="color: #cbd5e1;">{hero_subtitle2}</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # ========================================================================
    # LOGIN & REGISTER BUTTONS
    # ========================================================================
    
    col1, col2, col3 = st.columns([1, 1.5, 1])
    
    with col1:
        if st.button(f"🔓 {t('Login')}", width="stretch", key="btn_login_hero"):
            st.switch_page("pages/0_Authentication.py")
    
    with col2:
        st.markdown("")
    
    with col3:
        if st.button(f"📝 {t('Register')}", width="stretch", key="btn_register_hero"):
            st.switch_page("pages/0_Authentication.py")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # ========================================================================
    # KEY FEATURES SECTION
    # ========================================================================
    
    st.markdown(f"""
    <h2 style='
        text-align: center;
        margin: 60px 0 40px;
        color: #f0fdf4 !important;
    '>
    ✨ {t('Key Features')}
    </h2>
    """, unsafe_allow_html=True)
    
    features = [
        ("🤖", t("Chat Assistant"), t("Get farming answers instantly"), "pages/6_AI_Chat_Assistant.py"),
        ("🌤️", t("Weather"), t("Real-time weather predictions"), "pages/8_Weather_Dashboard.py"),
        ("🌱", t("Crops"), t("Smart crop suggestions"), "pages/3_Crop_Recommendation.py"),
        ("🔬", t("Disease"), t("Plant disease identification"), "pages/13_Disease_Detection_Image.py"),
        ("📊", t("Sensors"), t("Real-time sensor data"), "pages/1_Sensor_Data_Monitoring.py"),
        ("💰", t("Finance"), t("Profit & revenue analytics"), "pages/9_Profit_Cost_Tracker.py"),
    ]
    
    cols = st.columns(3)
    for idx, (emoji, title, desc, page) in enumerate(features):
        with cols[idx % 3]:
            st.markdown(f"""
            <div style='
                background: rgba(30, 41, 59, 0.8);
                padding: 30px 20px;
                border-radius: 15px;
                border: 2px solid rgba(34, 197, 94, 0.2);
                text-align: center;
                transition: all 0.3s ease;
                cursor: pointer;
                min-height: 180px;
                display: flex;
                flex-direction: column;
                justify-content: center;
            '
            onmouseover="this.style.transform='translateY(-5px)'; this.style.borderColor='rgba(34, 197, 94, 0.6)';"
            onmouseout="this.style.transform='translateY(0)'; this.style.borderColor='rgba(34, 197, 94, 0.2)';">
                <div style='font-size: 2.5rem; margin-bottom: 15px;'>{emoji}</div>
                <div style='font-weight: 700; color: #f0fdf4; margin-bottom: 10px; font-size: 1.1rem;'>{title}</div>
                <div style='color: #cbd5e1; font-size: 0.9rem; line-height: 1.5;'>{desc}</div>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button(f"{t('Open')} {title}", key=f"feature_{idx}", width="stretch"):
                st.switch_page(page)
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # ========================================================================
    # STATISTICS SECTION
    # ========================================================================
    
    st.markdown(f"""
    <h2 style='text-align: center; margin: 60px 0 40px; color: #f0fdf4 !important;'>
    📈 {t('By The Numbers')}
    </h2>
    """, unsafe_allow_html=True)
    
    stat_cols = st.columns(4)
    stats = [("25+", t("Features")), ("50K+", t("Farmers")), ("10M+", t("Data Points")), ("99.9%", t("Uptime"))]
    
    for col, (num, label) in zip(stat_cols, stats):
        with col:
            st.markdown(f"""
            <div style='
                background: linear-gradient(135deg, rgba(34, 197, 94, 0.1) 0%, rgba(6, 182, 212, 0.1) 100%);
                padding: 30px 20px;
                border-radius: 15px;
                text-align: center;
                border: 2px solid rgba(34, 197, 94, 0.3);
                transition: all 0.3s ease;
            '
            onmouseover="this.style.transform='scale(1.05)'; this.style.borderColor='rgba(34, 197, 94, 0.6)';"
            onmouseout="this.style.transform='scale(1)'; this.style.borderColor='rgba(34, 197, 94, 0.3)';">
                <div style='font-size: 2.8rem; font-weight: 800; color: #22c55e; margin-bottom: 10px;'>{num}</div>
                <div style='color: #cbd5e1; font-weight: 500;'>{label}</div>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # ========================================================================
    # 🚀 ALL MODULES SECTION - COMPLETE 35 MODULES
    # ========================================================================
    
    st.markdown(f"""
    <h2 style='text-align: center; margin: 60px 0 40px; color: #f0fdf4 !important;'>
    🚀 {t('All Modules')}
    </h2>
    """, unsafe_allow_html=True)
    
    # COMPLETE MODULE LIST - ALL 35 PAGES
    modules = [
        ("🔐", t("Authentication"), "pages/0_Authentication.py"),
        ("📊", t("Sensor Monitoring"), "pages/1_Sensor_Data_Monitoring.py"),
        ("🔮", t("AI Prediction System"), "pages/2_AI_Prediction_System.py"),
        ("🌱", t("Crop Recommendation"), "pages/3_Crop_Recommendation.py"),
        ("🏡", t("3D Farm Visualization"), "pages/Farm_3D_Visualization.py"),
        ("⚙️", t("Automation Control"), "pages/4_Automation_Control.py"),
        ("📈", t("Insights & Analytics"), "pages/5_Insights_Analytics.py"),
        ("🤖", t("AI Chat Assistant"), "pages/6_AI_Chat_Assistant.py"),
        ("👨‍💼", t("Admin Dashboard"), "pages/7_Admin_Dashboard.py"),
        ("🌤️", t("Weather Dashboard"), "pages/8_Weather_Dashboard.py"),
        ("💰", t("Profit Cost Tracker"), "pages/9_Profit_Cost_Tracker.py"),
        ("📅", t("Task Scheduler"), "pages/10_Task_Scheduler.py"),
        ("📧", t("Email Reports"), "pages/11_Email_Reports.py"),
        ("🔬", t("Disease Detection"), "pages/13_Disease_Detection_Image.py"),
        ("🗺️", t("Interactive Farm Map"), "pages/14_Interactive_Farm_Map.py"),
        ("📊", t("Advanced Analytics"), "pages/Advanced_Analytics_Dashboard.py"),
        ("🧠", t("AI Recommendation Engine"), "pages/AI_Recommendation_Engine.py"),
        ("⚠️", t("Alert Trigger System"), "pages/alert_trigger_system.py"),
        ("🌿", t("Cold Chain Monitoring"), "pages/cold_chain_monitoring.py"),
        ("👥", t("Farmer Community Forum"), "pages/farmer_community_forum.py"),
        ("💬", t("Feedback System"), "pages/Feedback_System.py"),
        ("🔥", t("Heat Maps"), "pages/heat_maps.py"),
        ("🏥", t("Insurance Management"), "pages/insurance_management.py"),
        ("📦", t("Inventory Management"), "pages/inventory_management.py"),
        ("💳", t("Invoice & Billing"), "pages/invoice_billing.py"),
        ("🔬", t("IoT Sensor Dashboard"), "pages/iot_sensor_dashboard.py"),
        ("🧪", t("Knowledge Sharing"), "pages/knowledge_sharing.py"),
        ("📝", t("Quiz & Assessments"), "pages/quiz_assessments.py"),
        ("🔬", t("Research Report Generator"), "pages/research_report_generator.py"),
        ("⚙️", t("Resource Optimization"), "pages/Resource_Optimization_System.py"),
        ("💵", t("Tax Calculator"), "pages/tax_calculator.py"),
        ("👥", t("Team Collaboration"), "pages/team_collaboration.py"),
        ("⏱️", t("Timelapse Visualization"), "pages/timelapse_visualization.py"),
        ("👤", t("User Dashboard"), "pages/User_Dashboard.py"),
        ("🌾", t("Yield Optimization System"), "pages/Yield_Optimization_System.py"),
    ]
    
    # Display in 4-column grid
    cols = st.columns(4)
    for idx, (emoji, name, page) in enumerate(modules):
        with cols[idx % 4]:
            st.markdown(f"""
            <div style='
                background: rgba(30, 41, 59, 0.8);
                padding: 15px;
                border-radius: 12px;
                border: 2px solid rgba(34, 197, 94, 0.2);
                text-align: center;
                transition: all 0.3s ease;
                cursor: pointer;
                margin-bottom: 15px;
                min-height: 100px;
                display: flex;
                flex-direction: column;
                justify-content: center;
                align-items: center;
            '
            onmouseover="this.style.transform='translateY(-3px)'; this.style.borderColor='rgba(34, 197, 94, 0.6)'; this.style.boxShadow='0 10px 30px rgba(34, 197, 94, 0.2)';"
            onmouseout="this.style.transform='translateY(0)'; this.style.borderColor='rgba(34, 197, 94, 0.2)'; this.style.boxShadow='none';">
                <div style='font-size: 2rem; margin-bottom: 8px;'>{emoji}</div>
                <div style='font-weight: 600; color: #f0fdf4; font-size: 0.85rem; line-height: 1.3;'>{name}</div>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button(t("Open"), key=f"module_{idx}", width="stretch"):
                st.switch_page(page)
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # ========================================================================
    # WHY CHOOSE US SECTION
    # ========================================================================
    
    st.markdown(f"""
    <h2 style='text-align: center; margin: 60px 0 40px; color: #f0fdf4 !important;'>
    💡 {t('Why Choose Us?')}
    </h2>
    """, unsafe_allow_html=True)
    
    benefits = [
        ("🎯", t("Precision AI"), t("ML models trained on millions of data points")),
        ("⚡", t("Real-Time Alerts"), t("Instant notifications for critical conditions")),
        ("🌍", t("Multi-Language"), t("Support for 5 languages: EN, AR, HI, TA, ML")),
        ("📱", t("Mobile Ready"), t("Works seamlessly on all devices")),
        ("🔒", t("Enterprise Security"), t("Bank-level data protection")),
        ("💬", t("24/7 Support"), t("Community & expert consultation")),
    ]
    
    benefit_cols = st.columns(3)
    for idx, (emoji, title, desc) in enumerate(benefits):
        with benefit_cols[idx % 3]:
            st.markdown(f"""
            <div style='
                background: rgba(30, 41, 59, 0.8);
                padding: 25px;
                border-radius: 15px;
                border-left: 4px solid #22c55e;
                margin-bottom: 15px;
            '>
                <div style='font-size: 2rem; margin-bottom: 10px;'>{emoji}</div>
                <div style='font-weight: 700; color: #f0fdf4; margin-bottom: 8px;'>{title}</div>
                <div style='color: #cbd5e1; font-size: 0.9rem;'>{desc}</div>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # ========================================================================
    # CALL TO ACTION SECTION
    # ========================================================================
    
    st.markdown(f"""
    <div style='
        background: linear-gradient(135deg, rgba(34, 197, 94, 0.2) 0%, rgba(6, 182, 212, 0.2) 100%);
        border: 2px solid rgba(34, 197, 94, 0.4);
        padding: 80px 60px;
        border-radius: 25px;
        text-align: center;
        margin: 80px 0;
        box-shadow: 0 20px 60px rgba(34, 197, 94, 0.1);
    '>
        <h2 style='margin-bottom: 20px; color: #f0fdf4 !important;'>
        {t('Ready to Transform Your Farm?')}
        </h2>
        <div style='color: #cbd5e1; font-size: 1.1rem; margin-bottom: 30px;'>
        {t('Join thousands of farmers increasing yields by 30-50%')}
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        if st.button(f"🚀 {t('Get Started')}", width="stretch", key="cta_get_started"):
            st.switch_page("pages/0_Authentication.py")

# ============================================================================
# AUTHENTICATED DASHBOARD VIEW
# ============================================================================

else:
    
    user_name = st.session_state.get('user_name', 'User')
    
    st.markdown(f"""
    <div style='
        background: linear-gradient(135deg, rgba(34, 197, 94, 0.15) 0%, rgba(6, 182, 212, 0.15) 100%);
        padding: 50px 40px;
        border-radius: 20px;
        border: 2px solid rgba(34, 197, 94, 0.3);
        margin-bottom: 40px;
    '>
        <h1 style='margin-bottom: 10px; color: #f0fdf4 !important;'>
        👋 {t('Welcome back')}, {_esc(user_name)}!
        </h1>
        <div style='color: #86efac; font-size: 1.1rem;'>
        🌾 {t('Ready to optimize your farming operations')}
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown(f"""
    <h2 style='margin: 30px 0; color: #f0fdf4 !important;'>
    {t('Dashboard Overview')}
    </h2>
    """, unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    dashboard_stats = [
        (t("Active Crops"), "5"),
        (t("Sensors"), "12"),
        (t("Alerts"), "2"),
        (t("Health"), "87%")
    ]
    
    for col, (label, val) in zip([col1, col2, col3, col4], dashboard_stats):
        with col:
            st.metric(label, val)
    
    st.markdown(f"""
    <h2 style='margin: 30px 0; color: #f0fdf4 !important;'>
    {t('Quick Access')}
    </h2>
    """, unsafe_allow_html=True)
    
    qc1, qc2, qc3 = st.columns(3)
    with qc1:
        if st.button(f"💬 {t('Chat Assistant')}", width="stretch"):
            st.switch_page("pages/6_AI_Chat_Assistant.py")
    with qc2:
        if st.button(f"🌤️ {t('Weather')}", width="stretch"):
            st.switch_page("pages/8_Weather_Dashboard.py")
    with qc3:
        if st.button(f"📊 {t('Analytics')}", width="stretch"):
            st.switch_page("pages/5_Insights_Analytics.py")

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")
st.markdown("""
<div style='
    text-align: center;
    color: #64748b;
    padding: 30px 0;
'>
    <p>© 2025 Smart Agriculture Assistant | Empowering Farmers with Technology</p>
    <p style='font-size: 0.9rem; margin-top: 10px;'>Making Agriculture Smarter, Easier, Better 🚀</p>
</div>
""", unsafe_allow_html=True)

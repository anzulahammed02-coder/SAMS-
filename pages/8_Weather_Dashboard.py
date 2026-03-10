# pages/8_Weather_Dashboard.py
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import sys
import os

# Fix import path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

# Authentication check
if not st.session_state.get('authenticated', False):
    st.error("❌ Please login first")
    st.switch_page('pages/0_Authentication.py')
    st.stop()

# Check role - FIX: Set default role if missing
user_role = st.session_state.get('user_role', None)

# If no role set, assign 'farmer' as default for logged-in users
if user_role is None and st.session_state.get('authenticated', False):
    st.session_state.user_role = 'farmer'
    user_role = 'farmer'

# Now check if user has required role
if user_role not in ['farmer', 'admin']:
    st.error(f"❌ Access Denied! Required role: farmer or admin. Your role: {user_role}")
    st.stop()

# Initialize i18n
from utils.i18n import get_translator
i18n = get_translator()

def t(key):
    """Translation helper"""
    return i18n.t(key)

# Initialize logger (optional)
try:
    from utils.activity_logger import ActivityLogger
    logger = ActivityLogger()
    user_id = st.session_state.get('user_id')
    if user_id:
        # Safe logging - only log if database supports it
        try:
            logger.log_activity(user_id, 'page_view', 'weather_dashboard')
        except Exception as e:
            print(f"Logging skipped: {e}")
            logger = None
except:
    logger = None

# Initialize i18n
from utils.i18n import get_translator
i18n = get_translator()

def t(key):
    """Translation helper"""
    return i18n.t(key)

# Initialize logger (optional)
from utils.activity_logger import ActivityLogger
try:
    logger = ActivityLogger()
    user_id = st.session_state.get('user_id')
    if user_id:
        logger.log_activity(user_id, 'page_view', 'weather_dashboard')
except:
    logger = None
from utils.weather_api import (
    WeatherService, WeatherAlertSystem, get_weather_icon,
    POPULAR_CITIES, COUNTRY_CODES
)


# ============================================================================
# ENHANCED CSS - FIXED TITLE VISIBILITY & UI IMPROVEMENTS
# ============================================================================

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800;900&family=Playfair+Display:wght@700;800;900&display=swap');
    
    /* Main theme colors */
    :root {
        --primary-gradient-start: #667eea;
        --primary-gradient-end: #764ba2;
        --success-color: #4caf50;
        --warning-color: #ff9800;
        --danger-color: #f44336;
        --text-light: #ffffff;
        --text-dark: #1a1a1a;
    }
    
    /* Page title - FIXED VISIBILITY */
    .weather-main-title {
        font-family: 'Playfair Display', serif;
        font-size: 2.8rem;
        font-weight: 900;
        color: #f0fdf4 !important;
        text-align: center;
        margin: 20px 0;
        text-shadow: 2px 2px 8px rgba(0,0,0,0.5);
        letter-spacing: 1px;
    }
    
    .weather-subtitle {
        font-size: 1.2rem;
        color: #cbd5e1 !important;
        text-align: center;
        margin-bottom: 30px;
        font-weight: 400;
    }
    
    /* Weather cards - ENHANCED */
    .weather-card {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.95) 0%, rgba(118, 75, 162, 0.95) 100%);
        padding: 30px 20px;
        border-radius: 20px;
        color: white !important;
        text-align: center;
        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        transition: all 0.4s ease;
        height: 100%;
        border: 2px solid rgba(255, 255, 255, 0.2);
        backdrop-filter: blur(10px);
    }
    
    .weather-card:hover {
        transform: translateY(-8px) scale(1.02);
        box-shadow: 0 15px 40px rgba(102, 126, 234, 0.5);
        border-color: rgba(255, 255, 255, 0.5);
    }
    
    .weather-card-icon {
        font-size: 4rem;
        margin-bottom: 15px;
        filter: drop-shadow(0 4px 6px rgba(0,0,0,0.3));
    }
    
    .weather-card-temp {
        font-size: 3.5rem;
        font-weight: 900;
        margin: 15px 0;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    
    .weather-card-label {
        font-size: 1.3rem;
        opacity: 0.95;
        margin: 10px 0;
        font-weight: 600;
    }
    
    .weather-card-value {
        font-size: 2.8rem;
        font-weight: 800;
        margin: 15px 0;
    }
    
    .weather-card-sublabel {
        font-size: 1rem;
        opacity: 0.9;
        margin-top: 10px;
    }
    
    /* Forecast card - IMPROVED */
    .forecast-card {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.98) 0%, rgba(248, 250, 252, 0.98) 100%);
        padding: 25px 15px;
        border-radius: 18px;
        box-shadow: 0 6px 20px rgba(0,0,0,0.12);
        text-align: center;
        margin: 5px;
        transition: all 0.3s ease;
        border: 2px solid rgba(102, 126, 234, 0.2);
        min-height: 280px;
    }
    
    .forecast-card:hover {
        transform: translateY(-5px) scale(1.03);
        box-shadow: 0 10px 30px rgba(102, 126, 234, 0.25);
        border-color: rgba(102, 126, 234, 0.5);
    }
    
    .forecast-day {
        font-weight: 700;
        color: #1e293b;
        font-size: 1.2rem;
        margin-bottom: 8px;
    }
    
    .forecast-date {
        color: #64748b;
        margin-bottom: 15px;
        font-size: 0.95rem;
    }
    
    .forecast-icon {
        font-size: 3.5rem;
        margin: 20px 0;
    }
    
    .forecast-temp {
        font-size: 2.3rem;
        font-weight: 800;
        color: #1e293b;
        margin: 15px 0;
    }
    
    .forecast-detail {
        font-size: 1rem;
        color: #475569;
        margin: 10px 0;
        font-weight: 500;
    }
    
    /* Alert cards - ENHANCED */
    .alert-card {
        padding: 25px;
        border-radius: 18px;
        margin: 15px 0;
        border-left: 6px solid;
        animation: slideIn 0.5s ease;
        box-shadow: 0 4px 15px rgba(0,0,0,0.15);
        backdrop-filter: blur(10px);
    }
    
    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateX(-30px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    .alert-high { 
        background: linear-gradient(135deg, rgba(254, 226, 226, 0.95) 0%, rgba(252, 165, 165, 0.95) 100%); 
        border-color: #ef4444;
    }
    
    .alert-medium { 
        background: linear-gradient(135deg, rgba(254, 243, 199, 0.95) 0%, rgba(253, 224, 71, 0.95) 100%); 
        border-color: #f59e0b;
    }
    
    .alert-low { 
        background: linear-gradient(135deg, rgba(220, 252, 231, 0.95) 0%, rgba(134, 239, 172, 0.95) 100%); 
        border-color: #22c55e;
    }
    
    .alert-title {
        font-size: 1.4rem;
        font-weight: 700;
        margin-bottom: 12px;
    }
    
    .alert-message {
        font-size: 1.1rem;
        font-weight: 600;
        margin: 12px 0;
    }
    
    .alert-action {
        font-size: 1rem;
        font-style: italic;
        margin-top: 12px;
        opacity: 0.9;
    }
    
    /* Activity cards - ENHANCED */
    .activity-card {
        padding: 25px 15px;
        border-radius: 18px;
        text-align: center;
        color: white !important;
        font-weight: 700;
        transition: all 0.4s ease;
        cursor: pointer;
        box-shadow: 0 6px 20px rgba(0,0,0,0.25);
        border: 2px solid rgba(255, 255, 255, 0.3);
        min-height: 200px;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    
    .activity-card:hover {
        transform: translateY(-8px) scale(1.05);
        box-shadow: 0 12px 35px rgba(0,0,0,0.35);
        border-color: rgba(255, 255, 255, 0.6);
    }
    
    .activity-icon {
        font-size: 3.5rem;
        margin-bottom: 15px;
        filter: drop-shadow(0 4px 6px rgba(0,0,0,0.3));
    }
    
    .activity-stars {
        font-size: 1.8rem;
        margin: 12px 0;
    }
    
    .activity-name {
        font-size: 1.3rem;
        font-weight: 800;
        margin: 12px 0;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    .activity-rating {
        font-size: 1.1rem;
        margin-top: 12px;
        opacity: 0.95;
        font-weight: 600;
    }
    
    /* Info boxes - ENHANCED */
    .info-box {
        background: linear-gradient(135deg, rgba(241, 245, 249, 0.95) 0%, rgba(226, 232, 240, 0.95) 100%);
        padding: 25px;
        border-radius: 15px;
        border-left: 5px solid;
        margin: 15px 0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }
    
    .info-box-title {
        font-size: 1.5rem;
        font-weight: 700;
        margin: 0 0 10px 0;
    }
    
    .info-box-value {
        font-size: 2rem;
        font-weight: 900;
        margin: 15px 0;
    }
    
    .sunrise-box {
        border-color: #f59e0b;
    }
    
    .sunrise-box .info-box-title {
        color: #ea580c;
    }
    
    .sunrise-box .info-box-value {
        color: #c2410c;
    }
    
    .sunset-box {
        border-color: #8b5cf6;
    }
    
    .sunset-box .info-box-title {
        color: #7c3aed;
    }
    
    .sunset-box .info-box-value {
        color: #6d28d9;
    }
    
    /* Section headers - FIXED VISIBILITY */
    .section-header {
        font-size: 2rem;
        font-weight: 800;
        color: #f0fdf4 !important;
        margin: 40px 0 25px 0;
        text-shadow: 1px 1px 3px rgba(0,0,0,0.3);
        border-bottom: 3px solid rgba(102, 126, 234, 0.5);
        padding-bottom: 15px;
    }
    
    .subsection-header {
        font-size: 1.5rem;
        font-weight: 700;
        color: #e2e8f0 !important;
        margin: 25px 0 15px 0;
    }
    
    /* Divider */
    .weather-divider {
        height: 2px;
        background: linear-gradient(90deg, transparent, rgba(102, 126, 234, 0.5), transparent);
        margin: 30px 0;
    }
    
    /* Update time */
    .update-time {
        text-align: center;
        color: #94a3b8 !important;
        font-size: 0.95rem;
        margin-bottom: 20px;
    }
    
    /* Sidebar styling improvements */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
    }
    
    /* Remove default padding */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
    }
    
    /* Metric styling */
    [data-testid="stMetricValue"] {
        font-size: 1.8rem;
        font-weight: 700;
    }
    
    /* Button improvements */
    .stButton > button {
        border-radius: 12px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0,0,0,0.2);
    }
    </style>
""", unsafe_allow_html=True)

# ============================================================================
# INITIALIZE SESSION STATE
# ============================================================================

if 'weather_service' not in st.session_state:
    st.session_state.weather_service = WeatherService()

if 'alert_system' not in st.session_state:
    st.session_state.alert_system = WeatherAlertSystem(st.session_state.weather_service)

if 'selected_country' not in st.session_state:
    st.session_state.selected_country = 'India'

if 'selected_city' not in st.session_state:
    st.session_state.selected_city = 'Mumbai'

# ============================================================================
# SIDEBAR - LOCATION SELECTION
# ============================================================================

with st.sidebar:
    st.markdown("## 🌍 Location Settings")
    
    # Country selection
    countries = list(POPULAR_CITIES.keys())
    selected_country = st.selectbox(
        "Select Country",
        countries,
        index=countries.index(st.session_state.selected_country),
        key="country_select"
    )
    
    if selected_country != st.session_state.selected_country:
        st.session_state.selected_country = selected_country
        st.session_state.selected_city = POPULAR_CITIES[selected_country][0]
    
    # City selection
    cities = POPULAR_CITIES[selected_country]
    selected_city = st.selectbox(
        "Select City",
        cities,
        index=cities.index(st.session_state.selected_city) if st.session_state.selected_city in cities else 0,
        key="city_select"
    )
    
    st.session_state.selected_city = selected_city
    
    st.markdown("---")
    
    # Custom location
    with st.expander("🔍 Search Custom Location"):
        custom_city = st.text_input("City Name", placeholder="Enter city name...")
        custom_country = st.text_input("Country Code", placeholder="e.g., US, IN, UK", max_chars=2)
        
        if st.button("Search", use_container_width=True):
            if custom_city:
                st.session_state.selected_city = custom_city
                if custom_country:
                    st.session_state.selected_country = custom_country
                st.rerun()
    
    st.markdown("---")
    
    # Forecast settings
    st.markdown("## ⚙️ Forecast Settings")
    forecast_days = st.slider("Forecast Days", 1, 7, 5)
    
    st.markdown("---")
    
    # Quick actions
    st.markdown("## 🔄 Quick Actions")
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.rerun()
    
    if st.button("📊 Export Report", use_container_width=True):
        st.info("Export feature coming soon!")

# ============================================================================
# MAIN CONTENT - HEADER
# ============================================================================

st.markdown('<div class="weather-main-title">🌤️ Agricultural Weather Dashboard</div>', unsafe_allow_html=True)
st.markdown(f'<div class="weather-subtitle">Real-time data for {selected_city}, {selected_country}</div>', unsafe_allow_html=True)

# Get weather data
country_code = COUNTRY_CODES.get(selected_country, selected_country[:2].upper())
current_weather = st.session_state.weather_service.get_current_weather(selected_city, country_code)
forecast_data = st.session_state.weather_service.get_forecast(selected_city, country_code, days=forecast_days)

# Last update time
st.markdown(f"<div class='update-time'>🕐 Last updated: {current_weather['timestamp'].strftime('%B %d, %Y at %I:%M %p')}</div>", unsafe_allow_html=True)

st.markdown('<div class="weather-divider"></div>', unsafe_allow_html=True)

# ============================================================================
# CURRENT WEATHER - HERO SECTION
# ============================================================================

col1, col2, col3, col4 = st.columns(4)

with col1:
    weather_icon = get_weather_icon(current_weather['weather'])
    st.markdown(f"""
        <div class="weather-card">
            <div class="weather-card-icon">{weather_icon}</div>
            <div class="weather-card-temp">{current_weather['temperature']:.1f}°C</div>
            <div class="weather-card-label">Feels like {current_weather['feels_like']:.1f}°C</div>
            <div class="weather-card-sublabel" style="font-size: 1.2rem; margin-top: 15px; text-transform: capitalize;">
                {current_weather['description']}
            </div>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
        <div class="weather-card" style="background: linear-gradient(135deg, rgba(17, 153, 142, 0.95) 0%, rgba(56, 239, 125, 0.95) 100%);">
            <div class="weather-card-icon">💧</div>
            <div class="weather-card-value">{current_weather['humidity']:.0f}%</div>
            <div class="weather-card-label">Humidity</div>
            <div class="weather-card-sublabel">💨 Pressure: {current_weather['pressure']} hPa</div>
        </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
        <div class="weather-card" style="background: linear-gradient(135deg, rgba(250, 112, 154, 0.95) 0%, rgba(254, 225, 64, 0.95) 100%);">
            <div class="weather-card-icon">💨</div>
            <div class="weather-card-value">{current_weather['wind_speed']:.1f} m/s</div>
            <div class="weather-card-label">Wind Speed</div>
            <div class="weather-card-sublabel">🧭 Direction: {current_weather['wind_direction']}°</div>
        </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
        <div class="weather-card" style="background: linear-gradient(135deg, rgba(79, 172, 254, 0.95) 0%, rgba(0, 242, 254, 0.95) 100%);">
            <div class="weather-card-icon">☁️</div>
            <div class="weather-card-value">{current_weather['clouds']}%</div>
            <div class="weather-card-label">Cloud Cover</div>
            <div class="weather-card-sublabel">👁️ Visibility: {current_weather.get('visibility', 10000)/1000:.1f} km</div>
        </div>
    """, unsafe_allow_html=True)

# ============================================================================
# SUN TIMES
# ============================================================================

st.markdown("<br>", unsafe_allow_html=True)
col1, col2 = st.columns(2)

with col1:
    sunrise_time = current_weather['sunrise'].strftime('%I:%M %p')
    st.markdown(f"""
        <div class="info-box sunrise-box">
            <h3 class="info-box-title">🌅 Sunrise</h3>
            <p class="info-box-value">{sunrise_time}</p>
        </div>
    """, unsafe_allow_html=True)

with col2:
    sunset_time = current_weather['sunset'].strftime('%I:%M %p')
    st.markdown(f"""
        <div class="info-box sunset-box">
            <h3 class="info-box-title">🌇 Sunset</h3>
            <p class="info-box-value">{sunset_time}</p>
        </div>
    """, unsafe_allow_html=True)

st.markdown('<div class="weather-divider"></div>', unsafe_allow_html=True)

# ============================================================================
# WEATHER ALERTS SECTION
# ============================================================================

st.markdown('<div class="section-header">🚨 Weather Alerts & Warnings</div>', unsafe_allow_html=True)

alerts = st.session_state.alert_system.check_alerts(current_weather)

if alerts:
    for alert in alerts:
        severity_class = f"alert-{alert['severity'].lower()}"
        severity_icon = "🔴" if alert['severity'] == 'HIGH' else "🟡" if alert['severity'] == 'MEDIUM' else "🟢"
        
        st.markdown(f"""
            <div class="alert-card {severity_class}">
                <div class="alert-title">{severity_icon} {alert['type'].replace('_', ' ').title()}</div>
                <div class="alert-message">{alert['message']}</div>
                <div class="alert-action">📋 Action: {alert['action']}</div>
            </div>
        """, unsafe_allow_html=True)
else:
    st.success("✅ No active weather alerts. Conditions are favorable for agricultural activities!")

st.markdown('<div class="weather-divider"></div>', unsafe_allow_html=True)

# ============================================================================
# FARMING ACTIVITY SUITABILITY
# ============================================================================

st.markdown('<div class="section-header">✅ Farming Activity Suitability Index</div>', unsafe_allow_html=True)

suitability = st.session_state.alert_system.get_farming_suitability(current_weather)

cols = st.columns(len(suitability))

color_map = {
    'Excellent': 'linear-gradient(135deg, rgba(16, 185, 129, 0.95), rgba(5, 150, 105, 0.95))',
    'Ideal': 'linear-gradient(135deg, rgba(16, 185, 129, 0.95), rgba(5, 150, 105, 0.95))',
    'Essential': 'linear-gradient(135deg, rgba(59, 130, 246, 0.95), rgba(37, 99, 235, 0.95))',
    'Good': 'linear-gradient(135deg, rgba(139, 195, 74, 0.95), rgba(104, 159, 56, 0.95))',
    'Fair': 'linear-gradient(135deg, rgba(251, 146, 60, 0.95), rgba(249, 115, 22, 0.95))',
    'Optional': 'linear-gradient(135deg, rgba(251, 191, 36, 0.95), rgba(245, 158, 11, 0.95))',
    'Poor': 'linear-gradient(135deg, rgba(239, 68, 68, 0.95), rgba(220, 38, 38, 0.95))',
    'Not Recommended': 'linear-gradient(135deg, rgba(239, 68, 68, 0.95), rgba(220, 38, 38, 0.95))'
}

icons_map = {
    'field_work': '🚜',
    'irrigation': '💧',
    'spraying': '🌿',
    'harvesting': '🌾'
}

for i, (activity, rating) in enumerate(suitability.items()):
    with cols[i]:
        color = color_map.get(rating['rating'], 'linear-gradient(135deg, rgba(158, 158, 158, 0.95), rgba(117, 117, 117, 0.95))')
        stars = '⭐' * rating['score']
        activity_icon = icons_map.get(activity, '🌱')
        
        st.markdown(f"""
            <div class="activity-card" style="background: {color};">
                <div class="activity-icon">{activity_icon}</div>
                <div class="activity-stars">{stars}</div>
                <div class="activity-name">{activity.replace('_', ' ')}</div>
                <div class="activity-rating">{rating['rating']}</div>
            </div>
        """, unsafe_allow_html=True)

st.markdown('<div class="weather-divider"></div>', unsafe_allow_html=True)

# ============================================================================
# AGRICULTURAL ADVISORY
# ============================================================================

st.markdown('<div class="section-header">🌾 Agricultural Advisory</div>', unsafe_allow_html=True)

advisory = st.session_state.weather_service.get_agricultural_advisory(current_weather)

col1, col2 = st.columns(2)

with col1:
    if advisory['irrigation']:
        st.markdown('<div class="subsection-header">💧 Irrigation Recommendations</div>', unsafe_allow_html=True)
        for advice in advisory['irrigation']:
            st.info(advice)
    
    if advisory['crop_care']:
        st.markdown('<div class="subsection-header">🌱 Crop Care Guidelines</div>', unsafe_allow_html=True)
        for advice in advisory['crop_care']:
            st.success(advice)

with col2:
    if advisory['warnings']:
        st.markdown('<div class="subsection-header">⚠️ Important Warnings</div>', unsafe_allow_html=True)
        for warning in advisory['warnings']:
            st.warning(warning)
    
    if advisory['best_activities']:
        st.markdown('<div class="subsection-header">✅ Recommended Activities</div>', unsafe_allow_html=True)
        for activity in advisory['best_activities']:
            st.success(activity)

if not any([advisory['irrigation'], advisory['crop_care'], advisory['warnings'], advisory['best_activities']]):
    st.info("📝 No specific advisories at this time. Monitor conditions regularly.")

st.markdown('<div class="weather-divider"></div>', unsafe_allow_html=True)

# ============================================================================
# FORECAST SECTION
# ============================================================================

st.markdown(f'<div class="section-header">📅 {forecast_days}-Day Weather Forecast</div>', unsafe_allow_html=True)

if forecast_data:
    # Group by day
    daily_forecasts = {}
    for forecast in forecast_data:
        date_key = forecast['datetime'].date()
        if date_key not in daily_forecasts:
            daily_forecasts[date_key] = []
        daily_forecasts[date_key].append(forecast)
    
    # Display forecast cards
    forecast_cols = st.columns(min(forecast_days, len(daily_forecasts)))
    
    for i, (date, forecasts) in enumerate(list(daily_forecasts.items())[:forecast_days]):
        with forecast_cols[i]:
            avg_temp = sum(f['temperature'] for f in forecasts) / len(forecasts)
            avg_humidity = sum(f['humidity'] for f in forecasts) / len(forecasts)
            main_weather = forecasts[len(forecasts)//2]['weather']
            rain_prob = max(f['rain_probability'] for f in forecasts)
            
            icon = get_weather_icon(main_weather)
            day_name = date.strftime('%A')
            date_str = date.strftime('%b %d')
            
            # Color based on rain probability
            if rain_prob < 30:
                card_style = 'background: linear-gradient(135deg, rgba(224, 242, 254, 0.98) 0%, rgba(186, 230, 253, 0.98) 100%);'
            elif rain_prob < 60:
                card_style = 'background: linear-gradient(135deg, rgba(254, 249, 195, 0.98) 0%, rgba(254, 240, 138, 0.98) 100%);'
            else:
                card_style = 'background: linear-gradient(135deg, rgba(254, 226, 226, 0.98) 0%, rgba(252, 165, 165, 0.98) 100%);'
            
            st.markdown(f"""
                <div class="forecast-card" style="{card_style}">
                    <div class="forecast-day">{day_name}</div>
                    <div class="forecast-date">{date_str}</div>
                    <div class="forecast-icon">{icon}</div>
                    <div class="forecast-temp">{avg_temp:.0f}°C</div>
                    <div class="forecast-detail">💧 Humidity: {avg_humidity:.0f}%</div>
                    <div class="forecast-detail" style="color: #2563eb; font-weight: 700;">
                        🌧️ Rain: {rain_prob:.0f}%
                    </div>
                </div>
            """, unsafe_allow_html=True)
    
    st.markdown('<div class="weather-divider"></div>', unsafe_allow_html=True)
    
   # ========================================================================
    # TEMPERATURE & HUMIDITY TREND CHART (Continuation)
    # ========================================================================
    
    st.markdown('<div class="subsection-header">📈 Temperature & Humidity Trends</div>', unsafe_allow_html=True)
    
    forecast_df = pd.DataFrame([{
        'datetime': f['datetime'],
        'temperature': f['temperature'],
        'humidity': f['humidity'],
        'rain_prob': f['rain_probability']
    } for f in forecast_data])
    
    fig = go.Figure()
    
    # Temperature line
    fig.add_trace(go.Scatter(
        x=forecast_df['datetime'],
        y=forecast_df['temperature'],
        name='Temperature (°C)',
        line=dict(color='#ef4444', width=3),
        mode='lines+markers',
        marker=dict(size=8, symbol='circle'),
        fill='tozeroy',
        fillcolor='rgba(239, 68, 68, 0.1)',
        hovertemplate='<b>Temperature</b><br>%{y:.1f}°C<br>%{x}<extra></extra>'
    ))
    
    # Humidity line
    fig.add_trace(go.Scatter(
        x=forecast_df['datetime'],
        y=forecast_df['humidity'],
        name='Humidity (%)',
        line=dict(color='#06b6d4', width=3),
        mode='lines+markers',
        marker=dict(size=8, symbol='diamond'),
        yaxis='y2',
        hovertemplate='<b>Humidity</b><br>%{y:.0f}%<br>%{x}<extra></extra>'
    ))
    
    fig.update_layout(
        title=dict(
            text=f'<b>{forecast_days}-Day Weather Forecast Trends</b>',
            font=dict(size=22, color='#1e293b')
        ),
        xaxis=dict(
            title='<b>Date & Time</b>',
            gridcolor='#e2e8f0',
            showgrid=True,
            zeroline=False
        ),
        yaxis=dict(
            title='<b>Temperature (°C)</b>',
            side='left',
            gridcolor='#e2e8f0',
            showgrid=True,
            zeroline=False
        ),
        yaxis2=dict(
            title='<b>Humidity (%)</b>',
            overlaying='y',
            side='right',
            gridcolor='#f1f5f9',
            showgrid=False,
            zeroline=False
        ),
        height=500,
        hovermode='x unified',
        plot_bgcolor='#ffffff',
        paper_bgcolor='#f8fafc',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            bgcolor='rgba(255,255,255,0.9)',
            bordercolor='#cbd5e1',
            borderwidth=1,
            font=dict(size=12)
        ),
        margin=dict(l=60, r=60, t=80, b=60)
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # ========================================================================
    # RAIN PROBABILITY CHART
    # ========================================================================
    
    st.markdown('<div class="subsection-header">🌧️ Rainfall Probability Forecast</div>', unsafe_allow_html=True)
    
    fig2 = go.Figure()
    
    # Color scale for rain probability
    colors = []
    for prob in forecast_df['rain_prob']:
        if prob < 30:
            colors.append('#3b82f6')  # Blue - Low
        elif prob < 60:
            colors.append('#f59e0b')  # Orange - Medium
        else:
            colors.append('#ef4444')  # Red - High
    
    fig2.add_trace(go.Bar(
        x=forecast_df['datetime'],
        y=forecast_df['rain_prob'],
        marker=dict(
            color=colors,
            line=dict(color='#1e293b', width=1)
        ),
        text=forecast_df['rain_prob'].round(0).astype(int),
        texttemplate='%{text}%',
        textposition='outside',
        textfont=dict(size=12, color='#1e293b', weight='bold'),
        hovertemplate='<b>Rain Probability</b><br>%{y:.0f}%<br>%{x}<extra></extra>'
    ))
    
    fig2.update_layout(
        title=dict(
            text='<b>Rainfall Probability Forecast</b>',
            font=dict(size=22, color='#1e293b')
        ),
        xaxis=dict(
            title='<b>Date & Time</b>',
            gridcolor='#e2e8f0'
        ),
        yaxis=dict(
            title='<b>Probability (%)</b>',
            range=[0, 110],
            gridcolor='#e2e8f0',
            zeroline=False
        ),
        height=450,
        plot_bgcolor='#ffffff',
        paper_bgcolor='#f8fafc',
        showlegend=False,
        margin=dict(l=60, r=60, t=80, b=60)
    )
    
    st.plotly_chart(fig2, use_container_width=True)
    
    # ========================================================================
    # WEEKLY SUMMARY
    # ========================================================================
    
    st.markdown('<div class="weather-divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-header">📊 Forecast Summary</div>', unsafe_allow_html=True)
    
    summary = st.session_state.weather_service.get_weekly_summary(forecast_data)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="🌡️ Average Temperature",
            value=f"{summary['avg_temp']:.1f}°C",
            delta=None,
            help="Average temperature across forecast period"
        )
    
    with col2:
        st.metric(
            label="📏 Temperature Range",
            value=f"{summary['min_temp']:.1f}°C",
            delta=f"to {summary['max_temp']:.1f}°C",
            help="Minimum and maximum temperatures"
        )
    
    with col3:
        st.metric(
            label="💧 Average Humidity",
            value=f"{summary['avg_humidity']:.1f}%",
            delta=None,
            help="Average humidity across forecast period"
        )
    
    with col4:
        st.metric(
            label="🌧️ Rainy Periods",
            value=str(summary['rainy_days']),
            delta=None,
            help="Number of periods with rain expected"
        )
else:
    st.warning("⚠️ Unable to load forecast data. Please try again later or check your internet connection.")

st.markdown('<div class="weather-divider"></div>', unsafe_allow_html=True)

# ============================================================================
# FOOTER INFORMATION
# ============================================================================

st.markdown('<div class="section-header">ℹ️ Data Information</div>', unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)

with col1:
    st.info(f"📍 **Location**\n\n{current_weather['location']}")

with col2:
    st.info("🌐 **Data Source**\n\nOpenWeatherMap API")

with col3:
    st.info("🔄 **Update Frequency**\n\nReal-time (Every refresh)")

# ============================================================================
# LOG ACTIVITY
# ============================================================================

if logger:
    try:
        user_id = st.session_state.get('user_id')
        if user_id:
            logger.log_activity(
                user_id,  # ✅ FIXED
                'view_weather_dashboard',
                'weather_dashboard',
                details={
                    'location': f"{selected_city}, {selected_country}",
                    'forecast_days': forecast_days
                }
            )
    except Exception as e:
        # Silently fail if logging doesn't work
        pass

# ============================================================================
# FOOTER
# ============================================================================

st.markdown('<div class="weather-divider"></div>', unsafe_allow_html=True)

st.markdown("""
    <div style="text-align: center; padding: 30px 0; color: #64748b;">
        <p style="font-size: 1.1rem; margin-bottom: 10px;">
            🌤️ <strong>Smart Agriculture Weather Dashboard</strong>
        </p>
        <p style="font-size: 0.95rem;">
            Powered by Advanced Weather Forecasting | Designed for Agricultural Excellence
        </p>
        <p style="font-size: 0.85rem; margin-top: 15px;">
            © 2025 Smart Agriculture Assistant | Real-time Weather Intelligence
        </p>
    </div>
""", unsafe_allow_html=True)

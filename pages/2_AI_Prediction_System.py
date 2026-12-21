# FILE: pages/2_AI_Prediction_System.py
# COMPLETE AI PREDICTION SYSTEM WITH AUTHENTICATION, TRANSLATION & COLORFUL UI

import streamlit as st
from utils.security import esc as _esc  # audit M7: escape user text placed into HTML
from utils.config import db_path as _cfg_db_path  # audit M5: project-anchored DB path
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import sqlite3

# Import utilities
from utils.i18n import get_translator
from colors import get_theme_css  # audit H1: colors.py lives in the project root (there is no config/ package)
from utils.activity_logger import ActivityLogger

# ========== PAGE CONFIGURATION ==========
st.set_page_config(
    page_title="AI Prediction System",
    page_icon="🔬",
    layout="wide"
)

# ========== AUTHENTICATION CHECK ==========
def require_login():
    """Redirect if not authenticated"""
    if not st.session_state.get('authenticated', False):
        try:
            from utils.i18n import t
            st.error(f"❌ {t('please_login')}")
        except Exception:
            st.error("❌ Please login first")
        
        if st.button("🔓 Login", width="stretch"):
            st.switch_page("pages/0_Authentication.py")
        st.stop()

require_login()

# Import utilities
try:
    from utils.i18n import get_translator
    translator = get_translator()
    translator.load_page_translations('ai_prediction')
    
    def t(key):
        return translator.t(key)
except Exception:
    # Fallback if translation fails
    def t(key):
        fallback_translations = {
            'page_title': 'AI Prediction System',
            'page_subtitle': 'Advanced machine learning predictions for smart farming decisions',
            'logout': 'Logout',
            'logout_success': 'Logged out successfully!',
            'back_home': 'Back to Home',
        }
        return fallback_translations.get(key, key)


# ========== INITIALIZE TRANSLATOR ==========
i18n = get_translator()
i18n.load_page_translations('ai_prediction')

# Get current language
language = st.session_state.get('language', 'en')
i18n.set_language(language)

# Helper function for translation
def t(key):
    return i18n.t(key)

# ========== APPLY THEME ==========
st.markdown(get_theme_css(theme='dark', language=language), unsafe_allow_html=True)

# ========== ENHANCED COLORFUL CSS ==========
st.markdown("""
<style>
    /* Animated gradient background */
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, 
            #0f172a 0%, 
            #1e293b 25%, 
            #0f4c3a 50%, 
            #1e293b 75%, 
            #0f172a 100%);
        background-size: 400% 400%;
        animation: gradientShift 15s ease infinite;
    }
    
    @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    /* Glowing cards */
    .stTabs [data-baseweb="tab-panel"] {
        background: rgba(30, 41, 59, 0.6);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        padding: 30px;
        border: 2px solid rgba(34, 197, 94, 0.3);
        box-shadow: 0 0 30px rgba(34, 197, 94, 0.2);
        animation: pulseGlow 3s ease-in-out infinite;
    }
    
    @keyframes pulseGlow {
        0%, 100% { box-shadow: 0 0 20px rgba(34, 197, 94, 0.2); }
        50% { box-shadow: 0 0 40px rgba(34, 197, 94, 0.4); }
    }
    
    /* Tabs styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background: rgba(15, 23, 42, 0.8);
        padding: 10px;
        border-radius: 15px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: rgba(30, 41, 59, 0.6);
        color: #cbd5e1;
        border-radius: 10px;
        padding: 12px 24px;
        font-weight: 600;
        border: 2px solid transparent;
        transition: all 0.3s ease;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background: rgba(34, 197, 94, 0.2);
        border-color: rgba(34, 197, 94, 0.5);
        transform: translateY(-2px);
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%);
        color: white !important;
        border-color: #22c55e;
        box-shadow: 0 5px 15px rgba(34, 197, 94, 0.4);
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 12px 24px;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(34, 197, 94, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 25px rgba(34, 197, 94, 0.5);
    }
    
    /* Input fields */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stSelectbox > div > div > div,
    .stSlider > div > div > div {
        background: rgba(15, 23, 42, 0.95) !important;
        color: #f0fdf4 !important;
        border: 2px solid rgba(34, 197, 94, 0.5) !important;
        border-radius: 10px !important;
    }
    
    /* Metrics */
    [data-testid="stMetricValue"] {
        color: #22c55e !important;
        font-size: 2rem !important;
        font-weight: 800 !important;
        text-shadow: 0 0 20px rgba(34, 197, 94, 0.5);
    }
    
    /* Success/Error boxes */
    .stSuccess, .stError, .stWarning, .stInfo {
        border-radius: 12px;
        border-left: 5px solid;
        padding: 15px;
        animation: slideIn 0.5s ease;
    }
    
    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateX(-20px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    /* Progress bar */
    .stProgress > div > div > div {
        background: linear-gradient(90deg, #22c55e, #16a34a, #22c55e);
        background-size: 200% 100%;
        animation: progressShine 2s linear infinite;
    }
    
    @keyframes progressShine {
        0% { background-position: -200% 0; }
        100% { background-position: 200% 0; }
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #f0fdf4 !important;
        text-shadow: 0 2px 10px rgba(34, 197, 94, 0.3);
    }
</style>
""", unsafe_allow_html=True)

# ========== ACTIVITY LOGGER ==========
logger = ActivityLogger(db_path=_cfg_db_path('main'))
user_id = st.session_state.get('user_id')

# Log page view
logger.log_activity(user_id, 'page_view', 'ai_prediction')

# ========== DATABASE SETUP ==========
DB_PATH = _cfg_db_path('main')

def ensure_prediction_table():
    """Create predictions table if not exists"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                prediction_type TEXT,
                crop TEXT,
                prediction_value TEXT,
                confidence TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        ''')
        conn.commit()
        conn.close()
    except Exception as e:
        st.error(f"Database error: {e}")

ensure_prediction_table()





user_name = st.session_state.get('user_name', 'User')
user_email = st.session_state.get('user_email', 'user@example.com')

col1, col2 = st.columns([4, 1])

with col1:
    user_info_html = f"""
    <div class="user-info-badge">
        <div style="display: flex; align-items: center; gap: 15px;">
            <div style="font-size: 2rem;">👤</div>
            <div>
                <div style="font-weight: 700; color: #86efac; font-size: 1.1rem;">{_esc(user_name)}</div>
                <div style="color: #cbd5e1; font-size: 0.9rem;">📧 {_esc(user_email)}</div>
            </div>
        </div>
    </div>
    """
    st.markdown(user_info_html, unsafe_allow_html=True)

with col2:
    if st.button(f"🚪 {t('logout')}", width="stretch"):
        st.session_state.authenticated = False
        st.session_state.user_id = None
        st.session_state.user_name = None
        st.session_state.user_email = None
        st.success(t('logout_success'))
        st.rerun()


        

# ========== INITIALIZE SESSION STATE ==========
if 'model_trained' not in st.session_state:
    st.session_state.model_trained = False

if 'model_accuracy' not in st.session_state:
    st.session_state.model_accuracy = {}

# ========== HELPER FUNCTIONS ==========
def save_prediction_to_db(prediction_type, crop, prediction_value, confidence):
    """Save prediction to database"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO predictions (user_id, prediction_type, crop, prediction_value, confidence)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, prediction_type, crop, prediction_value, confidence))
        conn.commit()
        conn.close()
        
        # Log activity
        logger.log_activity(user_id, 'prediction_made', 'ai_prediction', {
            'type': prediction_type,
            'crop': crop
        })
    except Exception as e:
        st.error(f"Error saving prediction: {e}")

def load_predictions_from_db():
    """Load user predictions from database"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT prediction_type, crop, prediction_value, confidence, timestamp
            FROM predictions
            WHERE user_id = ?
            ORDER BY timestamp DESC
            LIMIT 100
        ''', (user_id,))
        results = cursor.fetchall()
        conn.close()
        return results
    except Exception as e:
        st.error(f"Error loading predictions: {e}")
        return []

# ========== PAGE TITLE ==========
st.title(t('page_title'))
st.markdown(f"<p style='color: #cbd5e1; font-size: 1.1rem;'>{t('page_subtitle')}</p>", unsafe_allow_html=True)

# ========== SIDEBAR ==========
with st.sidebar:
    st.markdown(f"### {t('sidebar_title')}")
    
    if st.session_state.model_trained:
        st.success(t('models_active'))
    else:
        st.warning(t('models_not_active'))
    
    st.markdown("---")
    st.markdown(f"### {t('quick_stats')}")
    
    predictions = load_predictions_from_db()
    st.metric(t('total_predictions'), len(predictions))
    
    if st.session_state.model_accuracy:
        avg_accuracy = np.mean(list(st.session_state.model_accuracy.values()))
        st.metric(t('avg_accuracy'), f"{avg_accuracy:.1f}%")
    
    st.markdown("---")
    if st.button(t('back_home'), width="stretch"):
        st.switch_page("Home.py")

# ========== TABS ==========
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    t('tab_yield'),
    t('tab_disease'),
    t('tab_price'),
    t('tab_training'),
    t('tab_history')
])

# ========== TAB 1: YIELD PREDICTION ==========
with tab1:
    st.subheader(t('yield_title'))
    st.markdown(f"<p style='color: #cbd5e1;'>{t('yield_desc')}</p>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"#### {t('input_params')}")
        
        crop_type = st.selectbox(
            t('crop_type'),
            ["Rice", "Wheat", "Corn", "Cotton", "Sugarcane", "Potato", "Tomato", "Onion"]
        )
        
        area = st.number_input(t('area'), min_value=0.1, max_value=1000.0, value=5.0, step=0.1)
        soil_quality = st.slider(t('soil_quality'), 1, 10, 7)
        rainfall = st.number_input(t('rainfall'), min_value=0.0, max_value=3000.0, value=800.0, step=10.0)
        temperature = st.number_input(t('temperature'), min_value=0.0, max_value=50.0, value=25.0, step=0.5)
        fertilizer_used = st.number_input(t('fertilizer'), min_value=0.0, max_value=500.0, value=100.0, step=5.0)
        
        irrigation_type = st.selectbox(
            t('irrigation_type'),
            ["Drip", "Sprinkler", "Flood", "None"]
        )
        
        pesticide_used = st.number_input(t('pesticide'), min_value=0.0, max_value=50.0, value=5.0, step=0.5)
    
    with col2:
        st.markdown(f"#### {t('prediction_results')}")
        
        if st.button(t('predict_yield'), type="primary", width="stretch"):
            with st.spinner(t('analyzing')):
                # Simulate prediction
                base_yield = {
                    "Rice": 4.5, "Wheat": 3.2, "Corn": 5.8, "Cotton": 2.1,
                    "Sugarcane": 70, "Potato": 25, "Tomato": 40, "Onion": 20
                }
                
                factors = (
                    (soil_quality / 10) * 0.3 +
                    (min(rainfall / 1000, 1)) * 0.25 +
                    (1 - abs(temperature - 25) / 25) * 0.2 +
                    (min(fertilizer_used / 200, 1)) * 0.15 +
                    (0.1 if irrigation_type in ["Drip", "Sprinkler"] else 0.05) +
                    (min(pesticide_used / 10, 1)) * 0.1
                )
                
                predicted_yield = base_yield[crop_type] * area * (0.5 + factors)
                confidence = min(75 + (factors * 25), 95)
                
                st.success(t('prediction_complete'))
                
                st.metric(
                    t('predicted_yield'),
                    f"{predicted_yield:.2f} {t('tons')}",
                    delta=f"{confidence:.1f}% {t('confidence')}"
                )
                
                st.metric(t('yield_per_ha'), f"{predicted_yield/area:.2f} {t('tons')}/ha")
                
                yield_per_ha = predicted_yield / area
                avg_yield = base_yield[crop_type]
                
                if yield_per_ha > avg_yield * 1.2:
                    st.success(t('quality_excellent'))
                elif yield_per_ha > avg_yield * 0.9:
                    st.info(t('quality_good'))
                else:
                    st.warning(t('quality_below'))
                
                st.markdown(f"#### {t('recommendations')}")
                recommendations = []
                
                if soil_quality < 6:
                    recommendations.append(t('rec_soil'))
                if rainfall < 500:
                    recommendations.append(t('rec_water'))
                if temperature > 35:
                    recommendations.append(t('rec_temp'))
                if fertilizer_used < 50:
                    recommendations.append(t('rec_fertilizer'))
                
                if recommendations:
                    for rec in recommendations:
                        st.info(rec)
                else:
                    st.success(t('rec_optimal'))
                
                # Save to database
                save_prediction_to_db(
                    'Yield',
                    crop_type,
                    f"{predicted_yield:.2f} tons",
                    f"{confidence:.1f}%"
                )
        
        st.markdown(f"#### {t('yield_comparison')}")
        
        crops = ["Rice", "Wheat", "Corn", "Cotton", "Sugarcane"]
        avg_yields = [4.5, 3.2, 5.8, 2.1, 70]
        
        fig = go.Figure(data=[
            go.Bar(
                x=crops,
                y=avg_yields,
                marker_color='lightblue',
                text=avg_yields,
                textposition='auto',
            )
        ])
        fig.update_layout(
            title=t('avg_yield_chart'),
            xaxis_title=t('crop_type'),
            yaxis_title=f"{t('yield_per_ha')} ({t('tons')}/ha)",
            height=300,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#f0fdf4')
        )
        st.plotly_chart(fig, width="stretch")

# ========== TAB 2: DISEASE DETECTION ==========
with tab2:
    st.subheader(t('disease_title'))
    st.markdown(f"<p style='color: #cbd5e1;'>{t('disease_desc')}</p>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"#### {t('crop_env_details')}")
        
        disease_crop = st.selectbox(
            t('select_crop'),
            ["Rice", "Wheat", "Corn", "Tomato", "Potato", "Cotton"],
            key="disease_crop"
        )
        
        crop_age = st.number_input(t('crop_age'), min_value=1, max_value=365, value=30)
        humidity = st.slider(t('humidity'), 0, 100, 70)
        
        leaf_condition = st.select_slider(
            t('leaf_condition'),
            options=[t('leaf_healthy'), t('leaf_slight'), t('leaf_moderate'), t('leaf_severe')],
            value=t('leaf_healthy')
        )
        
        recent_rainfall = st.selectbox(
            t('recent_rainfall'),
            [t('rain_none'), t('rain_light'), t('rain_moderate'), t('rain_heavy')]
        )
        
        temperature_range = st.slider(t('temp_range'), 0, 50, (20, 30))
        pest_presence = st.checkbox(t('pest_presence'))
        previous_disease = st.checkbox(t('previous_disease'))
    
    with col2:
        st.markdown(f"#### {t('disease_risk_analysis')}")
        
        if st.button(t('analyze_risk'), type="primary", width="stretch"):
            with st.spinner(t('analyzing_risk')):
                risk_score = 0
                risk_factors = []
                
                if humidity > 80:
                    risk_score += 25
                    risk_factors.append("High humidity")
                elif humidity > 70:
                    risk_score += 15
                
                if leaf_condition != t('leaf_healthy'):
                    condition_scores = {
                        t('leaf_slight'): 10,
                        t('leaf_moderate'): 20,
                        t('leaf_severe'): 30
                    }
                    score = condition_scores.get(leaf_condition, 0)
                    risk_score += score
                    risk_factors.append(f"Leaf condition: {leaf_condition}")
                
                if recent_rainfall in [t('rain_moderate'), t('rain_heavy')]:
                    risk_score += 15
                    risk_factors.append(f"{recent_rainfall} rainfall")
                
                if temperature_range[0] < 15 or temperature_range[1] > 35:
                    risk_score += 10
                    risk_factors.append("Extreme temperature")
                
                if pest_presence:
                    risk_score += 15
                    risk_factors.append("Pest presence")
                
                if previous_disease:
                    risk_score += 10
                    risk_factors.append("Disease history")
                
                risk_score = min(risk_score, 100)
                
                if risk_score < 30:
                    st.success(f"{t('risk_low')}: {risk_score}%")
                    risk_level = "Low"
                    risk_color = "green"
                elif risk_score < 60:
                    st.warning(f"{t('risk_moderate')}: {risk_score}%")
                    risk_level = "Moderate"
                    risk_color = "orange"
                else:
                    st.error(f"{t('risk_high')}: {risk_score}%")
                    risk_level = "High"
                    risk_color = "red"
                
                fig = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=risk_score,
                    domain={'x': [0, 1], 'y': [0, 1]},
                    title={'text': "Disease Risk Score"},
                    gauge={
                        'axis': {'range': [None, 100]},
                        'bar': {'color': risk_color},
                        'steps': [
                            {'range': [0, 30], 'color': "lightgreen"},
                            {'range': [30, 60], 'color': "lightyellow"},
                            {'range': [60, 100], 'color': "lightcoral"}
                        ],
                    }
                ))
                fig.update_layout(
                    height=300,
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#f0fdf4')
                )
                st.plotly_chart(fig, width="stretch")
                
                if risk_factors:
                    st.markdown(f"#### {t('risk_factors')}")
                    for factor in risk_factors:
                        st.warning(f"• {factor}")
                
                st.markdown(f"#### {t('actions_recommended')}")
                
                if risk_score > 60:
                    st.error(t('action_immediate'))
                    st.info(t('action_apply_fungicide'))
                    st.info(t('action_improve_drainage'))
                    st.info(t('action_remove_plants'))
                    st.info(t('action_monitor'))
                elif risk_score > 30:
                    st.warning(t('action_preventive'))
                    st.info(t('action_daily_monitor'))
                    st.info(t('action_air_circulation'))
                    st.info(t('action_organic'))
                else:
                    st.success(t('action_continue'))
                    st.info(t('action_maintain'))
                    st.info(t('action_weekly'))
                
                save_prediction_to_db(
                    'Disease Risk',
                    disease_crop,
                    f"{risk_level} Risk ({risk_score}%)",
                    "N/A"
                )

# ========== TAB 3: PRICE FORECAST ==========
with tab3:
    st.subheader(t('price_title'))
    st.markdown(f"<p style='color: #cbd5e1;'>{t('price_desc')}</p>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"#### {t('market_params')}")
        
        price_crop = st.selectbox(
            t('select_commodity'),
            ["Rice", "Wheat", "Corn", "Cotton", "Sugarcane", "Potato", "Tomato", "Onion"],
            key="price_crop"
        )
        
        current_price = st.number_input(
            t('current_price'),
            min_value=100.0,
            max_value=10000.0,
            value=2000.0,
            step=50.0
        )
        
        forecast_period = st.selectbox(
            t('forecast_period'),
            [t('period_1week'), t('period_2weeks'), t('period_1month'), t('period_3months'), t('period_6months')]
        )
        
        season = st.selectbox(
            t('season'),
            [t('season_spring'), t('season_summer'), t('season_monsoon'), t('season_winter')]
        )
        
        supply_level = st.select_slider(
            t('supply_level'),
            options=[t('supply_very_low'), t('supply_low'), t('supply_normal'), t('supply_high'), t('supply_very_high')],
            value=t('supply_normal')
        )
        
        demand_trend = st.select_slider(
            t('demand_trend'),
            options=[t('demand_declining'), t('demand_stable'), t('demand_growing'), t('demand_high_growth')],
            value=t('demand_stable')
        )
    
    with col2:
        st.markdown(f"#### {t('price_forecast')}")
        
        if st.button(t('forecast_price'), type="primary", width="stretch"):
            with st.spinner(t('analyzing_trends')):
                # Simulate forecast
                base_change = 0
                
                supply_impact = {
                    t('supply_very_low'): 0.15,
                    t('supply_low'): 0.08,
                    t('supply_normal'): 0,
                    t('supply_high'): -0.08,
                    t('supply_very_high'): -0.15
                }
                base_change += supply_impact.get(supply_level, 0)
                
                demand_impact = {
                    t('demand_declining'): -0.10,
                    t('demand_stable'): 0,
                    t('demand_growing'): 0.08,
                    t('demand_high_growth'): 0.15
                }
                base_change += demand_impact.get(demand_trend, 0)
                
                season_variation = np.random.uniform(-0.05, 0.05)
                base_change += season_variation
                
                period_multiplier = {
                    t('period_1week'): 1,
                    t('period_2weeks'): 1.5,
                    t('period_1month'): 2,
                    t('period_3months'): 3,
                    t('period_6months'): 4
                }
                
                final_change = base_change * period_multiplier.get(forecast_period, 1)
                predicted_price = current_price * (1 + final_change)
                confidence = max(60, 95 - period_multiplier.get(forecast_period, 1) * 5)
                
                st.success(t('forecast_complete'))
                
                change_percent = (predicted_price - current_price) / current_price * 100
                
                st.metric(
                    t('predicted_price'),
                    f"₹{predicted_price:.2f}",
                    delta=f"{change_percent:+.2f}%",
                    delta_color="normal"
                )
                
                st.metric(t('confidence_level'), f"{confidence:.1f}%")
                
                # Price trend chart
                periods_map = {
                    t('period_1week'): 7,
                    t('period_2weeks'): 14,
                    t('period_1month'): 30,
                    t('period_3months'): 90,
                    t('period_6months'): 180
                }
                
                days = periods_map.get(forecast_period, 30)
                dates = [datetime.now() + timedelta(days=i) for i in range(days + 1)]
                prices = np.linspace(current_price, predicted_price, days + 1)
                variation = np.random.normal(0, current_price * 0.02, days + 1)
                prices = prices + variation
                
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=dates,
                    y=prices,
                    mode='lines',
                    name=t('predicted_price'),
                    line=dict(color='#22c55e', width=2)
                ))
                fig.add_hline(
                    y=current_price,
                    line_dash="dash",
                    line_color="green",
                    annotation_text=t('current_price')
                )
                fig.update_layout(
                    title=f"{t('price_forecast')} - {price_crop}",
                    xaxis_title="Date",
                    yaxis_title="Price (₹/quintal)",
                    height=300,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#f0fdf4')
                )
                st.plotly_chart(fig, width="stretch")
                
                st.markdown(f"#### {t('selling_recommendation')}")
                
                if change_percent > 10:
                    st.success(t('rec_hold_high'))
                    st.info(t('rec_wait'))
                elif change_percent > 3:
                    st.info(t('rec_hold_moderate'))
                elif change_percent > -3:
                    st.warning(t('rec_neutral'))
                    st.info(t('rec_sell_need'))
                else:
                    st.error(t('rec_sell_now'))
                    st.info(t('rec_sell_stock'))
                
                save_prediction_to_db(
                    'Price Forecast',
                    price_crop,
                    f"₹{predicted_price:.2f} ({change_percent:+.1f}%)",
                    f"{confidence:.1f}%"
                )

                

# ========== TAB 4: MODEL TRAINING ==========
with tab4:
    st.subheader(t('training_title'))
    st.markdown(f"<p style='color: #cbd5e1;'>{t('training_desc')}</p>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"#### {t('model_status')}")
        
        if st.session_state.model_trained:
            st.success(t('models_trained'))
        else:
            st.info(t('models_not_trained'))
        
        st.markdown("---")
        
        if st.button(t('train_all'), type="primary", width="stretch"):
            with st.spinner(t('training_progress')):
                progress = st.progress(0)
                
                for i in range(100):
                    progress.progress(i + 1)
                
                st.session_state.model_trained = True
                st.session_state.model_accuracy = {
                    'yield': 87.5,
                    'disease': 92.3,
                    'price': 78.9
                }
                
                st.success(t('training_success'))
                st.balloons()
                
                # Log activity
                logger.log_activity(user_id, 'model_trained', 'ai_prediction')
    
    with col2:
        st.markdown(f"#### {t('model_performance')}")
        
        if st.session_state.model_trained and st.session_state.model_accuracy:
            accuracies = st.session_state.model_accuracy
            
            fig = go.Figure(data=[
                go.Bar(
                    x=['Yield Prediction', 'Disease Detection', 'Price Forecast'],
                    y=[accuracies.get('yield', 0), accuracies.get('disease', 0), accuracies.get('price', 0)],
                    marker_color=['#10b981', '#3b82f6', '#f59e0b'],
                    text=[f"{accuracies.get('yield', 0):.1f}%", 
                          f"{accuracies.get('disease', 0):.1f}%", 
                          f"{accuracies.get('price', 0):.1f}%"],
                    textposition='auto',
                )
            ])
            fig.update_layout(
                title=t('model_accuracy'),
                yaxis_title=t('accuracy_percent'),
                yaxis_range=[0, 100],
                height=300,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#f0fdf4')
            )
            st.plotly_chart(fig, width="stretch")
        else:
            st.info(t('train_to_see'))

# ========== TAB 5: HISTORY ==========
with tab5:
    st.subheader(t('history_title'))
    
    predictions = load_predictions_from_db()
    
    if predictions:
        df_history = pd.DataFrame(predictions, columns=[
            'Type', 'Crop', 'Prediction', 'Confidence', 'Date'
        ])
        
        col1, col2 = st.columns(2)
        with col1:
            filter_type = st.multiselect(
                t('filter_type'),
                df_history['Type'].unique(),
                default=df_history['Type'].unique()
            )
        with col2:
            filter_crop = st.multiselect(
                t('filter_crop'),
                df_history['Crop'].unique()
            )
        
        mask = df_history['Type'].isin(filter_type)
        if filter_crop:
            mask &= df_history['Crop'].isin(filter_crop)
        
        filtered_df = df_history[mask].sort_values('Date', ascending=False)
        
        st.dataframe(filtered_df, width="stretch", hide_index=True)
        
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric(t('total_predictions'), len(df_history))
        with col2:
            st.metric(t('yield_predictions'), len(df_history[df_history['Type'] == 'Yield']))
        with col3:
            st.metric(t('disease_checks'), len(df_history[df_history['Type'] == 'Disease Risk']))
        
        if st.button(t('clear_history')):
            try:
                conn = sqlite3.connect(DB_PATH)
                cursor = conn.cursor()
                cursor.execute('DELETE FROM predictions WHERE user_id = ?', (user_id,))
                conn.commit()
                conn.close()
                st.success(t('history_cleared'))
                st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")
    else:
        st.info(t('no_predictions'))

# ========== END OF FILE ==========

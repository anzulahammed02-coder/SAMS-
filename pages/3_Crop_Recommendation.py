# FILE: pages/3_Crop_Recommendation.py
# ENHANCED AI CROP RECOMMENDATION WITH DARK MODE & TRANSLATIONS

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import numpy as np
import os
import sys

st.set_page_config(
    page_title="AI Crop Recommendation",
    page_icon="🌾",
    layout="wide"
)

# Fix import path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

# ============================================================================
# AUTHENTICATION
# ============================================================================

def require_login():
    """Redirect if not authenticated"""
    if not st.session_state.get('authenticated', False):
        st.error("❌ Please login first")
        if st.button("🔓 Login", use_container_width=True):
            st.switch_page("pages/0_Authentication.py")
        st.stop()

require_login()

# ============================================================================
# TRANSLATIONS
# ============================================================================

try:
    from utils.i18n import get_translator
    translator = get_translator()
    translator.load_page_translations('crop_recommendation')
    def t(key): return translator.t(key)
    HAS_I18N = True
except:
    def t(key): return key
    HAS_I18N = False

# ============================================================================
# DARK MODE CSS - PERFECT TEXT VISIBILITY
# ============================================================================

language = st.session_state.get('language', 'en')
direction = 'rtl' if language == 'ar' else 'ltr'

st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    
    * {{
        font-family: 'Inter', sans-serif;
        direction: {direction};
    }}
    
    /* Dark Mode Background */
    [data-testid="stAppViewContainer"] {{
        background: linear-gradient(135deg, #0a1929 0%, #1a2332 50%, #0d3a2e 100%);
    }}
    
    /* Ensure all text is visible */
    h1, h2, h3, h4, h5, h6, p, span, div, label, li {{
        color: #e8f5e9 !important;
        text-shadow: 0 1px 3px rgba(0,0,0,0.4);
    }}
    
    /* Main Header */
    .main-header {{
        background: linear-gradient(135deg, rgba(46, 125, 50, 0.9), rgba(102, 187, 106, 0.9));
        padding: 2.5rem;
        border-radius: 20px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 10px 40px rgba(46, 125, 50, 0.3);
        border: 2px solid rgba(74, 222, 128, 0.3);
        animation: slideDown 0.7s ease;
    }}
    
    @keyframes slideDown {{
        from {{ transform: translateY(-40px); opacity: 0; }}
        to {{ transform: translateY(0); opacity: 1; }}
    }}
    
    .main-header h1 {{
        margin: 0;
        font-size: 2.8rem;
        font-weight: 800;
        color: #ffffff !important;
        text-shadow: 0 2px 6px rgba(0,0,0,0.3);
    }}
    
    .main-header p {{
        margin: 15px 0 0 0;
        font-size: 1.15rem;
        color: #e8f5e9 !important;
        font-weight: 500;
    }}
    
    /* Input Section */
    .input-section {{
        background: rgba(26, 35, 50, 0.7);
        padding: 2rem;
        border-radius: 15px;
        margin: 1.5rem 0;
        border: 2px solid rgba(74, 222, 128, 0.3);
        box-shadow: 0 8px 25px rgba(0,0,0,0.3);
        backdrop-filter: blur(10px);
    }}
    
    .input-section h3 {{
        color: #4ade80 !important;
        margin-top: 0;
        font-size: 1.4rem;
        font-weight: 700;
    }}
    
    /* Crop Cards */
    .crop-card {{
        background: linear-gradient(135deg, rgba(26, 35, 50, 0.9), rgba(13, 58, 46, 0.9));
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.4);
        transition: all 0.4s ease;
        border: 2px solid rgba(74, 222, 128, 0.3);
        position: relative;
        overflow: hidden;
        animation: fadeInUp 0.5s ease;
    }}
    
    @keyframes fadeInUp {{
        from {{ transform: translateY(30px); opacity: 0; }}
        to {{ transform: translateY(0); opacity: 1; }}
    }}
    
    .crop-card:hover {{
        transform: translateY(-10px);
        box-shadow: 0 15px 45px rgba(74, 222, 128, 0.4);
        border-color: #4ade80;
    }}
    
    .crop-icon {{
        font-size: 3.5rem;
        margin-bottom: 1rem;
        text-align: center;
        animation: bounce 2s infinite;
    }}
    
    @keyframes bounce {{
        0%, 100% {{ transform: translateY(0); }}
        50% {{ transform: translateY(-10px); }}
    }}
    
    .crop-name {{
        font-size: 1.8rem;
        font-weight: 700;
        color: #4ade80 !important;
        margin: 0.5rem 0;
        text-align: center;
        text-shadow: 0 2px 4px rgba(0,0,0,0.4);
    }}
    
    /* Suitability Badges */
    .suitability-badge {{
        display: inline-block;
        padding: 10px 20px;
        border-radius: 25px;
        font-weight: 700;
        font-size: 0.95rem;
        margin: 10px 5px;
        text-align: center;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }}
    
    .suit-excellent {{
        background: linear-gradient(135deg, #4CAF50 0%, #8BC34A 100%);
        color: #ffffff !important;
        box-shadow: 0 4px 15px rgba(76, 175, 80, 0.4);
    }}
    
    .suit-good {{
        background: linear-gradient(135deg, #66BB6A 0%, #9CCC65 100%);
        color: #ffffff !important;
        box-shadow: 0 4px 15px rgba(102, 187, 106, 0.4);
    }}
    
    .suit-moderate {{
        background: linear-gradient(135deg, #FFA726 0%, #FFB74D 100%);
        color: #ffffff !important;
        box-shadow: 0 4px 15px rgba(255, 167, 38, 0.4);
    }}
    
    .suit-low {{
        background: linear-gradient(135deg, #EF5350 0%, #E57373 100%);
        color: #ffffff !important;
        box-shadow: 0 4px 15px rgba(239, 83, 80, 0.4);
    }}
    
    /* Progress Bar */
    .progress-bar-bg {{
        background: rgba(224, 224, 224, 0.2);
        border-radius: 25px;
        height: 35px;
        overflow: hidden;
        box-shadow: inset 0 2px 5px rgba(0,0,0,0.3);
    }}
    
    .progress-bar {{
        height: 100%;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #ffffff !important;
        font-weight: 700;
        font-size: 0.95rem;
        background: linear-gradient(90deg, #4CAF50 0%, #8BC34A 100%);
        transition: width 1s ease;
        text-shadow: 0 1px 2px rgba(0,0,0,0.3);
    }}
    
    /* Season Cards */
    .season-card {{
        background: rgba(26, 35, 50, 0.8);
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 8px 25px rgba(0,0,0,0.3);
        margin: 1.5rem 0;
        transition: all 0.3s ease;
        border-left: 5px solid;
        animation: fadeInUp 0.5s ease;
    }}
    
    .season-card:hover {{
        transform: translateY(-5px);
        box-shadow: 0 12px 35px rgba(0,0,0,0.4);
    }}
    
    .season-kharif {{ 
        border-left-color: #4CAF50; 
        background: linear-gradient(135deg, rgba(76, 175, 80, 0.1) 0%, rgba(26, 35, 50, 0.8) 20%);
    }}
    
    .season-rabi {{ 
        border-left-color: #FFA726; 
        background: linear-gradient(135deg, rgba(255, 167, 38, 0.1) 0%, rgba(26, 35, 50, 0.8) 20%);
    }}
    
    .season-zaid {{ 
        border-left-color: #29B6F6; 
        background: linear-gradient(135deg, rgba(41, 182, 246, 0.1) 0%, rgba(26, 35, 50, 0.8) 20%);
    }}
    
    /* Stat Boxes */
    .stat-box {{
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.8), rgba(118, 75, 162, 0.8));
        color: #ffffff !important;
        padding: 2rem;
        border-radius: 15px;
        text-align: center;
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3);
        transition: all 0.3s ease;
        animation: fadeInUp 0.5s ease;
        border: 2px solid rgba(255, 255, 255, 0.1);
    }}
    
    .stat-box:hover {{
        transform: translateY(-5px);
        box-shadow: 0 12px 35px rgba(102, 126, 234, 0.5);
    }}
    
    .stat-number {{
        font-size: 2.5rem;
        font-weight: 700;
        margin: 10px 0;
        color: #ffffff !important;
    }}
    
    .stat-label {{
        font-size: 0.95rem;
        opacity: 0.95;
        font-weight: 500;
        color: #e8f5e9 !important;
    }}
    
    /* Info Boxes */
    .info-box {{
        background: rgba(33, 150, 243, 0.15);
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 5px solid #2196F3;
        margin: 1rem 0;
        box-shadow: 0 4px 12px rgba(33, 150, 243, 0.2);
        backdrop-filter: blur(10px);
    }}
    
    .success-box {{
        background: rgba(76, 175, 80, 0.15);
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 5px solid #4CAF50;
        margin: 1rem 0;
        box-shadow: 0 4px 12px rgba(76, 175, 80, 0.2);
        backdrop-filter: blur(10px);
    }}
    
    .warning-box {{
        background: rgba(255, 167, 38, 0.15);
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 5px solid #FFA726;
        margin: 1rem 0;
        box-shadow: 0 4px 12px rgba(255, 167, 38, 0.2);
        backdrop-filter: blur(10px);
    }}
    
    /* Section Header */
    .section-header {{
        font-size: 1.8rem;
        font-weight: 700;
        color: #4ade80 !important;
        margin: 2rem 0 1.5rem 0;
        display: flex;
        align-items: center;
        gap: 12px;
        border-bottom: 3px solid #4ade80;
        padding-bottom: 0.75rem;
        text-shadow: 0 2px 4px rgba(0,0,0,0.3);
    }}
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 8px;
        background-color: transparent;
    }}
    
    .stTabs [data-baseweb="tab"] {{
        background: rgba(26, 35, 50, 0.7);
        border-radius: 12px 12px 0 0;
        padding: 15px 25px;
        font-weight: 600;
        color: #e8f5e9 !important;
        border: 2px solid rgba(74, 222, 128, 0.2);
        transition: all 0.3s ease;
    }}
    
    .stTabs [aria-selected="true"] {{
        background: linear-gradient(135deg, rgba(46, 125, 50, 0.9), rgba(102, 187, 106, 0.9));
        color: #ffffff !important;
        box-shadow: 0 4px 15px rgba(46, 125, 50, 0.3);
        border-color: #4ade80;
    }}
    
    /* Buttons */
    .stButton > button {{
        background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%) !important;
        color: white !important;
        font-weight: 600 !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.75rem 1.5rem !important;
        box-shadow: 0 4px 12px rgba(34, 197, 94, 0.3) !important;
        transition: all 0.3s ease !important;
    }}
    
    .stButton > button:hover {{
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 20px rgba(34, 197, 94, 0.5) !important;
    }}
    
    /* Sliders - Dark Mode Compatible */
    .stSlider > div > div > div {{
        color: #e8f5e9 !important;
    }}
    
    /* Select boxes */
    .stSelectbox label, .stRadio label, .stMultiSelect label {{
        color: #e8f5e9 !important;
        font-weight: 600 !important;
    }}
    
    /* Metrics */
    [data-testid="stMetricValue"] {{
        color: #4ade80 !important;
        font-weight: 700 !important;
    }}
    
    [data-testid="stMetricLabel"] {{
        color: #e8f5e9 !important;
    }}
    
    /* Expander */
    .streamlit-expanderHeader {{
        background: rgba(26, 35, 50, 0.7) !important;
        color: #e8f5e9 !important;
        font-weight: 600 !important;
        border: 2px solid rgba(74, 222, 128, 0.3) !important;
        border-radius: 12px !important;
    }}
    
    /* Dataframe */
    .dataframe {{
        color: #e8f5e9 !important;
        background: rgba(26, 35, 50, 0.7) !important;
    }}
    
    /* Footer */
    .footer-custom {{
        text-align: center;
        padding: 2.5rem;
        background: linear-gradient(135deg, rgba(46, 125, 50, 0.9), rgba(102, 187, 106, 0.9));
        color: #ffffff !important;
        border-radius: 15px;
        margin-top: 3rem;
        box-shadow: 0 8px 25px rgba(46, 125, 50, 0.3);
        border: 2px solid rgba(74, 222, 128, 0.2);
    }}
    
    .footer-custom h3, .footer-custom p {{
        color: #ffffff !important;
    }}
    
    /* Divider */
    .custom-divider {{
        margin: 2rem 0;
        border: none;
        height: 2px;
        background: linear-gradient(90deg, transparent, #4ade80, transparent);
    }}
    </style>
""", unsafe_allow_html=True)

# ============================================================================
# CROP DATABASE (ENHANCED WITH REALISTIC DATA)
# ============================================================================

CROP_DATABASE = {
    "Rice": {
        "icon": "🍚",
        "temp_range": (20, 35),
        "rainfall": (150, 300),
        "humidity": (60, 80),
        "ph_range": (5.5, 7.0),
        "season": ["Kharif"],
        "nitrogen": "High (80-120 kg/ha)",
        "phosphorus": "Medium (40-60 kg/ha)",
        "potassium": "Medium (40-60 kg/ha)",
        "growth_days": "120-150",
        "water_req": "Very High (1200-1500mm)",
        "tips": "Requires flooded conditions, transplanting recommended at 25-30 days",
        "yield": "4-6 tons/hectare",
        "market_value": "₹20-25/kg",
        "diseases": ["Blast", "Bacterial Leaf Blight", "Sheath Rot"],
        "soil_type": "Clay loam, good water retention"
    },
    "Wheat": {
        "icon": "🌾",
        "temp_range": (15, 25),
        "rainfall": (50, 100),
        "humidity": (50, 70),
        "ph_range": (6.0, 7.5),
        "season": ["Rabi"],
        "nitrogen": "High (120-150 kg/ha)",
        "phosphorus": "High (60-80 kg/ha)",
        "potassium": "Medium (40-60 kg/ha)",
        "growth_days": "120-150",
        "water_req": "Medium (450-650mm)",
        "tips": "Cool weather crop, avoid waterlogging, 3-4 irrigations needed",
        "yield": "3-5 tons/hectare",
        "market_value": "₹22-27/kg",
        "diseases": ["Rust (Yellow, Brown, Black)", "Smut", "Karnal Bunt"],
        "soil_type": "Loamy soil with good drainage"
    },
    "Maize": {
        "icon": "🌽",
        "temp_range": (20, 30),
        "rainfall": (60, 110),
        "humidity": (55, 75),
        "ph_range": (5.8, 7.0),
        "season": ["Kharif", "Rabi"],
        "nitrogen": "High (120-180 kg/ha)",
        "phosphorus": "Medium (60-80 kg/ha)",
        "potassium": "Low (40-60 kg/ha)",
        "growth_days": "90-120",
        "water_req": "Medium (500-800mm)",
        "tips": "Versatile crop, responds well to fertilizers, good for crop rotation",
        "yield": "5-8 tons/hectare",
        "market_value": "₹18-22/kg",
        "diseases": ["Downy Mildew", "Turcicum Leaf Blight", "Maydis Leaf Blight"],
        "soil_type": "Sandy loam with good drainage"
    },
    "Cotton": {
        "icon": "🌱",
        "temp_range": (22, 32),
        "rainfall": (75, 125),
        "humidity": (60, 80),
        "ph_range": (6.0, 7.5),
        "season": ["Kharif"],
        "nitrogen": "High (100-150 kg/ha)",
        "phosphorus": "Medium (50-75 kg/ha)",
        "potassium": "High (50-100 kg/ha)",
        "growth_days": "150-180",
        "water_req": "Medium (700-1300mm)",
        "tips": "Cash crop, requires intensive pest management, Bt cotton recommended",
        "yield": "2-3 tons/hectare",
        "market_value": "₹55-70/kg",
        "diseases": ["Bollworm", "Fusarium Wilt", "Bacterial Blight"],
        "soil_type": "Deep black soil (Vertisol)"
    },
    "Sugarcane": {
        "icon": "🎋",
        "temp_range": (20, 35),
        "rainfall": (150, 250),
        "humidity": (65, 85),
        "ph_range": (6.0, 7.5),
        "season": ["Year-round"],
        "nitrogen": "Very High (150-200 kg/ha)",
        "phosphorus": "High (80-100 kg/ha)",
        "potassium": "High (80-120 kg/ha)",
        "growth_days": "300-365",
        "water_req": "Very High (1500-2500mm)",
        "tips": "Long duration crop, requires heavy irrigation, drip irrigation recommended",
        "yield": "70-100 tons/hectare",
        "market_value": "₹2.8-3.5/kg",
        "diseases": ["Red Rot", "Smut", "Wilt"],
        "soil_type": "Deep loamy soil with good drainage"
    },
    "Groundnut": {
        "icon": "🥜",
        "temp_range": (20, 30),
        "rainfall": (50, 100),
        "humidity": (50, 70),
        "ph_range": (6.0, 7.0),
        "season": ["Kharif", "Rabi"],
        "nitrogen": "Low (20-40 kg/ha - N-fixer)",
        "phosphorus": "Medium (40-60 kg/ha)",
        "potassium": "Medium (40-60 kg/ha)",
        "growth_days": "100-150",
        "water_req": "Medium (500-750mm)",
        "tips": "Leguminous crop, fixes atmospheric nitrogen, good for soil health",
        "yield": "1.5-2.5 tons/hectare",
        "market_value": "₹50-65/kg",
        "diseases": ["Tikka Disease", "Collar Rot", "Stem Rot"],
        "soil_type": "Well-drained sandy loam"
    },
    "Potato": {
        "icon": "🥔",
        "temp_range": (15, 25),
        "rainfall": (50, 75),
        "humidity": (70, 90),
        "ph_range": (5.0, 6.5),
        "season": ["Rabi"],
        "nitrogen": "High (120-150 kg/ha)",
        "phosphorus": "High (80-100 kg/ha)",
        "potassium": "High (100-150 kg/ha)",
        "growth_days": "90-120",
        "water_req": "Medium (500-700mm)",
        "tips": "Cool season crop, earthing up essential, certified seed recommended",
        "yield": "20-30 tons/hectare",
        "market_value": "₹15-25/kg",
        "diseases": ["Late Blight", "Early Blight", "Common Scab"],
        "soil_type": "Friable sandy loam"
    },
    "Tomato": {
        "icon": "🍅",
        "temp_range": (18, 27),
        "rainfall": (60, 100),
        "humidity": (60, 80),
        "ph_range": (6.0, 7.0),
        "season": ["Kharif", "Rabi", "Zaid"],
        "nitrogen": "Medium (100-120 kg/ha)",
        "phosphorus": "High (80-100 kg/ha)",
        "potassium": "High (80-120 kg/ha)",
        "growth_days": "60-90",
        "water_req": "Medium (600-800mm)",
        "tips": "Requires staking, drip irrigation ideal, hybrid varieties recommended",
        "yield": "25-40 tons/hectare",
        "market_value": "₹10-30/kg (seasonal)",
        "diseases": ["Leaf Curl Virus", "Early/Late Blight", "Bacterial Wilt"],
        "soil_type": "Well-drained loamy soil"
    },
    "Onion": {
        "icon": "🧅",
        "temp_range": (15, 25),
        "rainfall": (40, 70),
        "humidity": (60, 70),
        "ph_range": (6.0, 7.0),
        "season": ["Rabi", "Kharif"],
        "nitrogen": "Medium (100-120 kg/ha)",
        "phosphorus": "Medium (50-70 kg/ha)",
        "potassium": "Medium (50-75 kg/ha)",
        "growth_days": "120-150",
        "water_req": "Low (350-550mm)",
        "tips": "Long-duration crop, avoid excess water near harvest, proper curing needed",
        "yield": "15-25 tons/hectare",
        "market_value": "₹20-40/kg (highly variable)",
        "diseases": ["Purple Blotch", "Stemphylium Blight", "Basal Rot"],
        "soil_type": "Fertile sandy loam"
    },
    "Chickpea": {
        "icon": "🫘",
        "temp_range": (15, 25),
        "rainfall": (60, 100),
        "humidity": (50, 70),
        "ph_range": (6.0, 7.5),
        "season": ["Rabi"],
        "nitrogen": "Low (20-30 kg/ha - N-fixer)",
        "phosphorus": "High (60-80 kg/ha)",
        "potassium": "Medium (40-50 kg/ha)",
        "growth_days": "120-150",
        "water_req": "Low (300-500mm)",
        "tips": "Drought tolerant, nitrogen fixing, avoid waterlogging",
        "yield": "1.5-2.5 tons/hectare",
        "market_value": "₹60-80/kg",
        "diseases": ["Wilt", "Blight", "Pod Borer"],
        "soil_type": "Well-drained clay loam"
    },
    "Banana": {
        "icon": "🍌",
        "temp_range": (15, 35),
        "rainfall": (120, 250),
        "humidity": (70, 85),
        "ph_range": (6.0, 7.5),
        "season": ["Year-round"],
        "nitrogen": "Very High (200-300 g/plant)",
        "phosphorus": "High (100-150 g/plant)",
        "potassium": "Very High (300-500 g/plant)",
        "growth_days": "300-365",
        "water_req": "Very High (1500-2000mm)",
        "tips": "Requires wind protection, tissue culture plants preferred, heavy feeder",
        "yield": "40-60 tons/hectare",
        "market_value": "₹15-30/kg",
        "diseases": ["Panama Wilt", "Sigatoka", "Bunchy Top Virus"],
        "soil_type": "Deep loamy soil with high organic matter"
    },
    "Coconut": {
        "icon": "🥥",
        "temp_range": (20, 35),
        "rainfall": (150, 300),
        "humidity": (70, 90),
        "ph_range": (5.5, 7.5),
        "season": ["Year-round"],
        "nitrogen": "High (600-800 g/tree/year)",
        "phosphorus": "Medium (300-500 g/tree/year)",
        "potassium": "High (600-1000 g/tree/year)",
        "growth_days": "1460-1825 (4-5 years to bearing)",
        "water_req": "Very High (2000-2500mm)",
        "tips": "Long-term crop, mixed farming ideal, drip irrigation beneficial",
        "yield": "80-100 nuts/tree/year",
        "market_value": "₹15-25/nut",
        "diseases": ["Root Wilt", "Bud Rot", "Leaf Blight"],
        "soil_type": "Well-drained sandy loam to clay loam"
    }
}

SEASON_INFO = {
    "Kharif": {
        "months": "June - October",
        "description": "Monsoon crops sown with onset of SW monsoon",
        "temp": "25-35°C",
        "rainfall": "High (700-1200mm)",
        "crops": ["Rice", "Maize", "Cotton", "Groundnut", "Banana"],
        "tips": "Heavy rainfall season, ensure proper drainage, disease pressure high",
        "color": "#4CAF50"
    },
    "Rabi": {
        "months": "October - March",
        "description": "Winter crops sown after monsoon retreat",
        "temp": "15-25°C",
        "rainfall": "Low-Medium (100-300mm)",
        "crops": ["Wheat", "Chickpea", "Potato", "Onion", "Maize"],
        "tips": "Cool season, requires irrigation, lower disease pressure",
        "color": "#FFA726"
    },
    "Zaid": {
        "months": "March - June",
        "description": "Summer crops between Rabi and Kharif",
        "temp": "30-40°C",
        "rainfall": "Low (50-150mm)",
        "crops": ["Tomato", "Watermelon", "Muskmelon", "Cucumber"],
        "tips": "Hot season, requires heavy irrigation, mulching recommended",
        "color": "#29B6F6"
    }
}

# ============================================================================
# USER INFO HEADER
# ============================================================================

user_name = st.session_state.get('user_name', 'Farmer')
user_email = st.session_state.get('user_email', 'farmer@example.com')

col1, col2 = st.columns([4, 1])

with col1:
    st.markdown(f"""
    <div style="background: rgba(26, 35, 50, 0.8); padding: 1.5rem; border-radius: 15px; 
                border-left: 4px solid #4ade80; margin-bottom: 1.5rem; backdrop-filter: blur(10px);">
        <div style="display: flex; align-items: center; gap: 15px;">
            <div style="font-size: 2rem;">👤</div>
            <div>
                <div style="font-weight: 700; color: #4ade80; font-size: 1.1rem;">{user_name}</div>
                <div style="color: #94a3b8; font-size: 0.9rem;">📧 {user_email}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    if st.button("🚪 Logout", use_container_width=True):
        for key in ['authenticated', 'user_id', 'user_name', 'user_email']:
            if key in st.session_state:
                del st.session_state[key]
        st.success("✅ Logged out!")
        st.rerun()

# ============================================================================
# MAIN HEADER
# ============================================================================

st.markdown("""
    <div class="main-header">
        <h1>🌾 AI-Powered Crop Recommendation System</h1>
        <p>Intelligent crop suggestions based on soil, climate, and season analysis</p>
    </div>
""", unsafe_allow_html=True)

# ============================================================================
# MAIN TABS
# ============================================================================

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🎯 Get Recommendations",
    "🌱 Crop Database",
    "📊 Compare Crops",
    "📅 Seasonal Guide",
    "📈 Analytics"
])

# ============================================================================
# TAB 1: GET RECOMMENDATIONS
# ============================================================================

with tab1:
    st.markdown('<div class="section-header">🌾 Enter Your Farm Parameters</div>', unsafe_allow_html=True)
    
    st.markdown('<div class="input-section">', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🌡️ Climate Conditions")
        
        temperature = st.slider(
            "Average Temperature (°C)",
            min_value=10,
            max_value=45,
            value=25,
            help="Select average growing season temperature"
        )
        
        rainfall = st.slider(
            "Monthly Rainfall (cm)",
            min_value=20,
            max_value=300,
            value=100,
            help="Average monthly rainfall during crop season"
        )
        
        humidity = st.slider(
            "Humidity (%)",
            min_value=30,
            max_value=100,
            value=70,
            help="Average relative humidity percentage"
        )
    
    with col2:
        st.markdown("### 🌱 Soil Properties")
        
        ph_value = st.slider(
            "Soil pH Level",
            min_value=4.0,
            max_value=9.0,
            value=6.5,
            step=0.1,
            help="Soil acidity/alkalinity (6-7.5 optimal for most crops)"
        )
        
        nitrogen = st.select_slider(
            "Nitrogen Content",
            options=["Very Low", "Low", "Medium", "High", "Very High"],
            value="Medium",
            help="Soil nitrogen availability"
        )
        
        phosphorus = st.select_slider(
            "Phosphorus Content",
            options=["Very Low", "Low", "Medium", "High", "Very High"],
            value="Medium",
            help="Soil phosphorus availability"
        )
        
        potassium = st.select_slider(
            "Potassium Content",
            options=["Very Low", "Low", "Medium", "High", "Very High"],
            value="Medium",
            help="Soil potassium availability"
        )
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("### 📅 Select Growing Season")
    selected_season = st.radio(
        "Season",
        ["All Seasons", "Kharif (Monsoon)", "Rabi (Winter)", "Zaid (Summer)"],
        horizontal=True,
        help="Choose the season when you plan to cultivate"
    )
    
    if st.button("🔍 Get Crop Recommendations", use_container_width=True, type="primary"):
        st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
        st.markdown('<div class="section-header">🏆 Recommended Crops for Your Conditions</div>', unsafe_allow_html=True)
        
        recommendations = []
        
        for crop_name, crop_data in CROP_DATABASE.items():
            # Temperature score
            temp_min, temp_max = crop_data["temp_range"]
            if temp_min <= temperature <= temp_max:
                temp_score = 100
            elif temperature < temp_min:
                temp_score = max(0, 100 - abs(temperature - temp_min) * 10)
            else:
                temp_score = max(0, 100 - abs(temperature - temp_max) * 10)
            
            # Rainfall score
            rain_min, rain_max = crop_data["rainfall"]
            if rain_min <= rainfall <= rain_max:
                rain_score = 100
            elif rainfall < rain_min:
                rain_score = max(0, 100 - abs(rainfall - rain_min) * 2)
            else:
                rain_score = max(0, 100 - abs(rainfall - rain_max) * 2)
            
            # pH score
            ph_min, ph_max = crop_data["ph_range"]
            if ph_min <= ph_value <= ph_max:
                ph_score = 100
            else:
                ph_score = max(0, 100 - abs(ph_value - (ph_min + ph_max) / 2) * 20)
            
            # Humidity score
            hum_min, hum_max = crop_data["humidity"]
            if hum_min <= humidity <= hum_max:
                hum_score = 100
            else:
                hum_score = max(0, 100 - abs(humidity - (hum_min + hum_max) / 2) * 2)
            
            # Overall suitability (weighted average)
            overall_score = (temp_score * 0.3 + rain_score * 0.3 + 
                           ph_score * 0.2 + hum_score * 0.2)
            
            # Filter by season
            season_match = True
            if selected_season != "All Seasons":
                season_key = selected_season.split()[0]
                season_match = season_key in crop_data["season"] or "Year-round" in crop_data["season"]
            
            if season_match:
                recommendations.append({
                    "crop": crop_name,
                    "score": overall_score,
                    "data": crop_data,
                    "temp_score": temp_score,
                    "rain_score": rain_score,
                    "ph_score": ph_score,
                    "hum_score": hum_score
                })
        
        recommendations.sort(key=lambda x: x["score"], reverse=True)
        
        if recommendations:
            st.markdown("### 🥇 Top 3 Recommended Crops")
            
            top_3 = recommendations[:3]
            cols = st.columns(3)
            
            for idx, rec in enumerate(top_3):
                with cols[idx]:
                    crop = rec["crop"]
                    score = rec["score"]
                    data = rec["data"]
                    
                    if score >= 80:
                        suit_class = "suit-excellent"
                        suit_text = "Excellent"
                    elif score >= 60:
                        suit_class = "suit-good"
                        suit_text = "Good"
                    elif score >= 40:
                        suit_class = "suit-moderate"
                        suit_text = "Moderate"
                    else:
                        suit_class = "suit-low"
                        suit_text = "Low"
                    
                    st.markdown(f"""
                        <div class="crop-card">
                            <div class="crop-icon">{data['icon']}</div>
                            <div class="crop-name">{crop}</div>
                            <div style="text-align: center;">
                                <span class="suitability-badge {suit_class}">
                                    {suit_text} Match
                                </span>
                            </div>
                            <div class="progress-container" style="margin: 1rem 0;">
                                <div class="progress-bar-bg">
                                    <div class="progress-bar" style="width: {score}%;">
                                        {score:.0f}% Suitable
                                    </div>
                                </div>
                            </div>
                        </div>
                    """, unsafe_allow_html=True)
                    
                    st.markdown(f"""
                    <div style="background: rgba(26, 35, 50, 0.6); padding: 1.5rem; border-radius: 12px; 
                                margin-top: 1rem; border: 1px solid rgba(74, 222, 128, 0.2);">
                        <p style="color: #e8f5e9; margin: 0.5rem 0;"><strong style="color: #4ade80;">Season:</strong> {', '.join(data['season'])}</p>
                        <p style="color: #e8f5e9; margin: 0.5rem 0;"><strong style="color: #4ade80;">Growth Period:</strong> {data['growth_days']} days</p>
                        <p style="color: #e8f5e9; margin: 0.5rem 0;"><strong style="color: #4ade80;">Expected Yield:</strong> {data['yield']}</p>
                        <p style="color: #e8f5e9; margin: 0.5rem 0;"><strong style="color: #4ade80;">Market Value:</strong> {data['market_value']}</p>
                        <p style="color: #e8f5e9; margin: 0.5rem 0;"><strong style="color: #4ade80;">Water Requirement:</strong> {data['water_req']}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    with st.expander("📊 Detailed Analysis", expanded=False):
                        st.markdown("**Suitability Breakdown:**")
                        
                        categories = ['Temperature', 'Rainfall', 'pH Level', 'Humidity']
                        values = [rec['temp_score'], rec['rain_score'], rec['ph_score'], rec['hum_score']]
                        
                        fig = go.Figure()
                        fig.add_trace(go.Scatterpolar(
                            r=values,
                            theta=categories,
                            fill='toself',
                            name=crop,
                            line_color='#4ade80',
                            fillcolor='rgba(74, 222, 128, 0.3)'
                        ))
                        
                        fig.update_layout(
                            polar=dict(
                                radialaxis=dict(
                                    visible=True, 
                                    range=[0, 100],
                                    gridcolor='rgba(255,255,255,0.2)'
                                ),
                                angularaxis=dict(gridcolor='rgba(255,255,255,0.2)')
                            ),
                            showlegend=False,
                            height=300,
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            font=dict(color='#e8f5e9')
                        )
                        
                        st.plotly_chart(fig, use_container_width=True)
                        
                        st.markdown(f'<div class="info-box"><strong style="color: #4ade80;">Temperature Range:</strong> {data["temp_range"][0]}-{data["temp_range"][1]}°C</div>', unsafe_allow_html=True)
                        st.markdown(f'<div class="info-box"><strong style="color: #4ade80;">Rainfall:</strong> {data["rainfall"][0]}-{data["rainfall"][1]} cm/month</div>', unsafe_allow_html=True)
                        st.markdown(f'<div class="success-box"><strong style="color: #4ade80;">Soil Type:</strong> {data["soil_type"]}</div>', unsafe_allow_html=True)
                        st.markdown(f'<div class="warning-box"><strong style="color: #FFA726;">Common Diseases:</strong> {", ".join(data["diseases"])}</div>', unsafe_allow_html=True)
                        st.markdown(f'<div class="success-box"><strong style="color: #4ade80;">Cultivation Tips:</strong> {data["tips"]}</div>', unsafe_allow_html=True)
                        
                        st.markdown("**NPK Requirements:**")
                        col1, col2, col3 = st.columns(3)
                        col1.metric("Nitrogen (N)", data['nitrogen'])
                        col2.metric("Phosphorus (P)", data['phosphorus'])
                        col3.metric("Potassium (K)", data['potassium'])
            
            if len(recommendations) > 3:
                st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
                st.markdown("### 📋 Other Suitable Crops")
                
                other_crops = recommendations[3:]
                cols = st.columns(4)
                
                for idx, rec in enumerate(other_crops):
                    with cols[idx % 4]:
                        crop = rec["crop"]
                        score = rec["score"]
                        data = rec["data"]
                        
                        if score >= 60:
                            color = "#4CAF50"
                            suit = "Good"
                        elif score >= 40:
                            color = "#FFA726"
                            suit = "Moderate"
                        else:
                            color = "#EF5350"
                            suit = "Low"
                        
                        st.markdown(f"""
                            <div style="background: rgba(26, 35, 50, 0.8); padding: 20px; border-radius: 15px; 
                                        box-shadow: 0 8px 20px rgba(0,0,0,0.3); text-align: center;
                                        border-top: 4px solid {color}; transition: all 0.3s;
                                        border: 2px solid rgba(74, 222, 128, 0.2);">
                                <div style="font-size: 3rem; margin-bottom: 10px;">{data['icon']}</div>
                                <h4 style="margin: 10px 0; color: #4ade80;">{crop}</h4>
                                <div style="background: {color}; color: white; padding: 8px 12px; 
                                            border-radius: 15px; display: inline-block; font-size: 0.85rem;
                                            font-weight: 600;">
                                    {suit} - {score:.0f}%
                                </div>
                                <p style="color: #94a3b8; font-size: 0.85rem; margin-top: 8px;">{data['growth_days']}</p>
                            </div>
                        """, unsafe_allow_html=True)
        else:
            st.warning("⚠️ No suitable crops found for the given conditions. Try adjusting parameters.")

# ============================================================================
# TAB 2: CROP DATABASE
# ============================================================================

with tab2:
    st.markdown('<div class="section-header">🌱 Comprehensive Crop Database</div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        search_crop = st.text_input("🔍 Search Crop", placeholder="Enter crop name...")
    with col2:
        filter_season = st.selectbox("Filter by Season", ["All", "Kharif", "Rabi", "Zaid", "Year-round"])
    with col3:
        sort_by = st.selectbox("Sort by", ["Name", "Growth Days", "Yield"])
    
    filtered_crops = CROP_DATABASE.copy()
    
    if search_crop:
        filtered_crops = {k: v for k, v in filtered_crops.items() 
                         if search_crop.lower() in k.lower()}
    
    if filter_season != "All":
        filtered_crops = {k: v for k, v in filtered_crops.items() 
                         if filter_season in v["season"] or "Year-round" in v["season"]}
    
    if filtered_crops:
        st.markdown(f"### Found {len(filtered_crops)} crops matching your criteria")
        
        crops_list = list(filtered_crops.items())
        for i in range(0, len(crops_list), 3):
            cols = st.columns(3)
            for j in range(3):
                if i + j < len(crops_list):
                    crop_name, crop_data = crops_list[i + j]
                    
                    with cols[j]:
                        with st.expander(f"{crop_data['icon']} **{crop_name}**", expanded=False):
                            col1, col2 = st.columns(2)
                            with col1:
                                st.metric("Growth Period", crop_data['growth_days'])
                                st.metric("Expected Yield", crop_data['yield'])
                            with col2:
                                st.metric("Market Value", crop_data['market_value'])
                                st.metric("Water Need", crop_data['water_req'].split('(')[0])
                            
                            st.markdown("---")
                            st.markdown(f'<div class="info-box"><strong style="color: #4ade80;">Temperature:</strong> {crop_data["temp_range"][0]}-{crop_data["temp_range"][1]}°C</div>', unsafe_allow_html=True)
                            st.markdown(f'<div class="info-box"><strong style="color: #4ade80;">Rainfall:</strong> {crop_data["rainfall"][0]}-{crop_data["rainfall"][1]} cm/month</div>', unsafe_allow_html=True)
                            st.markdown(f'<div class="info-box"><strong style="color: #4ade80;">Soil pH:</strong> {crop_data["ph_range"][0]}-{crop_data["ph_range"][1]}</div>', unsafe_allow_html=True)
                            st.markdown(f'<div class="success-box"><strong style="color: #4ade80;">Soil Type:</strong> {crop_data["soil_type"]}</div>', unsafe_allow_html=True)
                            st.markdown(f'<div class="success-box"><strong style="color: #4ade80;">Season:</strong> {", ".join(crop_data["season"])}</div>', unsafe_allow_html=True)
                            
                            st.markdown("**NPK Requirements:**")
                            st.write(f"**N:** {crop_data['nitrogen']}")
                            st.write(f"**P:** {crop_data['phosphorus']}")
                            st.write(f"**K:** {crop_data['potassium']}")
                            
                            st.markdown(f'<div class="warning-box"><strong style="color: #FFA726;">Diseases:</strong> {", ".join(crop_data["diseases"])}</div>', unsafe_allow_html=True)
                            st.markdown(f'<div class="info-box"><strong style="color: #4ade80;">Tips:</strong> {crop_data["tips"]}</div>', unsafe_allow_html=True)
    else:
        st.info("ℹ️ No crops match your search criteria.")

# ============================================================================
# TAB 3: COMPARE CROPS
# ============================================================================

with tab3:
    st.markdown('<div class="section-header">📊 Compare Multiple Crops</div>', unsafe_allow_html=True)
    
    selected_crops = st.multiselect(
        "Choose crops to compare (2-4 crops)",
        list(CROP_DATABASE.keys()),
        default=list(CROP_DATABASE.keys())[:3],
        max_selections=4
    )
    
    if len(selected_crops) >= 2:
        comparison_data = {
            "Crop": [],
            "Season": [],
            "Growth Days": [],
            "Temperature": [],
            "Rainfall (cm)": [],
            "pH Range": [],
            "Yield": [],
            "Market Value": []
        }
        
        for crop in selected_crops:
            data = CROP_DATABASE[crop]
            comparison_data["Crop"].append(f"{data['icon']} {crop}")
            comparison_data["Season"].append(", ".join(data['season']))
            comparison_data["Growth Days"].append(data['growth_days'])
            comparison_data["Temperature"].append(f"{data['temp_range'][0]}-{data['temp_range'][1]}°C")
            comparison_data["Rainfall (cm)"].append(f"{data['rainfall'][0]}-{data['rainfall'][1]}")
            comparison_data["pH Range"].append(f"{data['ph_range'][0]}-{data['ph_range'][1]}")
            comparison_data["Yield"].append(data['yield'])
            comparison_data["Market Value"].append(data['market_value'])
        
        df_comparison = pd.DataFrame(comparison_data)
        
        st.markdown("### 📋 Comparison Table")
        st.dataframe(
            df_comparison, 
            use_container_width=True, 
            hide_index=True,
            height=250
        )
        
        st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
        st.markdown("### 🌡️ Temperature Requirements Comparison")
        
        temp_data = []
        for crop in selected_crops:
            data = CROP_DATABASE[crop]
            temp_data.append({
                'Crop': f"{data['icon']} {crop}", 
                'Min': data['temp_range'][0], 
                'Max': data['temp_range'][1]
            })
        
        fig = go.Figure()
        for item in temp_data:
            fig.add_trace(go.Bar(
                name=item['Crop'],
                x=[item['Crop']],
                y=[item['Max'] - item['Min']],
                base=[item['Min']],
                text=f"{item['Min']}-{item['Max']}°C",
                textposition='inside',
                marker_color='#4ade80',
                hovertemplate='<b>%{x}</b><br>Range: %{text}<extra></extra>'
            ))
        
        fig.update_layout(
            yaxis_title="Temperature (°C)", 
            showlegend=False, 
            height=400,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#e8f5e9'),
            yaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
            xaxis=dict(gridcolor='rgba(255,255,255,0.1)')
        )
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("### 💧 Rainfall Requirements")
        
        rain_data = []
        for crop in selected_crops:
            data = CROP_DATABASE[crop]
            rain_data.append({
                'Crop': crop,
                'Min Rainfall': data['rainfall'][0],
                'Max Rainfall': data['rainfall'][1]
            })
        
        df_rain = pd.DataFrame(rain_data)
        fig2 = px.bar(df_rain, x='Crop', y=['Min Rainfall', 'Max Rainfall'],
                     title='Rainfall Range (cm/month)',
                     barmode='group',
                     color_discrete_sequence=['#4ade80', '#22c55e'])
        fig2.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#e8f5e9'),
            yaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
            xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
            height=400
        )
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("ℹ️ Please select at least 2 crops to compare")

# ============================================================================
# TAB 4: SEASONAL GUIDE
# ============================================================================

with tab4:
    st.markdown('<div class="section-header">📅 Seasonal Crop Cultivation Guide</div>', unsafe_allow_html=True)
    
    for season_name, season_data in SEASON_INFO.items():
        st.markdown(f"""
            <div class="season-card season-{season_name.lower()}">
                <h3 style="color: {season_data['color']}; margin: 0 0 15px 0; font-size: 1.8rem;">
                    {'🌧️' if season_name == 'Kharif' else '❄️' if season_name == 'Rabi' else '☀️'} {season_name} Season
                </h3>
                <p style="color: #e8f5e9; margin: 0.5rem 0;"><strong style="color: #4ade80;">Duration:</strong> {season_data['months']}</p>
                <p style="color: #e8f5e9; margin: 0.5rem 0;">{season_data['description']}</p>
                <p style="color: #e8f5e9; margin: 0.5rem 0;"><strong style="color: #4ade80;">Temperature:</strong> {season_data['temp']}</p>
                <p style="color: #e8f5e9; margin: 0.5rem 0;"><strong style="color: #4ade80;">Rainfall:</strong> {season_data['rainfall']}</p>
                <p style="color: #e8f5e9; margin: 0.5rem 0;"><strong style="color: #4ade80;">Cultivation Tips:</strong> {season_data['tips']}</p>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"### Recommended Crops for {season_name} Season")
        cols = st.columns(min(len(season_data['crops']), 5))
        for idx, crop in enumerate(season_data['crops'][:5]):
            if crop in CROP_DATABASE:
                with cols[idx]:
                    crop_data = CROP_DATABASE[crop]
                    st.markdown(f"""
                        <div style="background: rgba(26, 35, 50, 0.8); padding: 20px; border-radius: 15px; 
                                    text-align: center; box-shadow: 0 8px 20px rgba(0,0,0,0.3);
                                    border-top: 4px solid {season_data['color']};
                                    border: 2px solid rgba(74, 222, 128, 0.2);
                                    transition: transform 0.3s;">
                            <div style="font-size: 3rem; margin-bottom: 10px;">{crop_data['icon']}</div>
                            <h4 style="margin: 10px 0; color: #4ade80;">{crop}</h4>
                            <p style="font-size: 0.9rem; color: #94a3b8;">{crop_data['growth_days']} days</p>
                            <p style="font-size: 0.85rem; color: #e8f5e9;">{crop_data['yield']}</p>
                        </div>
                    """, unsafe_allow_html=True)
        
        st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

# ============================================================================
# TAB 5: ANALYTICS
# ============================================================================

with tab5:
    st.markdown('<div class="section-header">📈 Crop Analytics Dashboard</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
            <div class="stat-box">
                <div style="font-size: 2rem;">🌾</div>
                <div class="stat-number">{len(CROP_DATABASE)}</div>
                <div class="stat-label">Total Crops in Database</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        kharif_count = sum(1 for c in CROP_DATABASE.values() if 'Kharif' in c['season'])
        st.markdown(f"""
            <div class="stat-box" style="background: linear-gradient(135deg, rgba(76, 175, 80, 0.8), rgba(139, 195, 74, 0.8));">
                <div style="font-size: 2rem;">🌧️</div>
                <div class="stat-number">{kharif_count}</div>
                <div class="stat-label">Kharif Crops</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        rabi_count = sum(1 for c in CROP_DATABASE.values() if 'Rabi' in c['season'])
        st.markdown(f"""
            <div class="stat-box" style="background: linear-gradient(135deg, rgba(255, 167, 38, 0.8), rgba(255, 183, 77, 0.8));">
                <div style="font-size: 2rem;">❄️</div>
                <div class="stat-number">{rabi_count}</div>
                <div class="stat-label">Rabi Crops</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        year_round = sum(1 for c in CROP_DATABASE.values() if 'Year-round' in c['season'])
        st.markdown(f"""
            <div class="stat-box" style="background: linear-gradient(135deg, rgba(41, 182, 246, 0.8), rgba(79, 195, 247, 0.8));">
                <div style="font-size: 2rem;">🔄</div>
                <div class="stat-number">{year_round}</div>
                <div class="stat-label">Year-Round Crops</div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
    st.markdown("### 📊 Growth Period Comparison")
    
    growth_data = []
    for crop, data in CROP_DATABASE.items():
        growth_str = data['growth_days'].split('-')[0]
        try:
            growth_days = int(growth_str)
        except:
            growth_days = 100
        growth_data.append({'Crop': crop, 'Days': growth_days, 'Icon': data['icon']})
    
    df_growth = pd.DataFrame(growth_data).sort_values('Days')
    
    fig = px.bar(
        df_growth, 
        x='Days', 
        y='Crop', 
        orientation='h',
        title='Crop Growth Duration (Days)',
        color='Days', 
        color_continuous_scale='Greens',
        text='Days'
    )
    fig.update_layout(
        height=500,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#e8f5e9'),
        yaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
        xaxis=dict(gridcolor='rgba(255,255,255,0.1)')
    )
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
    st.markdown("### 🌡️ Temperature Requirements Matrix")
    
    temp_data = []
    for crop, data in CROP_DATABASE.items():
        temp_data.append({
            'Crop': crop,
            'Min Temp': data['temp_range'][0],
            'Max Temp': data['temp_range'][1],
            'Avg Temp': (data['temp_range'][0] + data['temp_range'][1]) / 2
        })
    
    df_temp = pd.DataFrame(temp_data)
    
    fig2 = px.scatter(
        df_temp, 
        x='Min Temp', 
        y='Max Temp', 
        text='Crop', 
        size='Avg Temp',
        color='Avg Temp', 
        color_continuous_scale='RdYlGn',
        title='Crop Temperature Requirements (Min vs Max)',
        labels={'Min Temp': 'Minimum Temperature (°C)', 'Max Temp': 'Maximum Temperature (°C)'}
    )
    fig2.update_traces(textposition='top center', textfont_size=10)
    fig2.update_layout(
        height=500,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#e8f5e9'),
        yaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
        xaxis=dict(gridcolor='rgba(255,255,255,0.1)')
    )
    st.plotly_chart(fig2, use_container_width=True)
    
    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
    st.markdown("### 💧 Water Requirements Analysis")
    
    water_categories = {'Very High': 0, 'High': 0, 'Medium': 0, 'Low': 0}
    for crop_data in CROP_DATABASE.values():
        water_req = crop_data['water_req'].split('(')[0].strip()
        if water_req in water_categories:
            water_categories[water_req] += 1
    
    fig3 = go.Figure(data=[go.Pie(
        labels=list(water_categories.keys()),
        values=list(water_categories.values()),
        hole=.4,
        marker_colors=['#ef4444', '#f59e0b', '#22c55e', '#3b82f6']
    )])
    
    fig3.update_layout(
        title='Distribution of Crops by Water Requirement',
        height=400,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#e8f5e9')
    )
    st.plotly_chart(fig3, use_container_width=True)

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("""
    <div class="footer-custom">
        <h3>🌾 AI Crop Recommendation System</h3>
        <p>Empowering farmers with data-driven crop selection and precision agriculture</p>
        <p style="font-size: 0.9rem; margin-top: 15px;">
            Smart Agriculture • Sustainable Farming • Technology-Driven Solutions
        </p>
    </div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### 🌾 Crop Recommendation")
    st.info(f"📊 Total Crops: {len(CROP_DATABASE)}")
    
    st.markdown("---")
    st.markdown("### 🎯 Quick Tips")
    st.markdown("""
    **For Best Results:**
    - Use recent soil test data
    - Consider local climate
    - Match season with planting
    - Check market demand
    - Plan crop rotation
    """)
    
    st.markdown("---")
    if st.button("🏠 Back to Home", use_container_width=True, type="primary"):
        st.switch_page("Home.py")
    
    st.markdown("---")
    st.markdown("### 📞 Need Help?")
    st.caption("Contact local agricultural extension officers for personalized guidance")

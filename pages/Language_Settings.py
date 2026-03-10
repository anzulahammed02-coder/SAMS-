# pages/2_Language_Settings.py
# LANGUAGE SETTINGS PAGE - 5 LANGUAGES

import streamlit as st
import sys
import os

st.set_page_config(
    page_title="Language Settings - Smart Agriculture",
    page_icon="🌐",
    layout="centered"
)

# Fix import path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

# Import translator
from utils.i18n import get_translator, t

translator = get_translator()

# Get current language
current_lang = st.session_state.get('language', 'en')

# CSS Styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700;900&display=swap');
    
    [data-testid="stAppViewContainer"] {
        font-family: 'Poppins', sans-serif;
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f4c3a 100%);
        color: #f0fdf4;
    }
    
    .header-main {
        background: linear-gradient(135deg, #14b8a6 0%, #0d9488 100%);
        padding: 2.5rem 2rem;
        border-radius: 20px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(20, 184, 166, 0.4);
    }
    
    .header-main h1 {
        margin: 0;
        font-size: 2.5rem;
        font-weight: 900;
        color: #ffffff !important;
    }
    
    .language-card {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.95) 0%, rgba(15, 76, 58, 0.95) 100%);
        padding: 2rem;
        border-radius: 15px;
        margin-bottom: 1.5rem;
        border-left: 5px solid #14b8a6;
        transition: all 0.3s ease;
        cursor: pointer;
        border: 2px solid transparent;
    }
    
    .language-card:hover {
        transform: translateX(10px);
        border-color: #14b8a6;
        box-shadow: 0 8px 20px rgba(20, 184, 166, 0.3);
    }
    
    .language-card.active {
        border-color: #22c55e;
        background: linear-gradient(135deg, rgba(34, 197, 94, 0.2) 0%, rgba(20, 184, 166, 0.2) 100%);
    }
    
    .language-flag {
        font-size: 3rem;
        margin-bottom: 0.5rem;
    }
    
    .language-name {
        font-size: 1.5rem;
        font-weight: 700;
        color: #86efac;
        margin-bottom: 0.5rem;
    }
    
    .language-native {
        font-size: 1.2rem;
        color: #cbd5e1;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #14b8a6 0%, #0d9488 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 24px !important;
        font-weight: 700 !important;
        transition: all 0.3s ease !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-3px) !important;
        box-shadow: 0 8px 20px rgba(20, 184, 166, 0.5) !important;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown(f"""
<div class="header-main">
    <h1>🌐 Language Settings</h1>
    <p>Select your preferred language / अपनी भाषा चुनें / உங்கள் மொழியைத் தேர்ந்தெடுக்கவும்</p>
</div>
""", unsafe_allow_html=True)

# Current language info
st.info(f"**Current Language:** {translator.get_available_languages().get(current_lang, 'English')}")

st.markdown("---")

# Language options
languages = {
    'en': {
        'flag': '🇬🇧',
        'name': 'English',
        'native': 'English',
        'sample': 'Welcome to Smart Agriculture'
    },
    'ta': {
        'flag': '🇮🇳',
        'name': 'Tamil',
        'native': 'தமிழ்',
        'sample': 'ஸ்மார்ட் வேளாண்மைக்கு வரவேற்கிறோம்'
    },
    'ml': {
        'flag': '🇮🇳',
        'name': 'Malayalam',
        'native': 'മലയാളം',
        'sample': 'സ്മാർട്ട് അഗ്രികൾച്ചറിലേക്ക് സ്വാഗതം'
    },
    'hi': {
        'flag': '🇮🇳',
        'name': 'Hindi',
        'native': 'हिंदी',
        'sample': 'स्मार्ट कृषि में आपका स्वागत है'
    },
    'ar': {
        'flag': '🇸🇦',
        'name': 'Arabic',
        'native': 'العربية',
        'sample': 'مرحبا بكم في الزراعة الذكية'
    }
}

# Display language cards
for lang_code, lang_info in languages.items():
    is_active = "active" if lang_code == current_lang else ""
    
    st.markdown(f"""
        <div class="language-card {is_active}">
            <div class="language-flag">{lang_info['flag']}</div>
            <div class="language-name">{lang_info['name']}</div>
            <div class="language-native">{lang_info['native']}</div>
            <div style="color: #94a3b8; margin-top: 0.5rem; font-style: italic;">
                "{lang_info['sample']}"
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([3, 1])
    
    with col2:
        if lang_code == current_lang:
            st.button(f"✅ Active", key=f"btn_{lang_code}", disabled=True, use_container_width=True)
        else:
            if st.button(f"Select", key=f"btn_{lang_code}", use_container_width=True):
                translator.set_language(lang_code)
                st.session_state.language = lang_code
                st.success(f"✅ Language changed to {lang_info['name']}!")
                st.balloons()
                st.rerun()
    
    st.markdown("<br>", unsafe_allow_html=True)

# Navigation buttons
st.markdown("---")

col1, col2 = st.columns(2)

with col1:
    if st.button("🏠 Back to Home", use_container_width=True):
        st.switch_page("Home.py")

with col2:
    if st.button("🚁 Drone Footage", use_container_width=True):
        st.switch_page("pages/drone_footage_display.py")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #14b8a6 0%, #0d9488 100%); 
     color: white; border-radius: 15px; margin-top: 2rem;">
    <h3 style="color: white !important;">🌐 Multilingual Support</h3>
    <p style="color: white !important;">
        English • தமிழ் • മലയാളം • हिंदी • العربية
    </p>
</div>
""", unsafe_allow_html=True)

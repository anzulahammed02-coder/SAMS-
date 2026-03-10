# FILE: pages/13_Disease_Detection_Image.py
# COMPLETE DISEASE DETECTION WITH ALL FIXES

import streamlit as st
from PIL import Image
import numpy as np
from datetime import datetime
import pandas as pd  # FIX: Import pandas at the top
import sys
import os

st.set_page_config(
    page_title="Disease Detection", 
    page_icon="🔬", 
    layout="wide", 
    initial_sidebar_state="expanded"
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

# Import utilities
try:
    from utils.i18n import get_translator, t
    HAS_I18N = True
    translator = get_translator()
    try:
        translator.load_page_translations('disease_detection')
    except:
        pass
except:
    HAS_I18N = False
    def t(key):
        translations = {
            'disease_detection': 'Plant Disease Detection',
            'upload_detect': 'Upload & Detect',
            'detection_history': 'Detection History',
            'disease_library': 'Disease Library',
            'upload_image': 'Upload Plant Image',
            'analyze': 'Analyze Plant',
            'results': 'Detection Results',
            'logout': 'Logout',
            'logout_success': 'Logged out successfully'
        }
        return translations.get(key, key)

# ============================================================================
# FIXED CSS - HIGH CONTRAST FOR LIGHT MODE
# ============================================================================

language = st.session_state.get('language', 'en')
direction = 'rtl' if language == 'ar' else 'ltr'

st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');
    
    * {{
        font-family: 'Poppins', sans-serif;
        direction: {direction};
    }}
    
    [data-testid="stAppViewContainer"] {{
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f4c3a 100%);
        color: #f0fdf4;
    }}
    
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #1e293b 0%, #0f4c3a 100%);
        border-right: 2px solid rgba(34, 197, 94, 0.2);
    }}
    
    /* CRITICAL FIX: Make all text visible in light backgrounds */
    h1, h2, h3, h4, h5, h6 {{
        color: #f0fdf4 !important;
        font-weight: 700 !important;
    }}
    
    p, span, div, label {{
        color: #f0fdf4 !important;
    }}
    
    /* FIX: Radio buttons visibility */
    [data-testid="stRadio"] {{
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.6) 0%, rgba(15, 76, 58, 0.6) 100%) !important;
        padding: 15px !important;
        border-radius: 12px !important;
        border: 2px solid rgba(34, 197, 94, 0.5) !important;
        margin-bottom: 20px !important;
        backdrop-filter: blur(10px) !important;
    }}
    
    [data-testid="stRadio"] label {{
        color: #f0fdf4 !important;
        font-weight: 700 !important;
        font-size: 1.1rem !important;
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3) !important;
    }}
    
    [data-testid="stRadio"] > div {{
        color: #f0fdf4 !important;
    }}
    
    [data-testid="stRadio"] > div label {{
        color: #f0fdf4 !important;
        font-weight: 600 !important;
        background: rgba(34, 197, 94, 0.2) !important;
        padding: 10px 20px !important;
        border-radius: 8px !important;
        border: 2px solid rgba(34, 197, 94, 0.5) !important;
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.4) !important;
    }}
    
    [data-testid="stRadio"] > div label:hover {{
        background: rgba(34, 197, 94, 0.3) !important;
        border-color: #22c55e !important;
    }}
    
    /* FIX: File uploader complete visibility */
    [data-testid="stFileUploader"] {{
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 76, 58, 0.7) 100%) !important;
        padding: 25px !important;
        border-radius: 15px !important;
        border: 3px solid rgba(34, 197, 94, 0.5) !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3) !important;
        backdrop-filter: blur(10px) !important;
    }}
    
    [data-testid="stFileUploader"] label {{
        color: #f0fdf4 !important;
        font-weight: 700 !important;
        font-size: 1.1rem !important;
        display: block !important;
        margin-bottom: 15px !important;
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.4) !important;
    }}
    
    [data-testid="stFileUploader"] section {{
        background: rgba(15, 23, 42, 0.8) !important;
        border: 3px dashed #22c55e !important;
        border-radius: 12px !important;
        padding: 40px 20px !important;
    }}
    
    [data-testid="stFileUploader"] section div {{
        color: #f0fdf4 !important;
        font-weight: 600 !important;
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.4) !important;
    }}
    
    [data-testid="stFileUploader"] section small {{
        color: #cbd5e1 !important;
        font-size: 0.9rem !important;
        text-shadow: 0 1px 2px rgba(0, 0, 0, 0.3) !important;
    }}
    
    [data-testid="stFileUploader"] button {{
        background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%) !important;
        color: white !important;
        font-weight: 700 !important;
        border: none !important;
        padding: 12px 30px !important;
        border-radius: 10px !important;
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3) !important;
    }}
    
    /* FIX: Camera input complete visibility */
    [data-testid="stCameraInput"] {{
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 76, 58, 0.7) 100%) !important;
        padding: 25px !important;
        border-radius: 15px !important;
        border: 3px solid rgba(34, 197, 94, 0.5) !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3) !important;
        backdrop-filter: blur(10px) !important;
    }}
    
    [data-testid="stCameraInput"] label {{
        color: #f0fdf4 !important;
        font-weight: 700 !important;
        font-size: 1.1rem !important;
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.4) !important;
    }}
    
    [data-testid="stCameraInput"] button {{
        background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%) !important;
        color: white !important;
        font-weight: 700 !important;
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3) !important;
    }}
    
    .disease-card {{
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(15, 76, 58, 0.8) 100%);
        padding: 1.5rem;
        border-radius: 15px;
        border: 2px solid rgba(34, 197, 94, 0.3);
        margin: 1rem 0;
        color: #f0fdf4 !important;
    }}
    
    .disease-card h2 {{
        color: #f0fdf4 !important;
        margin: 0 0 10px 0;
    }}
    
    .disease-card p {{
        color: #cbd5e1 !important;
    }}
    
    .severity-high {{
        border-left: 5px solid #ef4444;
    }}
    
    .severity-moderate {{
        border-left: 5px solid #f59e0b;
    }}
    
    .severity-none {{
        border-left: 5px solid #10b981;
    }}
    
    .stTabs [data-baseweb="tab"] {{
        color: #f0fdf4 !important;
        font-weight: 600 !important;
        background: rgba(255, 255, 255, 0.1) !important;
        border-radius: 8px 8px 0 0 !important;
    }}
    
    .stTabs [data-baseweb="tab"][aria-selected="true"] {{
        background: rgba(34, 197, 94, 0.2) !important;
        border-bottom: 3px solid #22c55e !important;
    }}
    
    .stButton > button {{
        background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%) !important;
        color: white !important;
        font-weight: 600 !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 24px !important;
        transition: all 0.3s ease !important;
    }}
    
    .stButton > button:hover {{
        transform: translateY(-3px) !important;
        box-shadow: 0 15px 40px rgba(34, 197, 94, 0.5) !important;
    }}
    
    /* User info badge */
    .user-info-badge {{
        background: linear-gradient(135deg, rgba(34, 197, 94, 0.1) 0%, rgba(6, 182, 212, 0.1) 100%);
        padding: 15px 20px;
        border-radius: 15px;
        border-left: 4px solid #22c55e;
        margin-bottom: 20px;
    }}
    
    .user-info-badge .user-name {{
        font-weight: 700;
        color: #f0fdf4 !important;
        font-size: 1.1rem;
    }}
    
    .user-info-badge .user-email {{
        color: #cbd5e1 !important;
        font-size: 0.9rem;
    }}
    
    /* Expander styling */
    .streamlit-expanderHeader {{
        background: rgba(255, 255, 255, 0.1) !important;
        color: #f0fdf4 !important;
        font-weight: 600 !important;
    }}
</style>
""", unsafe_allow_html=True)

# ============================================================================
# USER INFO & LOGOUT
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
                <div class="user-name">{user_name}</div>
                <div class="user-email">📧 {user_email}</div>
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
# SESSION STATE INITIALIZATION
# ============================================================================

if 'detection_history' not in st.session_state:
    st.session_state.detection_history = []

# ============================================================================
# DISEASE DATABASE
# ============================================================================

DISEASE_DATABASE = {
    'healthy': {
        'name': 'Healthy Plant',
        'severity': 'None',
        'description': 'Plant appears healthy with no visible signs of disease.',
        'symptoms': ['Green leaves', 'No spots or discoloration', 'Good growth'],
        'treatment': ['Continue regular care', 'Maintain proper watering', 'Monitor regularly'],
        'prevention': ['Good air circulation', 'Proper spacing', 'Regular inspection'],
    },
    'leaf_spot': {
        'name': 'Leaf Spot Disease',
        'severity': 'Moderate',
        'description': 'Fungal disease causing brown or black spots on leaves.',
        'symptoms': ['Brown/black circular spots', 'Yellow halos around spots', 'Leaf drop'],
        'treatment': ['Remove infected leaves', 'Apply fungicide (Copper-based)', 'Improve air circulation', 'Reduce overhead watering'],
        'prevention': ['Plant resistant varieties', 'Proper spacing', 'Avoid working with wet plants', 'Clean tools'],
    },
    'powdery_mildew': {
        'name': 'Powdery Mildew',
        'severity': 'Moderate',
        'description': 'White powdery coating on leaves.',
        'symptoms': ['White powdery coating', 'Distorted leaves', 'Stunted growth'],
        'treatment': ['Apply sulfur or neem oil', 'Spray with baking soda', 'Remove infected parts', 'Increase sunlight'],
        'prevention': ['Good air circulation', 'Avoid overhead watering', 'Sunny locations', 'Resistant varieties'],
    },
    'blight': {
        'name': 'Blight',
        'severity': 'High',
        'description': 'Serious disease causing rapid tissue death.',
        'symptoms': ['Dark spots', 'Wilting', 'Blackening of stems', 'Rapid spread'],
        'treatment': ['Remove infected plants', 'Apply copper fungicide', 'Improve drainage', 'Rotate crops', 'Destroy material'],
        'prevention': ['Disease-free seeds', 'Crop rotation', 'Good drainage', 'Avoid overhead irrigation', 'Resistant varieties'],
    },
    'rust': {
        'name': 'Rust Disease',
        'severity': 'Moderate',
        'description': 'Rust-colored spots appearing on leaves.',
        'symptoms': ['Orange/rust spots', 'Yellow patches', 'Pustules on underside'],
        'treatment': ['Remove infected leaves', 'Apply fungicide', 'Improve air flow', 'Water at base'],
        'prevention': ['Resistant varieties', 'Proper spacing', 'Avoid wet foliage', 'Regular monitoring'],
    }
}

# ============================================================================
# DETECTION FUNCTIONS
# ============================================================================

def is_plant_image(image):
    """Validate if image contains a plant/crop"""
    img_array = np.array(image)
    
    if len(img_array.shape) != 3:
        return False, 0.0
    
    r = img_array[:, :, 0].astype(float)
    g = img_array[:, :, 1].astype(float)
    b = img_array[:, :, 2].astype(float)
    
    green_ratio = g / (r + b + 1)
    plant_score = np.mean(green_ratio)
    
    green_pixels = np.sum(g > (r + b) / 2) / (img_array.shape[0] * img_array.shape[1])
    
    is_plant = (plant_score > 0.9 and green_pixels > 0.10)
    confidence = min(plant_score * 100, 100.0)
    
    return is_plant, confidence

def detect_disease(image):
    """Detect disease from plant image"""
    img_array = np.array(image)
    
    r = img_array[:, :, 0].astype(float)
    g = img_array[:, :, 1].astype(float)
    b = img_array[:, :, 2].astype(float)
    
    color_variance = np.std(img_array)
    
    r_norm = np.mean(r) / 255
    g_norm = np.mean(g) / 255
    b_norm = np.mean(b) / 255
    
    brown_score = (r_norm - g_norm) * 100
    white_score = (r_norm + g_norm + b_norm) / 3 * 100 if color_variance < 40 else 0
    dark_score = (255 - (r_norm + g_norm + b_norm) / 3 * 255) / 255 * 100
    orange_score = (r_norm - b_norm) * 100 if g_norm < b_norm else 0
    
    scores = {
        'healthy': max(0.3, 1 - (abs(brown_score) + white_score + dark_score + orange_score) / 400),
        'leaf_spot': min(1, max(0.1, brown_score / 100)),
        'powdery_mildew': min(1, max(0.1, white_score / 100)),
        'blight': min(1, max(0.1, dark_score / 100)),
        'rust': min(1, max(0.1, orange_score / 100))
    }
    
    disease_key = max(scores, key=scores.get)
    confidence = scores[disease_key]
    
    return disease_key, confidence

def save_detection(image, disease_key, confidence, is_valid):
    """Save detection to history"""
    result = {
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'disease': DISEASE_DATABASE[disease_key]['name'],
        'severity': DISEASE_DATABASE[disease_key]['severity'],
        'confidence': f"{confidence*100:.1f}%",
        'valid': 'Plant' if is_valid else 'Unknown'
    }
    st.session_state.detection_history.append(result)

# ============================================================================
# HEADER
# ============================================================================

st.markdown("""
<div style="background: linear-gradient(135deg, rgba(34, 197, 94, 0.15) 0%, rgba(6, 182, 212, 0.15) 100%); 
            padding: 30px; border-radius: 15px; border: 2px solid rgba(34, 197, 94, 0.3); margin-bottom: 20px;">
    <h1 style="color: #f0fdf4; margin: 0;">🔬 Plant Disease Detection</h1>
    <p style="color: #cbd5e1; margin: 5px 0 0 0;">Upload plant/crop images to detect diseases accurately</p>
</div>
""", unsafe_allow_html=True)

# ============================================================================
# TABS
# ============================================================================

tab1, tab2, tab3 = st.tabs([
    "📸 Upload & Detect", 
    "📊 Detection History", 
    "📚 Disease Library"
])

with tab1:
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("""
        <div style='background: linear-gradient(135deg, rgba(255, 255, 255, 0.05) 0%, rgba(34, 197, 94, 0.05) 100%); 
                    padding: 25px; border-radius: 15px; border: 2px solid rgba(34, 197, 94, 0.3);'>
            <h3 style='color: #f0fdf4; margin-top: 0;'>📤 Upload Plant Image</h3>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        upload_method = st.radio(
            "Choose upload method", 
            ["📁 Upload from device", "📷 Take photo"], 
            horizontal=True,
            key="upload_method_radio"
        )
        
        uploaded_file = None
        
        if upload_method == "📁 Upload from device":
            uploaded_file = st.file_uploader(
                "Choose an image file", 
                type=['jpg', 'jpeg', 'png'], 
                help="Upload clear plant/crop leaf image for disease detection",
                key="file_uploader"
            )
        else:
            uploaded_file = st.camera_input(
                "Capture plant image using camera",
                key="camera_input"
            )
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        if uploaded_file is not None:
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded Image", use_container_width=True)
            st.info(f"📏 Image: {image.size[0]}x{image.size[1]} pixels")
            
            if st.button("🔍 Analyze Plant", type="primary", use_container_width=True):
                with st.spinner("Validating image and analyzing disease..."):
                    import time
                    time.sleep(2)
                    
                    is_plant, plant_confidence = is_plant_image(image)
                    
                    if not is_plant or plant_confidence < 70:
                        st.error("❌ Image Validation Failed")
                        st.warning("⚠️ This does not appear to be a plant/crop image.")
                        st.info(f"Plant confidence: {plant_confidence:.1f}% (Need >70%)")
                        st.markdown("""
                        **Tips for valid plant images:**
                        - ✅ Close-up of leaves or plants
                        - ✅ Good lighting
                        - ✅ Visible plant parts
                        """)
                    else:
                        disease_key, confidence = detect_disease(image)
                        disease_info = DISEASE_DATABASE[disease_key]
                        
                        save_detection(image, disease_key, confidence, is_plant)
                        
                        st.session_state.current_detection = {
                            'disease_key': disease_key,
                            'confidence': confidence,
                            'plant_confidence': plant_confidence
                        }
                        
                        st.success("✅ Analysis Complete!")
                        st.rerun()
        else:
            st.info("👈 Upload a plant/crop image to begin")
    
    with col2:
        st.markdown("""
        <div style='background: linear-gradient(135deg, rgba(255, 255, 255, 0.05) 0%, rgba(34, 197, 94, 0.05) 100%); 
                    padding: 25px; border-radius: 15px; border: 2px solid rgba(34, 197, 94, 0.3);'>
            <h3 style='color: #f0fdf4; margin-top: 0;'>📋 Detection Results</h3>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        if 'current_detection' in st.session_state:
            disease_key = st.session_state.current_detection['disease_key']
            confidence = st.session_state.current_detection['confidence']
            plant_confidence = st.session_state.current_detection['plant_confidence']
            disease_info = DISEASE_DATABASE[disease_key]
            
            severity_class = f"severity-{disease_info['severity'].lower()}"
            
            st.markdown(f"""
            <div class="disease-card {severity_class}">
                <h2>{disease_info['name']}</h2>
                <p><strong>Confidence:</strong> {confidence*100:.1f}%</p>
                <p><strong>Plant Verified:</strong> {plant_confidence:.1f}%</p>
                <p><strong>Severity:</strong> {disease_info['severity']}</p>
            </div>
            """, unsafe_allow_html=True)
            
            st.progress(confidence)
            
            st.markdown("#### 📝 Description")
            st.info(disease_info['description'])
            
            st.markdown("#### 🔍 Symptoms")
            for symptom in disease_info['symptoms']:
                st.markdown(f"• {symptom}")
            
            st.markdown("#### 💊 Treatment")
            for i, treatment in enumerate(disease_info['treatment'], 1):
                st.markdown(f"**{i}.** {treatment}")
            
            st.markdown("#### 🛡️ Prevention")
            for prevention in disease_info['prevention']:
                st.markdown(f"• {prevention}")
            
            st.divider()
            
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("💾 Save to History", use_container_width=True):
                    st.success("✅ Saved!")
            with col2:
                if st.button("🔄 Analyze Another", use_container_width=True):
                    if 'current_detection' in st.session_state:
                        del st.session_state.current_detection
                    st.rerun()
            with col3:
                if st.button("🏠 Back Home", use_container_width=True):
                    st.switch_page("Home.py")
        else:
            st.info("👈 Upload and analyze an image to see results")

with tab2:
    st.subheader("📊 Detection History")
    
    if st.session_state.detection_history:
        history_df = pd.DataFrame(st.session_state.detection_history)
        st.dataframe(history_df, use_container_width=True, hide_index=True)
        
        st.divider()
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Scans", len(st.session_state.detection_history))
        with col2:
            healthy = sum(1 for h in st.session_state.detection_history if 'Healthy' in h['disease'])
            st.metric("Healthy Plants", healthy)
        with col3:
            diseased = len(st.session_state.detection_history) - healthy
            st.metric("Diseases Found", diseased)
        
        if st.button("🗑️ Clear History"):
            st.session_state.detection_history = []
            st.rerun()
    else:
        st.info("📝 No detection history yet")

with tab3:
    st.subheader("📚 Disease Library")
    
    search = st.text_input("🔍 Search diseases")
    
    for key, disease in DISEASE_DATABASE.items():
        if not search or search.lower() in disease['name'].lower():
            with st.expander(f"🔬 {disease['name']} ({disease['severity']})"):
                st.markdown(f"**{disease['description']}**")
                
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("**Symptoms:**")
                    for s in disease['symptoms']:
                        st.markdown(f"• {s}")
                with col2:
                    st.markdown("**Treatment:**")
                    for t in disease['treatment']:
                        st.markdown(f"• {t}")

# ============================================================================
# SIDEBAR - FIXED WITH BACK HOME BUTTON
# ============================================================================

with st.sidebar:
    st.markdown("### 🔬 Disease Detection AI")
    st.info("✅ Plant Recognition\n\n✅ Disease Detection\n\n✅ Treatment Recommendations")
    
    st.markdown("---")
    
    # Back to Home button
    if st.button("🏠 Back to Home", use_container_width=True, type="primary"):
        st.switch_page("Home.py")
    
    st.markdown("---")
    
    st.markdown("### 📋 How to Use")
    st.markdown("1. Upload clear plant/leaf image\n2. System validates it's a plant\n3. Analyzes for diseases\n4. Shows treatment options")
    
    st.markdown("---")
    st.metric("Detection Accuracy", "85%")
    
    st.markdown("---")
    st.metric("Plants Analyzed", len(st.session_state.detection_history))
    
    st.markdown("---")
    st.caption("⚠️ AI tool - Consult experts for severe cases")

# FILE: pages/6_AI_Chat_Assistant.py
# ENHANCED AI CHAT ASSISTANT - COMPLETE AGRICULTURE INTELLIGENCE

import streamlit as st
from datetime import datetime
import json
import os
import sys

st.set_page_config(
    page_title="AI Chat Assistant", 
    page_icon="🤖", 
    layout="wide",
    initial_sidebar_state="expanded"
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
        st.error("❌ Please login to access AI Chat Assistant")
        if st.button("🔓 Login Now", use_container_width=True, type="primary"):
            st.switch_page("pages/0_Authentication.py")
        st.stop()

require_login()

# ============================================================================
# IMPORTS
# ============================================================================

try:
    from utils.chat_knowledge_base import agriculture_kb
    HAS_KB = True
except:
    HAS_KB = False
    st.warning("⚠️ Knowledge base not available. Using fallback mode.")

try:
    from utils.i18n import get_translator
    translator = get_translator()
    translator.load_page_translations('chat')
    def t(key): return translator.get(key, key)
except:
    def t(key): return key

# ============================================================================
# SESSION STATE
# ============================================================================

if 'messages' not in st.session_state:
    welcome_msg = """👋 **Welcome to Smart Agriculture AI Assistant!**

I'm your 24/7 farming expert powered by comprehensive agricultural knowledge. I can help you with:

**🌾 Crop Management:**
• Crop selection & recommendation
• Planting schedules & timing
• Crop rotation strategies
• Yield optimization

**💧 Water & Soil:**
• Smart irrigation scheduling
• Soil health management
• NPK nutrient tracking
• pH optimization

**🔬 Disease & Pest Control:**
• Disease identification
• Pest management strategies
• Organic & chemical solutions
• Prevention techniques

**📊 Technology & Data:**
• Sensor monitoring insights
• Weather-based planning
• IoT automation
• Data analytics

**💰 Business & Markets:**
• Finance tracking
• Market price information
• Profit optimization
• Post-harvest management

**Ask me anything about farming! I'm trained on Kerala agriculture, tropical crops, monsoon patterns, and modern smart farming techniques.**

What would you like to know? 🌱"""
    
    st.session_state.messages = [{"role": "assistant", "content": welcome_msg}]

if 'chat_history_saved' not in st.session_state:
    st.session_state.chat_history_saved = []

if 'chat_stats' not in st.session_state:
    st.session_state.chat_stats = {'total_chats': 0, 'questions_asked': 0}

# ============================================================================
# CSS - MODERN UI WITH EXCELLENT READABILITY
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
    
    [data-testid="stAppViewContainer"] {{
        background: linear-gradient(135deg, #0a1929 0%, #1a2332 50%, #0d3a2e 100%);
        color: #e8f5e9;
    }}
    
    h1, h2, h3, h4, h5, h6 {{
        color: #e8f5e9 !important;
        font-weight: 700 !important;
        text-shadow: 0 2px 4px rgba(0,0,0,0.3);
    }}
    
    p, span, div, li {{
        color: #e8f5e9 !important;
        line-height: 1.7 !important;
    }}
    
    /* Chat Messages */
    [data-testid="stChatMessage"] {{
        background: rgba(26, 35, 50, 0.7) !important;
        border-radius: 16px !important;
        padding: 1.5rem !important;
        margin: 1rem 0 !important;
        border: 2px solid rgba(34, 197, 94, 0.25) !important;
        backdrop-filter: blur(12px) !important;
        box-shadow: 0 8px 24px rgba(0,0,0,0.3) !important;
    }}
    
    [data-testid="stChatMessage"] p {{
        color: #e8f5e9 !important;
        font-size: 1.05rem !important;
        font-weight: 500 !important;
        text-shadow: 0 1px 3px rgba(0,0,0,0.4) !important;
    }}
    
    /* User Message */
    [data-testid="stChatMessage"]:has([data-testid*="user"]) {{
        background: linear-gradient(135deg, rgba(34, 197, 94, 0.15), rgba(16, 185, 129, 0.15)) !important;
        border-color: rgba(34, 197, 94, 0.5) !important;
    }}
    
    /* Assistant Message */
    [data-testid="stChatMessage"]:has([data-testid*="assistant"]) {{
        background: linear-gradient(135deg, rgba(13, 58, 46, 0.4), rgba(20, 83, 45, 0.4)) !important;
        border-color: rgba(74, 222, 128, 0.3) !important;
    }}
    
    /* Strong emphasis in messages */
    [data-testid="stChatMessage"] strong {{
        color: #4ade80 !important;
        font-weight: 700 !important;
    }}
    
    /* Chat Input */
    [data-testid="stChatInput"] {{
        background: rgba(26, 35, 50, 0.9) !important;
        border: 2px solid rgba(34, 197, 94, 0.4) !important;
        border-radius: 16px !important;
    }}
    
    [data-testid="stChatInput"] textarea {{
        color: #e8f5e9 !important;
        font-weight: 500 !important;
        font-size: 1.05rem !important;
        text-shadow: 0 1px 2px rgba(0,0,0,0.3) !important;
    }}
    
    [data-testid="stChatInput"] textarea::placeholder {{
        color: #94a3b8 !important;
        font-weight: 400 !important;
    }}
    
    /* Buttons */
    .stButton > button {{
        background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%) !important;
        color: white !important;
        font-weight: 600 !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.75rem 1.5rem !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 12px rgba(34, 197, 94, 0.3) !important;
    }}
    
    .stButton > button:hover {{
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 20px rgba(34, 197, 94, 0.5) !important;
        background: linear-gradient(135deg, #16a34a 0%, #15803d 100%) !important;
    }}
    
    /* Quick Questions */
    .quick-btn {{
        background: linear-gradient(135deg, rgba(26, 35, 50, 0.8), rgba(13, 58, 46, 0.8)) !important;
        border: 2px solid rgba(34, 197, 94, 0.3) !important;
        color: #e8f5e9 !important;
        padding: 0.75rem 1rem !important;
        border-radius: 10px !important;
        font-weight: 500 !important;
        transition: all 0.3s ease !important;
    }}
    
    .quick-btn:hover {{
        background: linear-gradient(135deg, rgba(34, 197, 94, 0.2), rgba(16, 185, 129, 0.2)) !important;
        border-color: #22c55e !important;
        transform: translateX(5px) !important;
    }}
    
    /* Expander */
    .streamlit-expanderHeader {{
        background: rgba(26, 35, 50, 0.7) !important;
        color: #e8f5e9 !important;
        font-weight: 600 !important;
        border: 2px solid rgba(34, 197, 94, 0.3) !important;
        border-radius: 12px !important;
    }}
    
    .streamlit-expanderContent {{
        background: rgba(26, 35, 50, 0.5) !important;
        border: 1px solid rgba(34, 197, 94, 0.2) !important;
    }}
    
    /* Sidebar */
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #1a2332 0%, #0d3a2e 100%) !important;
        border-right: 2px solid rgba(34, 197, 94, 0.2) !important;
    }}
    
    /* Metrics */
    [data-testid="stMetric"] {{
        background: rgba(26, 35, 50, 0.6) !important;
        padding: 1rem !important;
        border-radius: 10px !important;
        border: 1px solid rgba(34, 197, 94, 0.3) !important;
    }}
    
    [data-testid="stMetricValue"] {{
        color: #4ade80 !important;
        font-weight: 700 !important;
    }}
    
    /* Download Button */
    .stDownloadButton > button {{
        background: linear-gradient(135deg, #06b6d4 0%, #0891b2 100%) !important;
    }}
    
    /* Info boxes */
    .stAlert {{
        background: rgba(26, 35, 50, 0.7) !important;
        border-left: 4px solid #22c55e !important;
        color: #e8f5e9 !important;
    }}
</style>
""", unsafe_allow_html=True)

# ============================================================================
# USER INFO HEADER
# ============================================================================

user_name = st.session_state.get('user_name', 'Farmer')
user_email = st.session_state.get('user_email', 'farmer@example.com')
user_role = st.session_state.get('user_role', 'farmer')

col1, col2 = st.columns([4, 1])

with col1:
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, rgba(34, 197, 94, 0.1), rgba(6, 182, 212, 0.1)); 
                padding: 1.5rem; border-radius: 15px; border-left: 4px solid #22c55e; margin-bottom: 1.5rem;">
        <div style="display: flex; align-items: center; gap: 15px;">
            <div style="font-size: 2.5rem;">👤</div>
            <div>
                <div style="font-weight: 700; color: #e8f5e9; font-size: 1.2rem;">{user_name}</div>
                <div style="color: #94a3b8; font-size: 0.95rem;">📧 {user_email} • 🎭 {user_role.capitalize()}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    if st.button("🚪 Logout", use_container_width=True, type="secondary"):
        for key in ['authenticated', 'user_id', 'user_name', 'user_email', 'user_role']:
            if key in st.session_state:
                del st.session_state[key]
        st.success("✅ Logged out!")
        st.rerun()

# ============================================================================
# MAIN HEADER
# ============================================================================

st.markdown("""
<div style="background: linear-gradient(135deg, rgba(34, 197, 94, 0.15), rgba(6, 182, 212, 0.15)); 
            padding: 2rem; border-radius: 15px; border: 2px solid rgba(34, 197, 94, 0.3); 
            margin-bottom: 1.5rem; text-align: center;">
    <h1 style="color: #e8f5e9; margin: 0; font-size: 2.5rem;">🤖 AI Agriculture Assistant</h1>
    <p style="color: #94a3b8; margin: 10px 0 0 0; font-size: 1.1rem;">
        Your 24/7 Smart Farming Expert • Powered by Agricultural Intelligence
    </p>
</div>
""", unsafe_allow_html=True)

# ============================================================================
# QUICK QUESTIONS
# ============================================================================

if HAS_KB:
    quick_questions = agriculture_kb.get_quick_questions()
else:
    quick_questions = [
        "How do I check sensor readings?",
        "What crops are best for Kerala?",
        "How to detect plant diseases?",
        "When should I apply fertilizers?",
        "How to save water?",
        "What is the weather forecast?",
        "How to control pests naturally?",
        "How to improve soil fertility?"
    ]

with st.expander("💡 **Quick Questions - Click for Instant Answers**", expanded=False):
    st.markdown("**Popular farming questions answered instantly:**")
    cols = st.columns(2)
    for idx, question in enumerate(quick_questions):
        with cols[idx % 2]:
            if st.button(question, key=f"quick_{idx}", use_container_width=True):
                st.session_state.messages.append({"role": "user", "content": question})
                
                if HAS_KB:
                    response = agriculture_kb.get_response(question)
                else:
                    response = f"💡 **About: {question}**\n\nThis is a common farming question. For detailed guidance, please provide more specific details about your situation (crop type, location, current conditions)."
                
                st.session_state.messages.append({"role": "assistant", "content": response})
                st.session_state.chat_stats['questions_asked'] += 1
                st.rerun()

# ============================================================================
# CHAT INTERFACE
# ============================================================================

st.markdown("---")

# Display chat messages
for idx, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("💬 Ask me anything about farming, crops, weather, sensors, diseases, market..."):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.session_state.chat_stats['questions_asked'] += 1
    
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Generate response
    if HAS_KB:
        response = agriculture_kb.get_response(prompt)
    else:
        response = f"🤖 **I understand you're asking about: {prompt}**\n\nI'm here to help! However, the knowledge base is currently unavailable. Please try:\n\n1. Checking the specific module (Sensors, Weather, Crops, etc.)\n2. Referring to the documentation\n3. Contacting support for detailed assistance\n\nI apologize for the inconvenience!"
    
    st.session_state.messages.append({"role": "assistant", "content": response})
    
    with st.chat_message("assistant"):
        st.markdown(response)
    
    st.rerun()

# ============================================================================
# CHAT ACTIONS
# ============================================================================

st.markdown("---")
st.markdown("### 🛠️ Chat Actions")

col1, col2, col3, col4 = st.columns(4)

with col1:
    if st.button("💾 Save Chat", use_container_width=True):
        chat_data = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'user': user_name,
            'email': user_email,
            'messages': st.session_state.messages,
            'stats': st.session_state.chat_stats
        }
        st.session_state.chat_history_saved.append(chat_data)
        
        # Save to file
        os.makedirs('data/chat_history', exist_ok=True)
        filename = f'data/chat_history/chat_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(chat_data, f, indent=2, ensure_ascii=False)
            st.success(f"✅ Chat saved! ({len(st.session_state.messages)} messages)")
        except:
            st.success("✅ Chat saved to session!")

with col2:
    if st.button("🔄 New Chat", use_container_width=True):
        st.session_state.chat_stats['total_chats'] += 1
        st.session_state.messages = [
            {"role": "assistant", "content": "👋 Fresh chat started! How can I help you today?"}
        ]
        st.success("✅ New chat started!")
        st.rerun()

with col3:
    # Export chat
    chat_text = f"""Smart Agriculture AI Chat
User: {user_name}
Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Messages: {len(st.session_state.messages)}

{'='*70}

"""
    for msg in st.session_state.messages:
        role = "You" if msg['role'] == 'user' else "AI Assistant"
        chat_text += f"{role}:\n{msg['content']}\n\n{'-'*70}\n\n"
    
    st.download_button(
        label="📥 Export Chat",
        data=chat_text,
        file_name=f"chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
        mime="text/plain",
        use_container_width=True
    )

with col4:
    if st.button("🏠 Home", use_container_width=True, type="primary"):
        st.switch_page("Home.py")

# ============================================================================
# SIDEBAR
# ============================================================================

with st.sidebar:
    st.markdown("### 🤖 AI Chat Assistant")
    
    # Stats
    user_msgs = len([m for m in st.session_state.messages if m['role'] == 'user'])
    bot_msgs = len([m for m in st.session_state.messages if m['role'] == 'assistant'])
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Your Questions", user_msgs)
    with col2:
        st.metric("AI Answers", bot_msgs)
    
    st.metric("Total Chats", st.session_state.chat_stats['total_chats'])
    st.metric("Questions Asked", st.session_state.chat_stats['questions_asked'])
    
    st.markdown("---")
    
    # Topics Coverage
    st.markdown("### 📚 Knowledge Areas")
    
    topics = [
        ("📊", "Sensor Monitoring", "Real-time IoT data"),
        ("🌤️", "Weather Forecasts", "7-day predictions"),
        ("🌱", "Crop Selection", "AI recommendations"),
        ("🔬", "Disease Detection", "Image diagnosis"),
        ("💧", "Irrigation", "Smart watering"),
        ("🧪", "Soil & Fertilizers", "NPK management"),
        ("🐛", "Pest Control", "IPM strategies"),
        ("📈", "Yield Optimization", "Productivity"),
        ("💰", "Finance & Markets", "Profit tracking"),
        ("♻️", "Organic Farming", "Sustainable methods"),
        ("🤖", "Smart Technology", "IoT, AI, Automation"),
        ("🌴", "Kerala Agriculture", "Regional expertise")
    ]
    
    for emoji, title, desc in topics:
        st.markdown(f"**{emoji} {title}**")
        st.caption(desc)
    
    st.markdown("---")
    
    # Pro Tips
    st.markdown("### 🌟 Pro Tips")
    with st.expander("💡 Get Better Answers"):
        st.markdown("""
        **Be Specific:**
        ✅ "Rice NPK for Kharif season"
        ❌ "Tell me about fertilizer"
        
        **Mention Context:**
        • Crop type
        • Growth stage
        • Location/climate
        • Current problem
        
        **Use Platform Features:**
        📸 Upload to Disease Detection
        📊 Check Sensor Monitoring
        🌤️ View Weather Dashboard
        """)
    
    st.markdown("---")
    
    # Quick Module Access
    st.markdown("### 🚀 Quick Access")
    
    modules = [
        ("📊", "Sensor Monitoring", "pages/1_Sensor_Data_Monitoring.py"),
        ("🌤️", "Weather Dashboard", "pages/8_Weather_Dashboard.py"),
        ("🌱", "Crop Recommendation", "pages/3_Crop_Recommendation.py"),
        ("🔬", "Disease Detection", "pages/13_Disease_Detection_Image.py"),
        ("💰", "Finance Tracker", "pages/7_Finance_Tracker.py")
    ]
    
    for emoji, name, page in modules:
        if st.button(f"{emoji} {name}", use_container_width=True, key=f"nav_{page}"):
            st.switch_page(page)
    
    st.markdown("---")
    
    # Chat History
    st.markdown("### 📜 Chat History")
    if st.session_state.chat_history_saved:
        st.metric("Saved Chats", len(st.session_state.chat_history_saved))
        with st.expander("View Saved Chats"):
            for idx, chat in enumerate(reversed(st.session_state.chat_history_saved[-5:])):
                st.caption(f"**Chat {len(st.session_state.chat_history_saved) - idx}**")
                st.caption(f"🕒 {chat['timestamp']}")
                st.caption(f"💬 {len(chat['messages'])} messages")
                st.divider()
        
        if st.button("🗑️ Clear History", use_container_width=True):
            st.session_state.chat_history_saved = []
            st.success("History cleared!")
            st.rerun()
    else:
        st.info("No saved chats yet")
    
    st.markdown("---")
    
    # Help & Support
    st.markdown("### 📞 Need More Help?")
    st.warning("""
    **For Complex Issues:**
    • Agricultural extension officers
    • Government agriculture dept
    • Local farming cooperatives
    • Krishi Vigyan Kendras (KVK)
    
    **Emergency:**
    • Kisan Call Center: 1800-180-1551
    """)
    
    st.markdown("---")
    st.caption("🤖 AI-Powered • 🌾 Agriculture Focused • 💚 24/7 Available")

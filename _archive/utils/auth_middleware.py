# utils/auth_middleware.py
import streamlit as st
from utils.auth_enhanced import UserAuthManager

auth = UserAuthManager()

def require_authentication():
    """
    Middleware to require authentication for a page.
    Place this at the top of any page that needs authentication.
    
    Usage in your page:
    ```
    from utils.auth_middleware import require_authentication, log_module_access
    
    require_authentication()
    log_module_access("Analytics", "Viewed Dashboard")
    ```
    """
    if not st.session_state.get('authenticated', False):
        st.error("❌ Authentication Required")
        st.info("Please login to access this module.")
        if st.button("🔓 Go to Login"):
            st.switch_page("pages/0_Authentication.py")
        st.stop()

def log_module_access(module_name, action, details=None):
    """
    Log user activity when accessing a module.
    
    Usage:
    ```
    log_module_access("Analytics", "Viewed Performance Report", {"report_id": 123})
    ```
    """
    if st.session_state.get('authenticated', False):
        auth.log_activity(
            st.session_state.user_id,
            module_name,
            action,
            details
        )

def get_current_user():
    """Get current authenticated user info"""
    if st.session_state.get('authenticated', False):
        return auth.get_user_info(st.session_state.user_id)
    return None

def render_navbar_auth():
    """
    Render navigation bar in sidebar.
    Call this in your Home.py or main page.
    """
    if st.session_state.get('authenticated', False):
        user_info = auth.get_user_info(st.session_state.user_id)
        
        with st.sidebar:
            st.markdown("---")
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"**{user_info['name']}**")
                st.caption(user_info['email'])
            with col2:
                if st.button("🔓", key="logout_btn", help="Logout"):
                    st.session_state.authenticated = False
                    st.session_state.user_id = None
                    st.session_state.user_name = None
                    st.rerun()
            st.markdown("---")

# ============================================================
# INTEGRATION GUIDE FOR EXISTING PAGES
# ============================================================
"""
HOW TO INTEGRATE AUTHENTICATION INTO YOUR EXISTING PAGES:

1. ADD THIS TO YOUR HOME.py (first few lines):
   
   from utils.auth_middleware import require_authentication, render_navbar
   
   # Initialize session state
   if 'authenticated' not in st.session_state:
       st.session_state.authenticated = False
   
   # Redirect to login if not authenticated
   if not st.session_state.get('authenticated', False):
       st.switch_page("auth_pages.py")
   
   # Render navbar
   render_navbar()

2. ADD THIS TO EACH PAGE IN pages/ FOLDER (first few lines):
   
   from utils.auth_middleware import require_authentication, log_module_access
   
   require_authentication()
   log_module_access("Module Name", "Action Description")

3. EXAMPLE FOR YOUR ANALYTICS PAGE:
   
   # pages/5_Insights_Analytics.py
   
   import streamlit as st
   from utils.auth_middleware import require_authentication, log_module_access
   
   st.set_page_config(page_title="Analytics", layout="wide")
   
   require_authentication()  # <- Require login
   log_module_access("Analytics", "Viewed Dashboard")  # <- Log activity
   
   st.title("📊 Insights Analytics")
   # ... rest of your code

4. EXAMPLE FOR CHAT PAGE:
   
   # pages/6_AI_Chat_Assistant.py
   
   import streamlit as st
   from utils.auth_middleware import require_authentication, log_module_access
   
   st.set_page_config(page_title="Chat", layout="wide")
   
   require_authentication()
   
   st.title("💬 AI Chat Assistant")
   
   # Log when user sends message
   user_input = st.chat_input("Ask me anything...")
   if user_input:
       log_module_access("Chat", "Sent message", {"message_length": len(user_input)})
       # ... rest of chat logic

5. FOR PAGES WITH SPECIFIC ACTIONS:
   
   # When user performs specific action, log it
   if st.button("Generate Report"):
       log_module_access("Reports", "Generated Report", {"report_type": "Weekly"})
       # ... generate report

6. UPDATED HOME.py STRUCTURE:

   import streamlit as st
   from utils.auth_middleware import require_authentication, render_navbar
   from utils.auth_enhanced import UserAuthManager
   
   st.set_page_config(page_title="Smart Agriculture", layout="wide")
   
   # Initialize
   if 'authenticated' not in st.session_state:
       st.session_state.authenticated = False
       st.session_state.user_id = None
   
   # Require authentication
   if not st.session_state.get('authenticated', False):
       st.switch_page("auth_pages.py")
   
   # Render navbar with user info
   render_navbar()
   
   st.title("🌾 Smart Agriculture Assistant")
   
   auth = UserAuthManager()
   user_info = auth.get_user_info(st.session_state.user_id)
   
   st.markdown(f"# 👋 Welcome, {user_info['name']}!")
   st.markdown("---")
   
   # Your existing dashboard content
   col1, col2, col3, col4 = st.columns(4)
   with col1:
       st.metric("Active Crops", "5")
   with col2:
       st.metric("Alerts", "2")
   with col3:
       st.metric("Sensors", "12")
   with col4:
       st.metric("Tasks", "3")

7. MODULE NAMES TO USE IN log_module_access():
   
   - "Analytics" - for analytics/insights
   - "Crops" - for crop management
   - "Weather" - for weather forecasting
   - "Predictions" - for AI predictions
   - "Chat" - for AI chat
   - "Reports" - for report generation
   - "Sensor" - for sensor data
   - "Recommendations" - for recommendations
   - "Maps" - for farm maps
   - "Marketplace" - for marketplace
   - "Community" - for community forum
   - "Learning" - for courses/tutorials

8. FILES TO CREATE/MODIFY:

   CREATE:
   - pages/User_Dashboard.py (provided in artifact)
   - pages/Feedback_System.py (provided in artifact)
   - auth_pages.py (provided in artifact)
   - utils/auth_enhanced.py (provided in artifact)
   
   MODIFY:
   - Home.py - Add authentication redirect at top
   - All pages in pages/ - Add require_authentication() at top

9. UPDATE requirements.txt:
   # No new packages needed - uses sqlite3 (built-in)

10. TESTING:
    1. Run Home.py
    2. You should be redirected to auth_pages.py
    3. Create account
    4. Login
    5. Access pages
    6. Check User Dashboard -> Activity History
    7. Submit feedback from Feedback System page
"""

# auth_pages.py - Main authentication interface
import streamlit as st
from utils.auth_enhanced import UserAuthManager
import json

# Initialize auth manager
auth = UserAuthManager()

def set_authenticated_state(user_id, email, name):
    """Set user authentication state"""
    st.session_state.authenticated = True
    st.session_state.user_id = user_id
    st.session_state.user_email = email
    st.session_state.user_name = name

def show_login_page():
    """Display login page"""
    st.set_page_config(page_title="Login - Smart Agriculture", layout="centered")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.image("assets/logo.png", width=100)
        st.title("🌾 Smart Agriculture")
        st.markdown("### Login to Your Account")
        
        with st.form("login_form"):
            email = st.text_input("📧 Email", key="login_email")
            password = st.text_input("🔐 Password", type="password", key="login_password")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                submit = st.form_submit_button("🔓 Login", use_container_width=True)
            with col2:
                st.markdown("")
            with col3:
                st.markdown("")
            
            if submit:
                if not email or not password:
                    st.error("❌ Please enter both email and password")
                else:
                    success, user_id, message = auth.login_user(email, password)
                    if success:
                        user_info = auth.get_user_info(user_id)
                        set_authenticated_state(user_id, email, user_info['name'])
                        st.success(f"✅ Welcome back, {user_info['name']}!")
                        st.rerun()
                    else:
                        st.error(f"❌ {message}")
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("📝 New User? Register", use_container_width=True):
                st.session_state.page = "register"
                st.rerun()
        with col2:
            if st.button("🔑 Forgot Password?", use_container_width=True):
                st.session_state.page = "forgot_password"
                st.rerun()

def show_register_page():
    """Display registration page"""
    st.set_page_config(page_title="Register - Smart Agriculture", layout="centered")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.image("assets/logo.png", width=100)
        st.title("🌾 Smart Agriculture")
        st.markdown("### Create Your Account")
        
        with st.form("register_form"):
            name = st.text_input("👤 Full Name", key="reg_name")
            email = st.text_input("📧 Email", key="reg_email")
            password = st.text_input("🔐 Password", type="password", key="reg_password")
            confirm_password = st.text_input("🔐 Confirm Password", type="password", key="reg_confirm")
            
            st.info("**Password Requirements:**\n" +
                   "• At least 8 characters\n" +
                   "• 1 uppercase letter\n" +
                   "• 1 lowercase letter\n" +
                   "• 1 digit\n" +
                   "• 1 special character (!@#$%^&*)")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                submit = st.form_submit_button("✅ Register", use_container_width=True)
            with col2:
                st.markdown("")
            with col3:
                st.markdown("")
            
            if submit:
                if not name or not email:
                    st.error("❌ Please fill in all fields")
                else:
                    success, message = auth.register_user(email, password, confirm_password, name)
                    if success:
                        st.success(f"✅ {message}")
                        st.info("Please login with your credentials")
                        if st.button("🔓 Go to Login"):
                            st.session_state.page = "login"
                            st.rerun()
                    else:
                        st.error(f"❌ {message}")
        
        st.markdown("---")
        if st.button("← Back to Login", use_container_width=True):
            st.session_state.page = "login"
            st.rerun()

def show_forgot_password_page():
    """Display forgot password page"""
    st.set_page_config(page_title="Reset Password - Smart Agriculture", layout="centered")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.image("assets/logo.png", width=100)
        st.title("🌾 Smart Agriculture")
        st.markdown("### Reset Your Password")
        
        st.info("**Note:** In a production system, a reset link would be sent to your email.")
        
        email = st.text_input("📧 Enter Your Email", key="reset_email")
        
        if st.button("📧 Send Reset Link", use_container_width=True):
            if not email:
                st.error("❌ Please enter your email")
            else:
                success, token = auth.generate_password_reset_token(email)
                if success:
                    st.success("✅ Reset token generated!")
                    st.code(token, language="text")
                    st.info("**In production:** This token would be sent via email")
                else:
                    st.error(f"❌ {token}")
        
        st.markdown("---")
        if st.button("← Back to Login", use_container_width=True):
            st.session_state.page = "login"
            st.rerun()

def show_auth_redirect():
    """Show authentication redirect page"""
    st.set_page_config(page_title="Authentication Required", layout="centered")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.image("assets/logo.png", width=100)
        st.title("🌾 Smart Agriculture Assistant")
        st.markdown("### Welcome!")
        st.markdown("This application requires authentication to use.")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔓 Login", use_container_width=True):
                st.session_state.page = "login"
                st.rerun()
        with col2:
            if st.button("📝 Register", use_container_width=True):
                st.session_state.page = "register"
                st.rerun()

def main():
    """Main authentication flow"""
    # Initialize session state
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'page' not in st.session_state:
        st.session_state.page = "login"
    
    # Check authentication
    if not st.session_state.authenticated:
        if st.session_state.page == "register":
            show_register_page()
        elif st.session_state.page == "forgot_password":
            show_forgot_password_page()
        else:
            show_login_page()
    else:
        st.warning("You are already authenticated. Navigate using the sidebar.")

if __name__ == "__main__":
    main()
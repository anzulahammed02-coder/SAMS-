# pages/0_Authentication.py
import streamlit as st
from utils.auth_enhanced import UserAuthManager
import time

st.set_page_config(
    page_title="Authentication - Smart Agriculture",
    page_icon="🌾",
    layout="centered"
)

# Modern CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800;900&family=Playfair+Display:wght@700;800;900&display=swap');
    
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f4c3a 100%);
        font-family: 'Poppins', sans-serif;
    }
    
    /* the card style is applied to the real forms (an HTML wrapper cannot contain Streamlit widgets) */
    div[data-testid="stForm"] {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.9) 0%, rgba(15, 76, 58, 0.9) 100%);
        padding: 30px 30px;
        border-radius: 20px;
        border: 2px solid rgba(34, 197, 94, 0.3);
        backdrop-filter: blur(10px);
        box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
        margin-top: 10px;
    }
    
    .auth-title {
        font-family: 'Playfair Display', serif;
        font-size: 2rem;
        font-weight: 900;
        color: #f0fdf4;
        text-align: center;
        margin-bottom: 10px;
    }
    
    .auth-subtitle {
        text-align: center;
        color: #cbd5e1;
        margin-bottom: 30px;
        font-size: 0.95rem;
    }
    
    .form-group {
        margin-bottom: 20px;
    }
    
    .form-label {
        display: block;
        color: #f0fdf4;
        font-weight: 600;
        margin-bottom: 8px;
        font-size: 0.9rem;
        text-shadow: 0 1px 2px rgba(0, 0, 0, 0.5);
    }
    
    .form-input {
        width: 100%;
        background: rgba(15, 23, 42, 0.95);
        border: 2px solid rgba(34, 197, 94, 0.5);
        padding: 12px 16px;
        border-radius: 10px;
        color: #f0fdf4 !important;
        font-size: 1rem;
        transition: all 0.3s ease;
    }
    
    .form-input::placeholder {
        color: #94a3b8 !important;
    }
    
    .form-input:focus {
        border-color: rgba(34, 197, 94, 0.8);
        background: rgba(15, 23, 42, 1);
        box-shadow: 0 0 10px rgba(34, 197, 94, 0.2);
    }
    
    .password-requirements {
        background: rgba(34, 197, 94, 0.1);
        border-left: 4px solid #22c55e;
        padding: 15px;
        border-radius: 8px;
        font-size: 0.85rem;
        color: #cbd5e1;
        margin: 20px 0;
    }
    
    .tab-buttons {
        display: flex;
        gap: 10px;
        margin-bottom: 30px;
        justify-content: center;
    }
    
    .tab-button {
        padding: 10px 20px;
        border: 2px solid rgba(34, 197, 94, 0.3);
        background: rgba(30, 41, 59, 0.5);
        color: #cbd5e1;
        border-radius: 10px;
        cursor: pointer;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .tab-button.active {
        background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%);
        color: white;
        border-color: #22c55e;
    }
    
    .tab-button:hover {
        border-color: rgba(34, 197, 94, 0.6);
    }
    
    .divider {
        text-align: center;
        color: #64748b;
        margin: 25px 0;
        position: relative;
    }
    
    .divider::before {
        content: '';
        display: block;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(34, 197, 94, 0.3), transparent);
        position: absolute;
        left: 0;
        right: 0;
        top: 50%;
    }
    
    .divider span {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.9) 0%, rgba(15, 76, 58, 0.9) 100%);
        padding: 0 10px;
        position: relative;
        z-index: 1;
    }
    
    .footer-link {
        text-align: center;
        color: #cbd5e1;
        margin-top: 20px;
        font-size: 0.9rem;
    }
    
    .footer-link a {
        color: #86efac;
        text-decoration: none;
        font-weight: 600;
        cursor: pointer;
    }
    
    .footer-link a:hover {
        text-decoration: underline;
    }
</style>
""", unsafe_allow_html=True)

# Initialize auth manager
auth = UserAuthManager()

# Initialize page state
if 'auth_page' not in st.session_state:
    st.session_state.auth_page = st.session_state.get('page', 'login')

# Create centered container
col1, col2, col3 = st.columns([1, 2, 1])

with col2:
    st.markdown("""
    <div style="text-align: center; margin-top: 40px; margin-bottom: 30px;">
        <div style="font-size: 3rem; margin-bottom: 10px;">🌾</div>
        <div style="font-family: 'Playfair Display', serif; font-size: 1.8rem; font-weight: 900; color: #f0fdf4;">
            Smart Agriculture
        </div>
        <div style="color: #86efac; font-size: 0.9rem; margin-top: 5px;">
            AI-Powered Farming Intelligence
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Tab Selection
    tab1, tab2, tab3 = st.tabs(["🔓 Login", "📝 Register", "🔑 Reset Password"])
    
    # ========== LOGIN TAB ==========
    with tab1:
        
        with st.form("login_form", clear_on_submit=True):
            email = st.text_input(
                "📧 Email Address",
                placeholder="Enter your email",
                key="login_email"
            )
            password = st.text_input(
                "🔐 Password",
                type="password",
                placeholder="Enter your password",
                key="login_password"
            )
            
            col_login1, col_login2 = st.columns(2)
            with col_login1:
                submit_login = st.form_submit_button("🔓 Login", width="stretch")
            with col_login2:
                if st.form_submit_button("🏠 Back to Home", width="stretch"):
                    st.switch_page("Home.py")
            
            if submit_login:
                if not email or not password:
                    st.error("❌ Please enter both email and password")
                else:
                    success, user_id, message = auth.login_user(email, password)
                    if success:
                        user_info = auth.get_user_info(user_id)
                        st.session_state.authenticated = True
                        st.session_state.user_id = user_id
                        st.session_state.user_name = user_info['name']
                        st.session_state.user_email = user_info['email']
                        st.success(f"✅ {message}")
                        time.sleep(1)
                        st.switch_page("Home.py")
                    else:
                        st.error(f"❌ {message}")
        
    
    # ========== REGISTER TAB ==========
    with tab2:
        
        with st.form("register_form", clear_on_submit=True):
            name = st.text_input(
                "👤 Full Name",
                placeholder="Your name",
                key="reg_name"
            )
            email = st.text_input(
                "📧 Email Address",
                placeholder="your@email.com",
                key="reg_email"
            )
            password = st.text_input(
                "🔐 Password",
                type="password",
                placeholder="Create a strong password",
                key="reg_password"
            )
            confirm_password = st.text_input(
                "🔐 Confirm Password",
                type="password",
                placeholder="Confirm your password",
                key="reg_confirm"
            )
            
            st.markdown("""
            <div class="password-requirements">
                <strong>Password Requirements:</strong>
                <ul style="margin: 8px 0 0 0; padding-left: 20px;">
                    <li>At least 8 characters</li>
                    <li>1 uppercase letter (A-Z)</li>
                    <li>1 lowercase letter (a-z)</li>
                    <li>1 digit (0-9)</li>
                    <li>1 special character (!@#$%^&*)</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
            
            col_reg1, col_reg2 = st.columns(2)
            with col_reg1:
                submit_register = st.form_submit_button("✅ Register", width="stretch")
            with col_reg2:
                if st.form_submit_button("🏠 Back to Home", width="stretch"):
                    st.switch_page("Home.py")
            
            if submit_register:
                if not name or not email:
                    st.error("❌ Please fill all required fields")
                else:
                    success, message = auth.register_user(email, password, confirm_password, name)
                    if success:
                        st.success(f"✅ {message}")
                        st.info("📧 You can now login with your credentials!")
                        time.sleep(2)
                    else:
                        st.error(f"❌ {message}")
        
    
    # ========== PASSWORD RESET TAB ==========
    with tab3:
        
        st.markdown("""
        <div style="background: rgba(34, 197, 94, 0.1); padding: 15px; border-radius: 10px; 
                    border-left: 4px solid #22c55e; margin-bottom: 20px; color: #cbd5e1;">
            <strong>Step 1:</strong> enter your email and we will send you a one-time reset code.<br>
            <strong>Step 2:</strong> enter the code from the email together with a new password.
        </div>
        """, unsafe_allow_html=True)

        # ---- Step 1: request a reset code (code is e-mailed, never shown on screen) ----
        with st.form("reset_form", clear_on_submit=False):
            reset_email = st.text_input(
                "📧 Enter Your Email",
                placeholder="your@email.com",
                key="reset_email"
            )

            col_reset1, col_reset2 = st.columns(2)
            with col_reset1:
                submit_reset = st.form_submit_button("📧 Send Reset Code", width="stretch")
            with col_reset2:
                if st.form_submit_button("🏠 Back to Home", width="stretch"):
                    st.switch_page("Home.py")

            if submit_reset:
                if not reset_email:
                    st.error("❌ Please enter your email")
                else:
                    ok, message = auth.request_password_reset(reset_email)
                    if ok:
                        # Same message whether or not the address is registered.
                        st.success(f"✅ {message}")
                    else:
                        st.error(f"❌ {message}")

        # ---- Step 2: redeem the code ----
        st.markdown("#### 🔑 I have a reset code")
        with st.form("reset_redeem_form", clear_on_submit=True):
            redeem_email = st.text_input("📧 Email", placeholder="your@email.com", key="redeem_email")
            redeem_token = st.text_input("🔢 Reset code", type="password",
                                         placeholder="Paste the code from the email", key="redeem_token")
            new_pw = st.text_input("🔐 New password", type="password", key="redeem_new_pw")
            new_pw2 = st.text_input("🔐 Confirm new password", type="password", key="redeem_new_pw2")
            submit_redeem = st.form_submit_button("✅ Reset Password", width="stretch")

            if submit_redeem:
                if not (redeem_email and redeem_token and new_pw):
                    st.error("❌ Please fill in all fields")
                else:
                    ok, message = auth.reset_password(redeem_email, redeem_token, new_pw, new_pw2)
                    if ok:
                        st.success(f"✅ {message}")
                    else:
                        st.error(f"❌ {message}")

    
    # Footer
    st.markdown("""
    <div style="text-align: center; margin-top: 40px; padding-top: 30px; border-top: 1px solid rgba(34, 197, 94, 0.2); color: #64748b;">
        <p>© 2025 Smart Agriculture Assistant | Empowering Farmers with Technology</p>
    </div>
    """, unsafe_allow_html=True)

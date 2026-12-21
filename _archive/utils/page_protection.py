"""
Simple page protection - works with your existing authentication
Just add this at the TOP of each page you want to protect
"""

import streamlit as st

def check_user_login():
    """Check if user is logged in (works with your existing auth system)"""
    # Check your existing session state
    if not st.session_state.get('authenticated', False):
        st.error("❌ Please login first")
        if st.button("🔓 Go to Login"):
            st.switch_page('pages/0_Authentication.py')
        st.stop()
    
    # Add logout button in sidebar
    with st.sidebar:
        st.divider()
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.authenticated = False
            st.session_state.user_id = None
            st.session_state.user_name = None
            st.session_state.user_email = None
            st.success("✅ Logged out!")
            st.rerun()


def check_admin_login():
    """Check if admin is logged in (works with your existing admin auth system)"""
    # Check your existing admin session state
    if not st.session_state.get('admin_logged_in', False):
        st.error("❌ Admin access required. Please login as admin.")
        if st.button("🔓 Go to Admin Login"):
            st.switch_page('pages/0_Authentication.py')
        st.stop()
    
    # Add logout button in sidebar
    with st.sidebar:
        st.divider()
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.admin_logged_in = False
            st.session_state.admin_username = None
            st.success("✅ Admin logged out!")
            st.rerun()

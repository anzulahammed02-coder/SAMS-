"""
templates/base_page.py - secure page scaffold used by pages/18_Algorithm_Benchmarking.py (audit H2).

Replaces the code that was pasted into utils/decorators.py (which could not be
imported).  Differences from that draft, all deliberate:
  * st.set_page_config is called FIRST (Streamlit requires it).
  * Authentication uses utils.auth_guard (DB-verified), not a bare session flag.
  * The role is read from the database (users.role).  The draft read a
    ``user_role`` session key that nothing ever set, so every user was denied.
"""
import streamlit as st

from utils.auth_guard import current_user_id, get_auth_manager, require_login


def create_secure_page(page_title, page_icon="📄", required_role=None,
                       module_name=None, enable_tracking=True):
    st.set_page_config(page_title=page_title, page_icon=page_icon, layout="wide")

    require_login()
    uid = current_user_id()
    mgr = get_auth_manager()

    if required_role:
        role = mgr.get_user_role(uid)
        if role not in required_role:
            st.error(f"🚫 Access denied. This page requires one of these roles: {', '.join(required_role)}.")
            st.stop()

    language = st.session_state.get("language", "en")
    try:
        from colors import get_theme_css
        st.markdown(get_theme_css(theme="dark", language=language), unsafe_allow_html=True)
    except Exception:
        pass

    logger = None
    if enable_tracking and module_name:
        try:
            from utils.activity_logger import ActivityLogger
            logger = ActivityLogger()
            logger.log_activity(uid, "page_view", module_name)
        except Exception:
            logger = None

    translator = None
    try:
        from utils.i18n import get_translator
        translator = get_translator()
    except Exception:
        pass

    info = mgr.get_user_info(uid) or {}
    return {
        "user_id": uid,
        "user_name": info.get("name"),
        "user_role": info.get("role"),
        "language": language,
        "i18n": translator,
        "logger": logger,
    }

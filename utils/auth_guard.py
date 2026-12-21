"""
Shared authentication / authorisation guard (audit fixes C3, C4, C5).

Rules enforced here (and nowhere else writes ``session_state.authenticated``):
  * Only the login page may set ``authenticated = True``.
  * A session counts as logged in only if ``authenticated is True`` AND it has a
    ``user_id`` AND the database says that user exists, is active and not deleted.
  * Admin permission is read from the database (``users.role``) on EVERY run;
    it is never trusted from session state.

Usage in a page (call it right after ``st.set_page_config``):

    from utils.auth_guard import require_login
    require_login()

or, for admin-only pages:

    from utils.auth_guard import require_admin
    admin = require_admin()
"""
import functools

import streamlit as st

from utils.config import db_path

LOGIN_PAGE = "pages/0_Authentication.py"
AUTH_STATE_KEYS = ("authenticated", "user_id", "user_name", "user_email",
                   "admin_logged_in", "admin_username")


@st.cache_resource(show_spinner=False)
def _manager(path: str):
    from utils.auth_enhanced import UserAuthManager
    return UserAuthManager(path)


def get_auth_manager():
    """One UserAuthManager per database file and process (migrations run once)."""
    return _manager(db_path("main"))


def clear_auth_state():
    for key in AUTH_STATE_KEYS:
        if key in st.session_state:
            del st.session_state[key]


def is_logged_in() -> bool:
    ss = st.session_state
    if ss.get("authenticated") is not True:
        return False
    uid = ss.get("user_id")
    if uid is None or isinstance(uid, bool):
        return False
    try:
        active = get_auth_manager().is_user_active(uid)
    except Exception:
        active = False
    if not active:                       # deleted / deactivated / unknown id
        clear_auth_state()
        return False
    return True


def current_user_id():
    return st.session_state.get("user_id")


def require_login():
    """Stop the page with a login prompt unless the visitor is logged in."""
    if is_logged_in():
        return
    st.warning("🔒 Please log in to access this page.")
    if st.button("🔐 Go to Login", key="_guard_goto_login"):
        st.switch_page(LOGIN_PAGE)
    st.stop()


def require_admin():
    """Logged in AND ``role == 'admin'`` in the database. Returns the user's info dict."""
    require_login()
    mgr = get_auth_manager()
    uid = current_user_id()
    if not mgr.is_admin(uid):
        st.error("🚫 Administrator access required. Your account does not have admin permission.")
        if st.button("🏠 Back to Home", key="_guard_admin_home"):
            st.switch_page("Home.py")
        st.stop()
    return mgr.get_user_info(uid)


def logout():
    clear_auth_state()


def require_auth(func):
    """Decorator form of ``require_login`` (never sets any session state)."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        require_login()
        return func(*args, **kwargs)
    return wrapper

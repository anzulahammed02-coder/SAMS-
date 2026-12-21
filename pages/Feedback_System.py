# FILE: pages/9_Feedback_System.py
# ENHANCED FEEDBACK SYSTEM WITH LIVE DATA

import streamlit as st
from utils.security import esc as _esc  # audit M7: escape user text placed into HTML
import pandas as pd
from datetime import datetime, timedelta
import os
import sys

st.set_page_config(
    page_title="Feedback System",
    page_icon="💬",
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
        if st.button("🔓 Login", width="stretch"):
            st.switch_page("pages/0_Authentication.py")
        st.stop()

require_login()

# ============================================================================
# IMPORTS
# ============================================================================

try:
    from utils.database import DatabaseManager
    db = DatabaseManager()
    HAS_DATABASE = True
except Exception:
    HAS_DATABASE = False
    db = None

try:
    from utils.i18n import get_translator
    translator = get_translator()
    translator.load_page_translations('feedback')
    def t(key): return translator.t(key)
except Exception:
    def t(key): return key

# ============================================================================
# DARK MODE CSS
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
    }}
    
    h1, h2, h3, h4, h5, h6, p, span, div, label {{
        color: #e8f5e9 !important;
        text-shadow: 0 1px 3px rgba(0,0,0,0.4);
    }}
    
    .header-section {{
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.9), rgba(118, 75, 162, 0.9));
        padding: 2.5rem;
        border-radius: 20px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 10px 40px rgba(102, 126, 234, 0.3);
        border: 2px solid rgba(255, 255, 255, 0.1);
    }}
    
    .header-title {{
        color: #ffffff !important;
        font-size: 2.5rem;
        font-weight: 800;
        margin-bottom: 0.5rem;
        text-shadow: 0 2px 6px rgba(0,0,0,0.3);
    }}
    
    .header-subtitle {{
        color: #e8f5e9 !important;
        font-size: 1.1rem;
        font-weight: 400;
    }}
    
    .feedback-card {{
        background: rgba(26, 35, 50, 0.8);
        padding: 2rem;
        border-radius: 15px;
        margin: 1rem 0;
        border-left: 4px solid #4ade80;
        box-shadow: 0 8px 25px rgba(0,0,0,0.3);
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    }}
    
    .feedback-card:hover {{
        transform: translateY(-3px);
        box-shadow: 0 12px 35px rgba(74, 222, 128, 0.4);
        border-left-color: #22c55e;
    }}
    
    .status-badge {{
        display: inline-block;
        padding: 6px 15px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }}
    
    .status-submitted {{
        background: linear-gradient(135deg, #3b82f6, #2563eb);
        color: white !important;
    }}
    
    .status-under-review {{
        background: linear-gradient(135deg, #f59e0b, #d97706);
        color: white !important;
    }}
    
    .status-resolved {{
        background: linear-gradient(135deg, #4ade80, #22c55e);
        color: white !important;
    }}
    
    .status-dismissed {{
        background: linear-gradient(135deg, #ef4444, #dc2626);
        color: white !important;
    }}
    
    .stats-card {{
        background: rgba(26, 35, 50, 0.8);
        padding: 1.5rem;
        border-radius: 15px;
        text-align: center;
        border: 2px solid rgba(74, 222, 128, 0.3);
        box-shadow: 0 8px 25px rgba(0,0,0,0.3);
        transition: all 0.3s ease;
    }}
    
    .stats-card:hover {{
        transform: translateY(-5px);
        border-color: #4ade80;
    }}
    
    .stat-value {{
        font-size: 2.5rem;
        font-weight: 700;
        color: #4ade80 !important;
        margin: 0.5rem 0;
    }}
    
    .stat-label {{
        color: #94a3b8 !important;
        font-size: 0.95rem;
    }}
    
    .stButton > button {{
        background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%) !important;
        color: white !important;
        font-weight: 600 !important;
        border: none !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 12px rgba(34, 197, 94, 0.3) !important;
    }}
    
    .stButton > button:hover {{
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 20px rgba(34, 197, 94, 0.5) !important;
    }}
    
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
    }}
    
    .stTabs [aria-selected="true"] {{
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.9), rgba(118, 75, 162, 0.9));
        color: #ffffff !important;
        border-color: #667eea;
    }}
    
    [data-testid="stMetricValue"] {{
        color: #4ade80 !important;
        font-weight: 700 !important;
    }}
</style>
""", unsafe_allow_html=True)

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def submit_feedback(user_id, feedback_type, module_name, subject, description, rating, anonymous, allow_contact):
    """Submit feedback to database"""
    if HAS_DATABASE and db:
        try:
            conn = db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO user_feedback 
                (user_id, feedback_type, module_name, subject, description, rating, 
                 anonymous, allow_contact, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'submitted', CURRENT_TIMESTAMP)
            ''', (user_id, feedback_type, module_name, subject, description, rating, 
                  anonymous, allow_contact))
            
            conn.commit()
            feedback_id = cursor.lastrowid
            conn.close()
            
            return True, feedback_id, "Feedback submitted successfully!"
        except Exception as e:
            return False, None, f"Error: {e}"
    else:
        # Fallback - save to session state
        if 'all_feedback' not in st.session_state:
            st.session_state.all_feedback = []
        
        feedback = {
            'feedback_id': len(st.session_state.all_feedback) + 1,
            'user_id': user_id,
            'feedback_type': feedback_type,
            'module_name': module_name,
            'subject': subject,
            'description': description,
            'rating': rating,
            'anonymous': anonymous,
            'allow_contact': allow_contact,
            'status': 'submitted',
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        st.session_state.all_feedback.append(feedback)
        return True, feedback['feedback_id'], "Feedback submitted successfully!"

def get_user_feedback(user_id):
    """Get user's feedback history"""
    if HAS_DATABASE and db:
        try:
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT feedback_id, feedback_type, module_name, subject, description,
                       rating, status, created_at
                FROM user_feedback
                WHERE user_id = ?
                ORDER BY created_at DESC
            ''', (user_id,))
            feedbacks = [dict(row) for row in cursor.fetchall()]
            conn.close()
            return feedbacks
        except Exception:
            pass
    
    # Fallback
    if 'all_feedback' in st.session_state:
        return [f for f in st.session_state.all_feedback if f['user_id'] == user_id]
    
    return []

def get_all_feedback():
    """Get all feedback (admin)"""
    if HAS_DATABASE and db:
        try:
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT f.feedback_id, f.user_id, f.feedback_type, f.module_name,
                       f.subject, f.description, f.rating, f.status, f.created_at,
                       f.allow_contact, u.username, u.email
                FROM user_feedback f
                LEFT JOIN users u ON f.user_id = u.user_id
                ORDER BY f.created_at DESC
            ''')
            feedbacks = [dict(row) for row in cursor.fetchall()]
            conn.close()
            return feedbacks
        except Exception:
            pass
    
    # Fallback
    return st.session_state.get('all_feedback', [])

def get_feedback_stats():
    """Get feedback statistics"""
    feedbacks = get_all_feedback()
    
    if not feedbacks:
        return {
            'total': 0,
            'submitted': 0,
            'under_review': 0,
            'resolved': 0,
            'dismissed': 0,
            'avg_rating': 0
        }
    
    total = len(feedbacks)
    submitted = len([f for f in feedbacks if f['status'] == 'submitted'])
    under_review = len([f for f in feedbacks if f['status'] == 'under review'])
    resolved = len([f for f in feedbacks if f['status'] == 'resolved'])
    dismissed = len([f for f in feedbacks if f['status'] == 'dismissed'])
    
    ratings = [f['rating'] for f in feedbacks if f.get('rating')]
    avg_rating = sum(ratings) / len(ratings) if ratings else 0
    
    return {
        'total': total,
        'submitted': submitted,
        'under_review': under_review,
        'resolved': resolved,
        'dismissed': dismissed,
        'avg_rating': round(avg_rating, 1)
    }

def update_feedback_status(feedback_id, new_status):
    """Update feedback status"""
    if HAS_DATABASE and db:
        try:
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE user_feedback
                SET status = ?, updated_at = CURRENT_TIMESTAMP
                WHERE feedback_id = ?
            ''', (new_status, feedback_id))
            conn.commit()
            conn.close()
            return True
        except Exception:
            return False
    else:
        # Fallback
        if 'all_feedback' in st.session_state:
            for fb in st.session_state.all_feedback:
                if fb['feedback_id'] == feedback_id:
                    fb['status'] = new_status
                    return True
        return False

# ============================================================================
# USER INFO HEADER
# ============================================================================

user_name = st.session_state.get('user_name', 'User')
user_email = st.session_state.get('user_email', 'user@example.com')
user_role = st.session_state.get('user_role', 'farmer')
user_id = st.session_state.get('user_id', 1)

col1, col2 = st.columns([4, 1])

with col1:
    st.markdown(f"""
    <div style="background: rgba(26, 35, 50, 0.8); padding: 1.5rem; border-radius: 15px; 
                border-left: 4px solid #4ade80; margin-bottom: 1.5rem; backdrop-filter: blur(10px);">
        <div style="display: flex; align-items: center; gap: 15px;">
            <div style="font-size: 2rem;">👤</div>
            <div>
                <div style="font-weight: 700; color: #4ade80; font-size: 1.1rem;">{_esc(user_name)}</div>
                <div style="color: #94a3b8; font-size: 0.9rem;">📧 {_esc(user_email)} • 🎭 {user_role.capitalize()}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    if st.button("🚪 Logout", width="stretch"):
        for key in ['authenticated', 'user_id', 'user_name', 'user_email']:
            if key in st.session_state:
                del st.session_state[key]
        st.success("✅ Logged out!")
        st.rerun()

# ============================================================================
# MAIN HEADER
# ============================================================================

st.markdown("""
<div class="header-section">
    <div class="header-title">💬 Feedback & Support System</div>
    <div class="header-subtitle">Help us improve Smart Agriculture Platform</div>
</div>
""", unsafe_allow_html=True)

# ============================================================================
# ADMIN PANEL CHECK
# ============================================================================

is_admin = user_role in ['admin', 'superadmin']

if is_admin:
    # ADMIN VIEW
    st.markdown("## 👨‍💼 Admin Feedback Management Dashboard")
    
    # Statistics
    stats = get_feedback_stats()
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.markdown(f"""
        <div class="stats-card">
            <div class="stat-label">Total Feedback</div>
            <div class="stat-value">{stats['total']}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="stats-card">
            <div class="stat-label">New Submissions</div>
            <div class="stat-value">{stats['submitted']}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="stats-card">
            <div class="stat-label">Under Review</div>
            <div class="stat-value">{stats['under_review']}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="stats-card">
            <div class="stat-label">Resolved</div>
            <div class="stat-value">{stats['resolved']}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col5:
        st.markdown(f"""
        <div class="stats-card">
            <div class="stat-label">Avg Rating</div>
            <div class="stat-value">⭐{stats['avg_rating']}</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        status_filter = st.selectbox(
            "Filter by Status",
            ["All", "submitted", "under review", "resolved", "dismissed"]
        )
    
    with col2:
        type_filter = st.selectbox(
            "Filter by Type",
            ["All", "General Feedback", "Bug Report", "Feature Request", 
             "Improvement Suggestion", "User Experience Issue", "Crop Recommendation"]
        )
    
    with col3:
        module_filter = st.selectbox(
            "Filter by Module",
            ["All", "Sensor Monitoring", "Weather Dashboard", "Crop Recommendation", 
             "Disease Detection", "Chat Assistant", "Finance Tracker", "Analytics", "General/Other"]
        )
    
    st.markdown("---")
    
    # Get all feedback
    all_feedback = get_all_feedback()
    
    # Apply filters
    filtered = all_feedback
    if status_filter != "All":
        filtered = [f for f in filtered if f['status'] == status_filter]
    if type_filter != "All":
        filtered = [f for f in filtered if f['feedback_type'] == type_filter]
    if module_filter != "All":
        filtered = [f for f in filtered if f['module_name'] == module_filter]
    
    st.markdown(f"### 📋 Showing {len(filtered)} Feedback Submissions")
    
    # Display feedback
    if not filtered:
        st.info("No feedback found with selected filters")
    else:
        for fb in filtered:
            status_class = f"status-{fb['status'].replace(' ', '-')}"
            
            with st.expander(f"📝 {fb['subject']} - {fb['feedback_type']}", expanded=False):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.markdown(f"**Feedback ID:** {fb['feedback_id']}")
                    st.markdown(f"**User:** {fb.get('username', 'Unknown')} ({fb.get('email', 'N/A')})")
                    st.markdown(f"**Type:** {fb['feedback_type']}")
                    st.markdown(f"**Module:** {fb['module_name']}")
                    st.markdown(f"**Rating:** {'⭐' * (fb['rating'] or 0)}")
                    st.markdown(f"**Can Contact:** {'✅ Yes' if fb.get('allow_contact') else '❌ No'}")
                    
                    st.markdown("---")
                    st.markdown(f"**Description:**\n\n{fb['description']}")
                    
                    st.caption(f"📅 Submitted: {fb['created_at']}")
                
                with col2:
                    st.markdown(f"""
                    <div class="status-badge {status_class}">
                        {fb['status'].upper()}
                    </div>
                    """, unsafe_allow_html=True)
                    
                    st.markdown("---")
                    st.markdown("**Update Status**")
                    
                    new_status = st.selectbox(
                        "Change Status",
                        ["submitted", "under review", "resolved", "dismissed"],
                        index=["submitted", "under review", "resolved", "dismissed"].index(fb['status']),
                        key=f"status_select_{fb['feedback_id']}"
                    )
                    
                    if new_status != fb['status']:
                        if st.button("💾 Update", key=f"update_btn_{fb['feedback_id']}", width="stretch"):
                            if update_feedback_status(fb['feedback_id'], new_status):
                                st.success("✅ Status updated!")
                                st.rerun()
                            else:
                                st.error("❌ Failed to update")

else:
    # USER VIEW
    tab1, tab2 = st.tabs(["📝 Submit Feedback", "📋 My Feedback"])
    
    # ========================================================================
    # TAB 1: SUBMIT FEEDBACK
    # ========================================================================
    with tab1:
        st.markdown("## 📝 Submit Feedback")
        st.markdown("Your feedback helps us improve the platform. Share your thoughts, report bugs, or suggest new features!")
        
        with st.form("feedback_form", clear_on_submit=False):
            col1, col2 = st.columns(2)
            
            with col1:
                feedback_type = st.selectbox(
                    "📋 Feedback Type *",
                    [
                        "General Feedback",
                        "Bug Report",
                        "Feature Request",
                        "Improvement Suggestion",
                        "User Experience Issue",
                        "Crop Recommendation"
                    ]
                )
            
            with col2:
                module_name = st.selectbox(
                    "🎯 Related Module *",
                    [
                        "Sensor Monitoring",
                        "Weather Dashboard",
                        "Crop Recommendation",
                        "Disease Detection",
                        "Chat Assistant",
                        "Finance Tracker",
                        "Analytics",
                        "Task Scheduler",
                        "Reports",
                        "General/Other"
                    ]
                )
            
            subject = st.text_input(
                "📌 Subject *",
                max_chars=100,
                placeholder="Brief summary of your feedback"
            )
            
            description = st.text_area(
                "📝 Description *",
                placeholder="Describe your feedback in detail. For bug reports, include steps to reproduce...",
                height=200
            )
            
            col1, col2 = st.columns(2)
            
            with col1:
                rating = st.slider(
                    "⭐ Rate your experience with this module",
                    min_value=1,
                    max_value=5,
                    value=3,
                    help="1 = Very Poor, 5 = Excellent"
                )
            
            with col2:
                st.markdown("")
                st.markdown("")
                screenshot = st.file_uploader(
                    "📸 Upload Screenshot (Optional)",
                    type=["png", "jpg", "jpeg"],
                    help="Attach a screenshot to help explain the issue"
                )
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                anonymous = st.checkbox(
                    "🔒 Submit Anonymously",
                    help="Your name won't be visible (admin can still see)"
                )
            
            with col2:
                allow_contact = st.checkbox(
                    "✉️ Allow Follow-up Contact",
                    value=True,
                    help="Admin can contact you about this feedback"
                )
            
            st.markdown("---")
            
            col1, col2 = st.columns(2)
            
            with col1:
                submitted = st.form_submit_button("✅ Submit Feedback", width="stretch", type="primary")
            
            with col2:
                clear = st.form_submit_button("🔄 Clear Form", width="stretch")
            
            if submitted:
                if not subject or not description:
                    st.error("❌ Subject and Description are required!")
                elif len(description) < 20:
                    st.error("❌ Please provide a more detailed description (min 20 characters)")
                else:
                    success, feedback_id, message = submit_feedback(
                        user_id=user_id,
                        feedback_type=feedback_type,
                        module_name=module_name,
                        subject=subject,
                        description=description,
                        rating=rating,
                        anonymous=anonymous,
                        allow_contact=allow_contact
                    )
                    
                    if success:
                        st.success(f"✅ {message}")
                        st.info(f"**Feedback ID:** {feedback_id}\n\nThank you for your feedback! We'll review it shortly.")
                        st.balloons()
                    else:
                        st.error(f"❌ {message}")
            
            if clear:
                st.rerun()
    
    # ========================================================================
    # TAB 2: MY FEEDBACK
    # ========================================================================
    with tab2:
        st.markdown("## 📋 Your Feedback History")
        
        feedbacks = get_user_feedback(user_id)
        
        if not feedbacks:
            st.info("📭 You haven't submitted any feedback yet. Use the 'Submit Feedback' tab to share your thoughts!")
        else:
            # Filter options
            col1, col2 = st.columns(2)
            
            with col1:
                status_filter = st.selectbox(
                    "Filter by Status",
                    ["All", "submitted", "under review", "resolved", "dismissed"]
                )
            
            with col2:
                type_filter = st.selectbox(
                    "Filter by Type",
                    ["All"] + list(set([f['feedback_type'] for f in feedbacks]))
                )
            
            # Apply filters
            filtered_feedbacks = feedbacks
            if status_filter != "All":
                filtered_feedbacks = [f for f in filtered_feedbacks if f['status'] == status_filter]
            if type_filter != "All":
                filtered_feedbacks = [f for f in filtered_feedbacks if f['feedback_type'] == type_filter]
            
            st.markdown(f"### Found {len(filtered_feedbacks)} feedback submissions")
            
            if not filtered_feedbacks:
                st.info("No feedback found with selected filters")
            else:
                for fb in filtered_feedbacks:
                    status_class = f"status-{fb['status'].replace(' ', '-')}"
                    
                    st.markdown(f"""
                    <div class="feedback-card">
                        <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 1rem;">
                            <div>
                                <h3 style="margin: 0; color: #4ade80 !important;">{_esc(fb['subject'])}</h3>
                                <p style="color: #94a3b8; margin: 0.5rem 0 0 0;">
                                    📋 {_esc(fb['feedback_type'])} • 🎯 {_esc(fb['module_name'])}
                                </p>
                            </div>
                            <div class="status-badge {status_class}">
                                {fb['status'].upper()}
                            </div>
                        </div>
                        <p style="color: #e8f5e9; margin: 1rem 0;">{_esc(fb['description'])}</p>
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 1rem;">
                            <span style="color: #94a3b8;">⭐ Rating: {fb['rating']}/5</span>
                            <span style="color: #94a3b8;">📅 {fb['created_at']}</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

# Footer
st.markdown("---")
with st.sidebar:
    st.markdown("### 💬 Feedback System")
    st.info(f"📊 Your feedback: {len(get_user_feedback(user_id))}")
    
    st.markdown("---")
    if st.button("🏠 Back to Home", width="stretch", type="primary"):
        st.switch_page("Home.py")
    
    st.markdown("---")
    st.markdown("### 📞 Contact Support")
    st.caption("For urgent issues:\n📧 support@smartagri.com\n📞 1800-XXX-XXXX")

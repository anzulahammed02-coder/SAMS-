# pages/User_Dashboard.py - ENHANCED VERSION WITH TRANSLATIONS
import streamlit as st
from utils.security import esc as _esc  # audit M7: escape user text placed into HTML
from utils.auth_enhanced import UserAuthManager
from utils.i18n import get_translator, t
import pandas as pd
from datetime import datetime, timedelta
import json
import base64
from PIL import Image
import io

st.set_page_config(
    page_title="User Dashboard",
    page_icon="👤",
    layout="wide"
)

# Load translations
translator = get_translator()
translator.load_page_translations('user_dashboard')

# ============================================================================
# ENHANCED CSS STYLING
# ============================================================================

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap');
    
    * {
        font-family: 'Poppins', sans-serif;
    }
    
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f4c3a 100%);
        color: #f0fdf4;
    }
    
    .profile-card {
        background: rgba(30, 41, 59, 0.8);
        border: 2px solid rgba(34, 197, 94, 0.3);
        border-radius: 20px;
        padding: 30px;
        margin-bottom: 20px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
    }
    
    .stat-box {
        background: linear-gradient(135deg, rgba(34, 197, 94, 0.1) 0%, rgba(6, 182, 212, 0.1) 100%);
        border: 2px solid rgba(34, 197, 94, 0.3);
        border-radius: 15px;
        padding: 20px;
        text-align: center;
        transition: all 0.3s ease;
    }
    
    .stat-box:hover {
        transform: translateY(-5px);
        border-color: rgba(34, 197, 94, 0.6);
        box-shadow: 0 10px 30px rgba(34, 197, 94, 0.2);
    }
    
    .activity-item {
        background: rgba(15, 23, 42, 0.8);
        border-left: 4px solid #22c55e;
        border-radius: 10px;
        padding: 15px;
        margin-bottom: 10px;
        transition: all 0.3s ease;
    }
    
    .activity-item:hover {
        background: rgba(30, 41, 59, 0.9);
        transform: translateX(5px);
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 10px 25px rgba(34, 197, 94, 0.4) !important;
    }
    
    h1, h2, h3 {
        color: #f0fdf4 !important;
    }
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: rgba(30, 41, 59, 0.5);
        border-radius: 10px;
        padding: 10px 20px;
        color: #cbd5e1;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%);
        color: white;
    }
</style>
""", unsafe_allow_html=True)

auth = UserAuthManager()

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def require_login():
    """Redirect if not authenticated"""
    if not st.session_state.get('authenticated', False):
        st.error("❌ Please login first")
        if st.button("🔓 Go to Login"):
            st.switch_page("pages/0_Authentication.py")
        st.stop()

def save_uploaded_image(uploaded_file, user_id):
    """Save uploaded profile image"""
    try:
        # Create directory if not exists
        import os
        profile_dir = "data/profile_images"
        os.makedirs(profile_dir, exist_ok=True)
        
        # Save image
        image = Image.open(uploaded_file)
        # Resize to 300x300
        image = image.resize((300, 300), Image.Resampling.LANCZOS)
        image_path = f"{profile_dir}/user_{user_id}.png"
        image.save(image_path, "PNG")
        
        return True, image_path
    except Exception as e:
        return False, str(e)

def get_profile_image(user_id):
    """Get user profile image path"""
    import os
    profile_dir = "data/profile_images"
    image_path = f"{profile_dir}/user_{user_id}.png"
    
    if os.path.exists(image_path):
        return image_path
    else:
        # Return default avatar
        return None

def log_page_activity(module_name, action, details=None):
    """Log user activity for this page"""
    try:
        if 'user_id' in st.session_state and st.session_state.user_id:
            auth.log_activity(
                st.session_state.user_id,
                module_name=module_name,
                action=action,
                action_details=details
            )
    except Exception:
        pass

# ============================================================================
# PROFILE SECTION
# ============================================================================

def show_profile_section():
    """Display enhanced user profile section"""
    st.markdown(f"## 👤 {t('my_profile')}")
    
    user_info = auth.get_user_info(st.session_state.user_id)
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        # Profile Image
        profile_image = get_profile_image(st.session_state.user_id)
        
        if profile_image:
            st.image(profile_image, width=200)
        else:
            # Default avatar with initials
            initials = ''.join([name[0].upper() for name in user_info['name'].split()[:2]])
            st.markdown(f"""
            <div style='
                width: 200px;
                height: 200px;
                background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%);
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 4rem;
                font-weight: bold;
                color: white;
                border: 4px solid rgba(34, 197, 94, 0.3);
            '>{initials}</div>
            """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Upload new profile picture
        uploaded_file = st.file_uploader(
            t('change_profile_picture'),
            type=['png', 'jpg', 'jpeg'],
            key="profile_upload"
        )
        
        if uploaded_file:
            if st.button(f"💾 {t('upload')}", key="upload_btn"):
                success, result = save_uploaded_image(uploaded_file, st.session_state.user_id)
                if success:
                    st.success(f"✅ {t('profile_picture_updated')}")
                    log_page_activity("User Dashboard", "Profile picture updated")
                    st.rerun()
                else:
                    st.error(f"❌ {t('error')}: {result}")
    
    with col2:
        st.markdown(f"""
        <div class='profile-card'>
            <h3 style='color: #22c55e; margin-bottom: 20px;'>{t('profile_information')}</h3>
            <div style='margin-bottom: 15px;'>
                <strong style='color: #86efac;'>📛 {t('full_name')}:</strong>
                <p style='font-size: 1.2rem; margin: 5px 0;'>{_esc(user_info['name'])}</p>
            </div>
            <div style='margin-bottom: 15px;'>
                <strong style='color: #86efac;'>📧 {t('email_address')}:</strong>
                <p style='font-size: 1.1rem; margin: 5px 0;'>{user_info['email']}</p>
            </div>
            <div style='margin-bottom: 15px;'>
                <strong style='color: #86efac;'>🎭 {t('role')}:</strong>
                <p style='font-size: 1.1rem; margin: 5px 0; text-transform: capitalize;'>{user_info.get('role', 'farmer')}</p>
            </div>
            <div style='margin-bottom: 15px;'>
                <strong style='color: #86efac;'>📅 {t('member_since')}:</strong>
                <p style='font-size: 1.1rem; margin: 5px 0;'>{user_info['created_at'].split()[0]}</p>
            </div>
            <div style='margin-bottom: 15px;'>
                <strong style='color: #86efac;'>🕐 {t('last_login')}:</strong>
                <p style='font-size: 1.1rem; margin: 5px 0;'>{user_info['last_login'] or t('first_login')}</p>
            </div>
            <div style='margin-bottom: 15px;'>
                <strong style='color: #86efac;'>🌍 {t('language')}:</strong>
                <p style='font-size: 1.1rem; margin: 5px 0; text-transform: uppercase;'>{user_info['language_preference']}</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.divider()

# ============================================================================
# PROFILE MANAGEMENT
# ============================================================================

def show_profile_management():
    """Show enhanced profile settings"""
    st.markdown(f"### ⚙️ {t('profile_settings')}")
    
    tab1, tab2, tab3, tab4 = st.tabs([
        f"✏️ {t('edit_profile')}", 
        f"🔒 {t('change_password')}", 
        f"🌍 {t('language_preference')}", 
        f"🗑️ {t('delete_account')}"
    ])
    
    with tab1:
        st.markdown(f"#### {t('update_profile_info')}")
        user_info = auth.get_user_info(st.session_state.user_id)
        
        with st.form("update_profile"):
            new_name = st.text_input(t('full_name'), value=user_info['name'])
            new_email = st.text_input(t('email'), value=user_info['email'], disabled=True)
            st.caption(f"📧 {t('email_cannot_change')}")
            
            if st.form_submit_button(f"💾 {t('save_changes')}", width="stretch"):
                if new_name != user_info['name']:
                    success, message = auth.update_user_profile(
                        st.session_state.user_id, 
                        name=new_name
                    )
                    if success:
                        st.success(f"✅ {t('profile_updated')}")
                        st.session_state.user_name = new_name
                        log_page_activity("User Dashboard", "Profile updated", f"Name changed to {new_name}")
                        st.rerun()
                    else:
                        st.error(f"❌ {message}")
    
    with tab2:
        st.markdown(f"#### {t('change_password')}")
        st.info(f"💡 {t('password_requirement')}")
        
        with st.form("change_password"):
            old_pwd = st.text_input(t('current_password'), type="password")
            new_pwd = st.text_input(t('new_password'), type="password")
            confirm_pwd = st.text_input(t('confirm_new_password'), type="password")
            
            if st.form_submit_button(f"🔄 {t('change_password')}", width="stretch"):
                if not old_pwd or not new_pwd:
                    st.error(f"❌ {t('all_fields_required')}")
                elif new_pwd != confirm_pwd:
                    st.error(f"❌ {t('passwords_not_match')}")
                else:
                    success, message = auth.change_password(
                        st.session_state.user_id, old_pwd, new_pwd, confirm_pwd
                    )
                    if success:
                        st.success(f"✅ {t('password_changed')}")
                        log_page_activity("User Dashboard", "Password changed")
                    else:
                        st.error(f"❌ {message}")
    
    with tab3:
        st.markdown(f"#### {t('language_preference')}")
        user_info = auth.get_user_info(st.session_state.user_id)
        
        # All 5 languages
        languages = {
            "English": "en",
            "العربية (Arabic)": "ar",
            "हिंदी (Hindi)": "hi",
            "தமிழ் (Tamil)": "ta",
            "മലയാളം (Malayalam)": "ml"
        }
        
        current_lang_name = [k for k, v in languages.items() if v == user_info['language_preference']][0]
        
        lang = st.selectbox(
            t('select_language'),
            list(languages.keys()),
            index=list(languages.keys()).index(current_lang_name)
        )
        
        if st.button(f"💾 {t('save_language')}", width="stretch"):
            lang_code = languages[lang]
            success, message = auth.update_user_profile(
                st.session_state.user_id, 
                language_preference=lang_code
            )
            if success:
                st.success(f"✅ {t('language_updated')} {lang}")
                st.session_state.language = lang_code
                log_page_activity("User Dashboard", "Language changed", f"Language set to {lang}")
                st.rerun()
            else:
                st.error(f"❌ {message}")
    
    with tab4:
        st.markdown(f"#### ⚠️ {t('delete_account_warning')}")
        
        st.error(f"""
        **{t('warning_irreversible')}**
        
        {t('deleting_will')}
        - ❌ {t('delete_point_1')}
        - ❌ {t('delete_point_2')}
        - ❌ {t('delete_point_3')}
        - ❌ {t('delete_point_4')}
        """)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        confirm = st.checkbox(f"✅ {t('understand_permanent')}")
        
        if confirm:
            final_confirm = st.text_input(
                t('type_delete'),
                key="delete_confirm"
            )
            
            if final_confirm == "DELETE":
                if st.button(f"🗑️ {t('permanently_delete')}", key="delete_account_btn"):
                    with st.spinner(f"{t('deleting_account')}"):
                        success, message = auth.delete_account(st.session_state.user_id)
                        if success:
                            st.success(f"✅ {t('account_deleted')}")
                            st.session_state.authenticated = False
                            st.session_state.user_id = None
                            st.session_state.user_name = None
                            st.session_state.user_email = None
                            import time
                            time.sleep(2)
                            st.switch_page("pages/0_Authentication.py")
                        else:
                            st.error(f"❌ {message}")

# ============================================================================
# ACTIVITY HISTORY
# ============================================================================

def show_activity_history():
    """Display enhanced user activity history"""
    st.markdown(f"## 📊 {t('activity_history')}")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        days_filter = st.selectbox(
            f"⏰ {t('time_period')}",
            [7, 30, 90, 365, 9999],
            format_func=lambda x: t('last_days').format(x) if x < 9999 else t('all_time'),
            index=1
        )
    
    with col2:
        # ALL MODULES LIST
        modules = [t('all_modules')] + [
            "Authentication",
            "Sensor Monitoring",
            "AI Prediction System",
            "Crop Recommendation",
            "3D Farm Visualization",
            "Automation Control",
            "Insights & Analytics",
            "AI Chat Assistant",
            "Admin Dashboard",
            "Weather Dashboard",
            "Profit Cost Tracker",
            "Task Scheduler",
            "Email Reports",
            "Disease Detection",
            "Interactive Farm Map",
            "Advanced Analytics",
            "AI Recommendation Engine",
            "Alert Trigger System",
            "Cold Chain Monitoring",
            "Farmer Community Forum",
            "Feedback System",
            "Heat Maps",
            "Insurance Management",
            "Inventory Management",
            "Invoice & Billing",
            "IoT Sensor Dashboard",
            "Knowledge Sharing",
            "Quiz & Assessments",
            "Research Report Generator",
            "Resource Optimization",
            "Tax Calculator",
            "Team Collaboration",
            "Timelapse Visualization",
            "User Dashboard",
            "Yield Optimization System"
        ]
        module_filter = st.selectbox(f"📁 {t('filter_by_module')}", modules)
    
    with col3:
        show_type = st.radio(f"👁️ {t('view_type')}", [t('summary'), t('detailed')], horizontal=True)
    
    with col4:
        limit = st.number_input(f"📊 {t('show_results')}", min_value=10, max_value=1000, value=50, step=10)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Get activity history
    activities = auth.get_activity_history(
        st.session_state.user_id,
        days=days_filter if days_filter < 9999 else 36500,
        module_filter=None if module_filter == t('all_modules') else module_filter,
        limit=limit
    )
    
    if not activities:
        st.info(f"📭 {t('no_activities_found')}")
    else:
        st.success(f"📊 {t('found_activities').format(len(activities))}")
        
        if show_type == t('summary'):
            # Enhanced Summary view
            for idx, activity in enumerate(activities):
                st.markdown(f"""
                <div class='activity-item'>
                    <div style='display: flex; justify-content: space-between; align-items: center;'>
                        <div style='flex: 2;'>
                            <strong style='color: #22c55e; font-size: 1.1rem;'>{activity['module_name']}</strong>
                        </div>
                        <div style='flex: 3;'>
                            <span style='color: #cbd5e1;'>{activity['action']}</span>
                            {f"<br><small style='color: #64748b;'>{activity['action_details']}</small>" if activity['action_details'] else ""}
                        </div>
                        <div style='flex: 1; text-align: right;'>
                            <small style='color: #86efac;'>{activity['timestamp'].split('.')[0].split(' ')[1]}</small>
                            <br>
                            <small style='color: #64748b;'>{activity['timestamp'].split('.')[0].split(' ')[0]}</small>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            # Detailed view with DataFrame
            df_data = []
            for activity in activities:
                df_data.append({
                    f"📅 {t('date')}": activity['timestamp'].split()[0],
                    f"🕐 {t('time')}": activity['timestamp'].split()[1].split('.')[0],
                    f"📁 {t('module')}": activity['module_name'],
                    f"⚡ {t('action')}": activity['action'],
                    f"📝 {t('details')}": activity['action_details'] or "-"
                })
            
            df = pd.DataFrame(df_data)
            st.dataframe(
                df, 
                width="stretch", 
                hide_index=True,
                height=600
            )
            
            # Export options
            st.download_button(
                f"📥 {t('download_csv')}",
                df.to_csv(index=False).encode('utf-8'),
                "activity_history.csv",
                "text/csv",
                key='download-csv'
            )
    
    st.divider()

# ============================================================================
# HISTORY MANAGEMENT
# ============================================================================

def show_history_management():
    """Show enhanced history management options"""
    st.markdown("### 🧹 History Management")
    
    st.warning("⚠️ **Warning:** Clearing history cannot be undone!")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("**Clear All History**")
        st.caption("Remove all activity records")
        if st.button("🗑️ Clear All", key="clear_all", width="stretch"):
            if st.session_state.get('confirm_clear_all', False):
                with st.spinner("Clearing..."):
                    success, message = auth.clear_activity_history(st.session_state.user_id)
                    if success:
                        st.success("✅ All history cleared")
                        log_page_activity("User Dashboard", "Cleared all history")
                        st.rerun()
                    else:
                        st.error(f"❌ {message}")
                st.session_state.confirm_clear_all = False
            else:
                st.session_state.confirm_clear_all = True
                st.warning("Click again to confirm")
    
    with col2:
        st.markdown("**Clear Last 7 Days**")
        st.caption("Remove recent week")
        if st.button("🗑️ Last 7 Days", key="clear_7", width="stretch"):
            success, message = auth.clear_activity_history(st.session_state.user_id, days=7)
            if success:
                st.success("✅ Last 7 days cleared")
                log_page_activity("User Dashboard", "Cleared 7 days history")
                st.rerun()
            else:
                st.error(f"❌ {message}")
    
    with col3:
        st.markdown("**Clear Last 30 Days**")
        st.caption("Remove last month")
        if st.button("🗑️ Last 30 Days", key="clear_30", width="stretch"):
            success, message = auth.clear_activity_history(st.session_state.user_id, days=30)
            if success:
                st.success("✅ Last 30 days cleared")
                log_page_activity("User Dashboard", "Cleared 30 days history")
                st.rerun()
            else:
                st.error(f"❌ {message}")
    
    with col4:
        st.markdown("**Clear by Module**")
        st.caption("Remove specific module")
        modules_clear = [
            "Authentication", "Sensor Monitoring", "AI Chat Assistant",
            "Weather Dashboard", "Crop Recommendation", "Disease Detection",
            "Analytics", "Reports", "User Dashboard"
        ]
        selected_module = st.selectbox("Select Module", modules_clear, key="module_clear", label_visibility="collapsed")
        if st.button(f"🗑️ Clear", key="clear_module", width="stretch"):
            success, message = auth.clear_activity_history(
                st.session_state.user_id, 
                days=36500,
                module_filter=selected_module
            )
            if success:
                st.success(f"✅ {selected_module} history cleared")
                log_page_activity("User Dashboard", f"Cleared {selected_module} history")
                st.rerun()
            else:
                st.error(f"❌ {message}")

# ============================================================================
# DASHBOARD STATISTICS
# ============================================================================

def show_dashboard_stats():
    """Show enhanced dashboard statistics"""
    st.markdown("## 📈 Activity Statistics")
    
    activities = auth.get_activity_history(st.session_state.user_id, days=30, limit=10000)
    
    # Top Stats
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class='stat-box'>
            <div style='font-size: 2.5rem; color: #22c55e; margin-bottom: 10px;'>📊</div>
            <div style='font-size: 2rem; font-weight: bold; color: #22c55e;'>{}</div>
            <div style='color: #cbd5e1; margin-top: 5px;'>Total Activities (30d)</div>
        </div>
        """.format(len(activities)), unsafe_allow_html=True)
    
    with col2:
        today_count = len([a for a in activities if a['timestamp'].split()[0] == str(datetime.now().date())])
        st.markdown("""
        <div class='stat-box'>
            <div style='font-size: 2.5rem; color: #3b82f6; margin-bottom: 10px;'>📅</div>
            <div style='font-size: 2rem; font-weight: bold; color: #3b82f6;'>{}</div>
            <div style='color: #cbd5e1; margin-top: 5px;'>Today's Activities</div>
        </div>
        """.format(today_count), unsafe_allow_html=True)
    
    with col3:
        modules = set([a['module_name'] for a in activities])
        st.markdown("""
        <div class='stat-box'>
            <div style='font-size: 2.5rem; color: #f59e0b; margin-bottom: 10px;'>📁</div>
            <div style='font-size: 2rem; font-weight: bold; color: #f59e0b;'>{}</div>
            <div style='color: #cbd5e1; margin-top: 5px;'>Modules Used</div>
        </div>
        """.format(len(modules)), unsafe_allow_html=True)
    
    with col4:
        user_info = auth.get_user_info(st.session_state.user_id)
        created = datetime.fromisoformat(user_info['created_at'])
        days_member = (datetime.now() - created).days
        st.markdown("""
        <div class='stat-box'>
            <div style='font-size: 2.5rem; color: #8b5cf6; margin-bottom: 10px;'>⏳</div>
            <div style='font-size: 2rem; font-weight: bold; color: #8b5cf6;'>{}</div>
            <div style='color: #cbd5e1; margin-top: 5px;'>Days as Member</div>
        </div>
        """.format(max(1, days_member)), unsafe_allow_html=True)
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # Module usage breakdown
    if activities:
        module_counts = {}
        for activity in activities:
            module = activity['module_name']
            module_counts[module] = module_counts.get(module, 0) + 1
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("### 🏆 Most Used Modules (Top 10)")
            modules_sorted = sorted(module_counts.items(), key=lambda x: x[1], reverse=True)[:10]
            
            for idx, (module, count) in enumerate(modules_sorted, 1):
                percentage = (count / len(activities)) * 100
                st.markdown(f"""
                <div style='
                    background: rgba(30, 41, 59, 0.5);
                    border-left: 4px solid #22c55e;
                    border-radius: 8px;
                    padding: 12px;
                    margin-bottom: 8px;
                '>
                    <div style='display: flex; justify-content: space-between; align-items: center;'>
                        <div>
                            <strong style='color: #22c55e;'>#{idx}</strong>
                            <strong style='color: #f0fdf4; margin-left: 10px;'>{module}</strong>
                        </div>
                        <div>
                            <span style='color: #86efac; font-size: 1.2rem; font-weight: bold;'>{count}</span>
                            <span style='color: #64748b; margin-left: 10px;'>({percentage:.1f}%)</span>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("### 📈 Quick Stats")
            avg_per_day = len(activities) / 30
            st.metric("Average Daily Activity", f"{avg_per_day:.1f}")
            
            most_active = max(module_counts.items(), key=lambda x: x[1])
            st.metric("Most Used Module", most_active[0])
            
            total_modules_ever = len(module_counts)
            st.metric("Total Modules Tried", total_modules_ever)

# ============================================================================
# LOGOUT BUTTON
# ============================================================================

def show_logout_button():
    """Show enhanced logout button"""
    st.divider()
    st.markdown("<br>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🚪 Logout from Dashboard", key="logout_btn", width="stretch"):
            log_page_activity("User Dashboard", "Logged out")
            st.session_state.authenticated = False
            st.session_state.user_id = None
            st.session_state.user_name = None
            st.session_state.user_email = None
            st.success("✅ Logged out successfully!")
            st.rerun()

# ============================================================================
# MAIN FUNCTION
# ============================================================================

def main():
    require_login()
    
    # Log page view
    log_page_activity("User Dashboard", "Page viewed")
    
    # Header
    st.markdown(f"""
    <div style='
        background: linear-gradient(135deg, rgba(34, 197, 94, 0.15) 0%, rgba(6, 182, 212, 0.15) 100%);
        border-radius: 20px;
        padding: 40px;
        margin-bottom: 30px;
        border: 2px solid rgba(34, 197, 94, 0.3);
        box-shadow: 0 15px 40px rgba(0, 0, 0, 0.3);
    '>
        <h1 style='margin: 0; color: #f0fdf4;'>👋 {t('welcome_title')}, {_esc(st.session_state.user_name)}!</h1>
        <p style='margin: 10px 0 0 0; color: #86efac; font-size: 1.1rem;'>{t('welcome_subtitle')}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Create tabs
    tab1, tab2, tab3 = st.tabs([
        f"👤 {t('tab_profile')}", 
        f"📊 {t('tab_activity')}", 
        f"📈 {t('tab_statistics')}"
    ])
    
    with tab1:
        show_profile_section()
        show_profile_management()
    
    with tab2:
        show_activity_history()
        st.markdown("<br>", unsafe_allow_html=True)
        show_history_management()
    
    with tab3:
        show_dashboard_stats()
    
    show_logout_button()

if __name__ == "__main__":
    main()

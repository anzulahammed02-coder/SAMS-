# FILE: pages/insurance_management.py
# Farm Insurance Management System - COMPLETE WITH TRANSLATIONS

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random
import sys
import os

st.set_page_config(
    page_title="Insurance Management",
    page_icon="🛡️",
    layout="wide"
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
        try:
            from utils.i18n import t
            st.error(f"❌ {t('please_login')}")
        except:
            st.error("❌ Please login first")
        
        if st.button("🔓 Login", use_container_width=True):
            st.switch_page("pages/0_Authentication.py")
        st.stop()

require_login()

# Import utilities
try:
    from utils.i18n import get_translator
    translator = get_translator()
    translator.load_page_translations('insurance')
    
    def t(key):
        return translator.t(key)
except:
    def t(key):
        fallback = {
            'page_title': 'Farm Insurance Management',
            'page_subtitle': 'Protect Your Farm Assets & Manage Claims',
            'logout': 'Logout',
            'logout_success': 'Logged out successfully!',
            'back_home': 'Back to Home',
            'please_login': 'Please login first'
        }
        return fallback.get(key, key)

# ============================================================================
# DATA GENERATION FUNCTIONS
# ============================================================================

def generate_insurance_policies():
    """Generate sample insurance policies"""
    policies = [
        {
            'policy_id': 'INS-001',
            'type': 'Crop Insurance',
            'provider': 'AgriInsure Co.',
            'coverage': 250000,
            'premium': 8500,
            'deductible': 5000,
            'start_date': datetime.now() - timedelta(days=120),
            'end_date': datetime.now() + timedelta(days=245),
            'status': 'Active',
            'crops_covered': 'Corn, Soybeans',
            'coverage_level': 75
        },
        {
            'policy_id': 'INS-002',
            'type': 'Equipment Insurance',
            'provider': 'Farm Protect Insurance',
            'coverage': 500000,
            'premium': 12000,
            'deductible': 10000,
            'start_date': datetime.now() - timedelta(days=200),
            'end_date': datetime.now() + timedelta(days=165),
            'status': 'Active',
            'crops_covered': 'N/A',
            'coverage_level': 100
        },
        {
            'policy_id': 'INS-003',
            'type': 'Liability Insurance',
            'provider': 'FarmGuard Insurance',
            'coverage': 1000000,
            'premium': 6500,
            'deductible': 2500,
            'start_date': datetime.now() - timedelta(days=300),
            'end_date': datetime.now() + timedelta(days=65),
            'status': 'Expiring Soon',
            'crops_covered': 'N/A',
            'coverage_level': 100
        },
        {
            'policy_id': 'INS-004',
            'type': 'Property Insurance',
            'provider': 'Rural Insurance Ltd.',
            'coverage': 350000,
            'premium': 7800,
            'deductible': 8000,
            'start_date': datetime.now() - timedelta(days=180),
            'end_date': datetime.now() + timedelta(days=185),
            'status': 'Active',
            'crops_covered': 'N/A',
            'coverage_level': 100
        }
    ]
    
    return pd.DataFrame(policies)

def generate_claims():
    """Generate sample insurance claims"""
    claims = [
        {
            'claim_id': 'CLM-001',
            'policy_id': 'INS-001',
            'date_filed': datetime.now() - timedelta(days=45),
            'incident_date': datetime.now() - timedelta(days=50),
            'type': 'Crop Loss - Hail Damage',
            'amount_claimed': 45000,
            'amount_approved': 40000,
            'status': 'Approved',
            'payment_date': datetime.now() - timedelta(days=10)
        },
        {
            'claim_id': 'CLM-002',
            'policy_id': 'INS-002',
            'date_filed': datetime.now() - timedelta(days=15),
            'incident_date': datetime.now() - timedelta(days=20),
            'type': 'Equipment Damage',
            'amount_claimed': 25000,
            'amount_approved': 0,
            'status': 'Under Review',
            'payment_date': None
        },
        {
            'claim_id': 'CLM-003',
            'policy_id': 'INS-001',
            'date_filed': datetime.now() - timedelta(days=90),
            'incident_date': datetime.now() - timedelta(days=95),
            'type': 'Crop Loss - Drought',
            'amount_claimed': 60000,
            'amount_approved': 55000,
            'status': 'Approved',
            'payment_date': datetime.now() - timedelta(days=60)
        }
    ]
    
    return pd.DataFrame(claims)

# ============================================================================
# CSS STYLING
# ============================================================================

language = st.session_state.get('language', 'en')
direction = 'rtl' if language == 'ar' else 'ltr'

st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');
    
    html, body, [data-testid="stAppViewContainer"] {{
        direction: {direction};
        font-family: 'Poppins', sans-serif;
        background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 50%, #1e40af 100%);
        color: #f0fdf4;
    }}
    
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #1e3a8a 0%, #1e40af 100%);
    }}
    
    h1, h2, h3, p, div, span, label {{
        color: #f0fdf4 !important;
    }}
    
    .header-main {{
        background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 50%, #2563eb 100%);
        padding: 2.5rem 2rem;
        border-radius: 20px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(30, 58, 138, 0.3);
    }}
    
    .header-main h1 {{
        margin: 0;
        font-size: 2.8rem;
        font-weight: 700;
        color: #ffffff !important;
    }}
    
    .header-main p {{
        margin: 10px 0 0 0;
        font-size: 1.1rem;
        color: #ffffff !important;
    }}
    
    .user-info-badge {{
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.15) 0%, rgba(37, 99, 235, 0.15) 100%);
        padding: 15px 20px;
        border-radius: 15px;
        border-left: 4px solid #3b82f6;
        margin-bottom: 20px;
    }}
    
    .stButton > button {{
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 24px !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.3) !important;
    }}
    
    .stButton > button:hover {{
        transform: translateY(-3px) !important;
        box-shadow: 0 8px 25px rgba(59, 130, 246, 0.5) !important;
    }}
    
    .stTabs [data-baseweb="tab-list"] {{
        gap: 10px;
        background: rgba(30, 58, 138, 0.8);
        padding: 10px;
        border-radius: 15px;
    }}
    
    .stTabs [data-baseweb="tab"] {{
        background: rgba(59, 130, 246, 0.6);
        color: #cbd5e1 !important;
        border-radius: 10px;
        padding: 12px 24px;
        font-weight: 600;
    }}
    
    .stTabs [aria-selected="true"] {{
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%) !important;
        color: white !important;
        box-shadow: 0 5px 15px rgba(59, 130, 246, 0.4);
    }}
    
    [data-testid="stMetricValue"] {{
        color: #3b82f6 !important;
        font-size: 2rem !important;
        font-weight: 800 !important;
    }}
    
    [data-testid="stMetricLabel"] {{
        color: #cbd5e1 !important;
    }}
    
    .policy-card {{
        background: rgba(30, 41, 59, 0.4);
        padding: 20px;
        border-radius: 12px;
        border-left: 4px solid #3b82f6;
        margin-bottom: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }}
    
    .claim-card {{
        background: rgba(30, 41, 59, 0.4);
        padding: 20px;
        border-radius: 12px;
        border-left: 4px solid #10b981;
        margin-bottom: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }}
</style>
""", unsafe_allow_html=True)

# ============================================================================
# USER INFO
# ============================================================================

user_name = st.session_state.get('user_name', 'User')
user_email = st.session_state.get('user_email', 'user@example.com')

col1, col2 = st.columns([4, 1])

with col1:
    st.markdown(f"""
    <div class="user-info-badge">
        <div style="display: flex; align-items: center; gap: 15px;">
            <div style="font-size: 2rem;">👤</div>
            <div>
                <div style="font-weight: 700; color: #3b82f6; font-size: 1.1rem;">{user_name}</div>
                <div style="color: #cbd5e1; font-size: 0.9rem;">📧 {user_email}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    if st.button(f"🚪 {t('logout')}", use_container_width=True):
        st.session_state.authenticated = False
        st.session_state.user_id = None
        st.session_state.user_name = None
        st.session_state.user_email = None
        st.success(t('logout_success'))
        st.rerun()

# ============================================================================
# HEADER
# ============================================================================

st.markdown(f"""
<div class="header-main">
    <h1>🛡️ {t('page_title')}</h1>
    <p>{t('page_subtitle')}</p>
</div>
""", unsafe_allow_html=True)

# ============================================================================
# GENERATE DATA
# ============================================================================

if 'insurance_policies' not in st.session_state:
    st.session_state.insurance_policies = generate_insurance_policies()
    st.session_state.insurance_claims = generate_claims()

policies_df = st.session_state.insurance_policies
claims_df = st.session_state.insurance_claims

# ============================================================================
# QUICK STATS
# ============================================================================

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric(f"📋 {t('active_policies')}", len(policies_df))

with col2:
    total_coverage = policies_df['coverage'].sum()
    st.metric(f"💰 {t('total_coverage')}", f"${total_coverage/1000:.0f}K")

with col3:
    total_premium = policies_df['premium'].sum()
    st.metric(f"💵 {t('annual_premium')}", f"${total_premium:,.0f}")

with col4:
    st.metric(f"📄 {t('total_claims')}", len(claims_df))

with col5:
    expiring = len(policies_df[policies_df['status'] == 'Expiring Soon'])
    st.metric(f"⚠️ {t('expiring_soon')}", expiring)

st.markdown("<br>", unsafe_allow_html=True)

# ============================================================================
# MAIN TABS
# ============================================================================

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    f"📋 {t('tab_policies')}",
    f"📄 {t('tab_file_claim')}",
    f"📊 {t('tab_claims_status')}",
    f"💡 {t('tab_calculator')}",
    f"📚 {t('tab_types')}",
    f"⚙️ {t('tab_comparison')}"
])

# ========== TAB 1: MY POLICIES ==========
with tab1:
    st.subheader(f"📋 {t('my_policies')}")
    
    # Filters
    col1, col2 = st.columns(2)
    with col1:
        status_filter = st.selectbox(t('filter_by_status'), [t('all'), t('status_active'), t('status_expiring')])
    with col2:
        type_filter = st.selectbox(t('filter_by_type'), [t('all')] + policies_df['type'].unique().tolist())
    
    # Filter policies
    filtered_policies = policies_df.copy()
    if status_filter != t('all'):
        if status_filter == t('status_active'):
            filtered_policies = filtered_policies[filtered_policies['status'] == 'Active']
        elif status_filter == t('status_expiring'):
            filtered_policies = filtered_policies[filtered_policies['status'] == 'Expiring Soon']
    if type_filter != t('all'):
        filtered_policies = filtered_policies[filtered_policies['type'] == type_filter]
    
    st.markdown(f"**{t('showing')} {len(filtered_policies)} / {len(policies_df)} {t('tab_policies')}**")
    st.markdown("---")
    
    for idx, policy in filtered_policies.iterrows():
        days_until_expiry = (policy['end_date'] - datetime.now()).days
        status_color = "#10b981" if policy['status'] == 'Active' else "#f59e0b"
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"**{policy['policy_id']}**")
            st.caption(f"{policy['type']}")
            st.caption(f"Provider: {policy['provider']}")
        
        with col2:
            st.markdown(f"💰 **${policy['coverage']:,}**")
            st.caption(t('coverage_amount'))
            st.caption(f"{t('premium')}: ${policy['premium']:,}/{t('year')}")
        
        with col3:
            st.markdown(f"📅 **{days_until_expiry} {t('days')}**")
            st.caption(t('expires_in'))
            st.caption(f"{t('coverage_level')}: {policy['coverage_level']}%")
        
        with col4:
            st.markdown(f"**{policy['status']}**")
            st.caption(f"{t('deductible')}: ${policy['deductible']:,}")
        
        # Action buttons
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            if st.button(f"📄 {t('view_policy')}", key=f"view_{policy['policy_id']}"):
                with st.expander(f"📋 {t('view_details')}", expanded=True):
                    st.markdown(f"""
                    **Policy Information**
                    - Policy ID: {policy['policy_id']}
                    - Type: {policy['type']}
                    - Provider: {policy['provider']}
                    - Status: {policy['status']}
                    
                    **Coverage Details**
                    - Coverage Amount: ${policy['coverage']:,}
                    - Coverage Level: {policy['coverage_level']}%
                    - Deductible: ${policy['deductible']:,}
                    - Annual Premium: ${policy['premium']:,}
                    
                    **Coverage Period**
                    - Start Date: {policy['start_date'].strftime('%Y-%m-%d')}
                    - End Date: {policy['end_date'].strftime('%Y-%m-%d')}
                    - Days Until Expiry: {days_until_expiry}
                    
                    **Additional Info**
                    - Crops Covered: {policy['crops_covered']}
                    """)
        with col2:
            if st.button(f"💳 {t('pay_premium')}", key=f"pay_{policy['policy_id']}"):
                with st.expander("💳 Payment Portal", expanded=True):
                    st.markdown(f"""
                    **Payment Details**
                    - Policy: {policy['policy_id']}
                    - Amount Due: ${policy['premium']:,}
                    """)
                    
                    payment_method = st.selectbox(
                        "Payment Method",
                        ["Credit Card", "Debit Card", "Bank Transfer", "Check"],
                        key=f"payment_method_{policy['policy_id']}"
                    )
                    
                    if payment_method in ["Credit Card", "Debit Card"]:
                        card_number = st.text_input("Card Number", key=f"card_{policy['policy_id']}")
                        col_a, col_b = st.columns(2)
                        with col_a:
                            expiry = st.text_input("Expiry (MM/YY)", key=f"exp_{policy['policy_id']}")
                        with col_b:
                            cvv = st.text_input("CVV", type="password", key=f"cvv_{policy['policy_id']}")
                    
                    if st.button("Process Payment", key=f"process_{policy['policy_id']}"):
                        st.success(f"✅ Payment of ${policy['premium']:,} processed successfully!")
                        st.balloons()
        with col3:
            if st.button(f"🔄 {t('renew_policy')}", key=f"renew_{policy['policy_id']}"):
                with st.expander("🔄 Renewal Information", expanded=True):
                    st.markdown(f"""
                    **Current Policy**
                    - Policy ID: {policy['policy_id']}
                    - Expires: {policy['end_date'].strftime('%Y-%m-%d')}
                    
                    **Renewal Terms**
                    - New Term: 1 Year
                    - Premium: ${policy['premium']:,}
                    - Coverage: ${policy['coverage']:,}
                    """)
                    
                    auto_renew = st.checkbox("Enable Auto-Renewal", key=f"auto_{policy['policy_id']}")
                    
                    if st.button("Confirm Renewal", key=f"confirm_{policy['policy_id']}"):
                        st.success("✅ Policy renewed successfully! New expiry date: " + 
                                 (policy['end_date'] + timedelta(days=365)).strftime('%Y-%m-%d'))
        with col4:
            if st.button(f"📞 {t('contact_agent')}", key=f"contact_{policy['policy_id']}"):
                with st.expander("📞 Contact Agent", expanded=True):
                    st.markdown(f"""
                    **Your Insurance Agent**
                    - Name: John Smith
                    - Email: john.smith@{policy['provider'].lower().replace(' ', '')}.com
                    - Phone: (555) 123-4567
                    - Office Hours: Mon-Fri, 9 AM - 5 PM
                    """)
                    
                    st.markdown("**Send Message**")
                    subject = st.selectbox(
                        "Subject",
                        ["General Inquiry", "Policy Changes", "Claims", "Billing", "Other"],
                        key=f"subject_{policy['policy_id']}"
                    )
                    message = st.text_area("Message", key=f"msg_{policy['policy_id']}")
                    
                    if st.button("Send Message", key=f"send_{policy['policy_id']}"):
                        st.success("✅ Message sent! Agent will respond within 24 hours.")
        
        st.markdown("---")

# ========== TAB 2: FILE CLAIM ==========
with tab2:
    st.subheader(f"📄 {t('file_claim')}")
    
    with st.form("file_claim_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"#### {t('claim_information')}")
            
            policy_select = st.selectbox(t('select_policy'), policies_df['policy_id'].tolist())
            incident_date = st.date_input(t('incident_date'), max_value=datetime.now())
            claim_type = st.selectbox(t('claim_type'), [
                t('crop_loss_weather'),
                t('crop_loss_pests'),
                t('equipment_damage'),
                t('property_damage'),
                t('liability_claim'),
                t('other')
            ])
            
            claim_amount = st.number_input(f"{t('claim_amount')} ($)", min_value=0, value=10000, step=100)
        
        with col2:
            st.markdown(f"#### {t('incident_details')}")
            
            incident_location = st.text_input(t('location'), placeholder="Field name or area")
            
            description = st.text_area(t('description'), height=150, 
                                      placeholder="Describe what happened, damage extent, etc.")
            
            witnesses = st.text_input(f"{t('witnesses')} (if any)", placeholder="Names and contact info")
        
        st.markdown("---")
        st.markdown(f"#### 📎 {t('supporting_docs')}")
        
        uploaded_files = st.file_uploader(t('upload_docs'), accept_multiple_files=True,
                                        help="Photos of damage, receipts, reports, etc.")
        
        st.markdown("---")
        
        col1, col2 = st.columns([1, 3])
        
        with col1:
            submit_claim = st.form_submit_button(f"📤 {t('submit_claim')}", use_container_width=True, type="primary")
        
        if submit_claim:
            new_claim_id = f"CLM-{len(claims_df) + 1:03d}"
            st.success(f"✅ Claim {new_claim_id} submitted successfully!")
            st.info("""
            **Next Steps:**
            1. An adjuster will contact you within 48 hours
            2. Site inspection may be scheduled
            3. Decision typically within 10-14 business days
            4. Payment processed within 5 days of approval
            """)
            st.balloons()

# ========== TAB 3: CLAIMS STATUS ==========
with tab3:
    st.subheader(f"📊 {t('claims_status')}")
    
    if len(claims_df) > 0:
        # Filters
        status_filter = st.selectbox(t('filter_by_status'), 
                                    [t('all')] + claims_df['status'].unique().tolist(),
                                    key='claim_status_filter')
        
        filtered_claims = claims_df.copy()
        if status_filter != t('all'):
            filtered_claims = filtered_claims[filtered_claims['status'] == status_filter]
        
        st.markdown(f"**{t('showing')} {len(filtered_claims)} / {len(claims_df)} {t('total_claims')}**")
        st.markdown("---")
        
        for idx, claim in filtered_claims.iterrows():
            status_color = "#10b981" if claim['status'] == 'Approved' else \
                          "#ef4444" if claim['status'] == 'Denied' else "#f59e0b"
            status_icon = "✅" if claim['status'] == 'Approved' else \
                         "❌" if claim['status'] == 'Denied' else "⏳"
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown(f"**{claim['claim_id']}**")
                st.caption(claim['type'])
                st.caption(f"Policy: {claim['policy_id']}")
            
            with col2:
                st.markdown(f"💵 **${claim['amount_claimed']:,}**")
                st.caption(t('amount_claimed'))
                st.caption(f"{t('amount_approved')}: ${claim['amount_approved']:,}")
            
            with col3:
                st.markdown(f"📅 **{claim['date_filed'].strftime('%Y-%m-%d')}**")
                st.caption(t('filed_date'))
                st.caption(f"{t('incident_date')}: {claim['incident_date'].strftime('%Y-%m-%d')}")
            
            with col4:
                st.markdown(f"{status_icon} **{claim['status']}**")
                if pd.notna(claim['payment_date']):
                    st.caption(f"{t('payment_date')}: {claim['payment_date'].strftime('%Y-%m-%d')}")
                else:
                    st.caption(t('payment_pending'))
            
            st.markdown("---")
        
        # Claims Analytics
        st.markdown("### 📈 Claims Analytics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            status_counts = claims_df['status'].value_counts()
            fig = px.pie(values=status_counts.values, names=status_counts.index,
                       title="Claims by Status", hole=0.4,
                       color_discrete_sequence=['#10b981', '#f59e0b', '#ef4444'])
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#f0fdf4')
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.bar(claims_df, x='claim_id', y='amount_claimed',
                       title="Claim Amounts", color='status',
                       color_discrete_map={
                           'Approved': '#10b981',
                           'Under Review': '#f59e0b',
                           'Denied': '#ef4444'
                       })
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(30,41,59,0.5)',
                font=dict(color='#f0fdf4')
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("📭 No claims filed yet.")

# ========== TAB 4: COVERAGE CALCULATOR ==========
with tab4:
    st.subheader(f"💡 {t('coverage_calculator')}")
    
    st.info(f"📊 {t('calculate_coverage')}")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"#### 🏡 {t('farm_assets')}")
        
        land_value = st.number_input(f"{t('land_value')} ($)", value=500000, step=10000, min_value=0)
        building_value = st.number_input(f"{t('buildings_value')} ($)", value=200000, step=10000, min_value=0)
        equipment_value = st.number_input(f"{t('equipment_value')} ($)", value=300000, step=10000, min_value=0)
        livestock_value = st.number_input(f"{t('livestock_value')} ($)", value=100000, step=10000, min_value=0)
        
        st.markdown(f"#### 🌾 {t('crop_information')}")
        
        crop_acreage = st.number_input(t('total_acreage'), value=500, step=10, min_value=0)
        avg_yield = st.number_input(t('avg_yield'), value=800, step=50, min_value=0)
        crop_value = crop_acreage * avg_yield
    
    with col2:
        st.markdown(f"#### 📊 {t('coverage_recommendations')}")
        
        total_assets = land_value + building_value + equipment_value + livestock_value + crop_value
        
        # Calculate recommended coverage
        property_coverage = (building_value + equipment_value) * 1.2
        crop_coverage = crop_value * 0.75
        liability_coverage = max(1000000, total_assets * 0.5)
        
        st.metric(f"💰 {t('total_farm_value')}", f"${total_assets:,}")
        st.metric(f"🏠 {t('property_coverage')}", f"${property_coverage:,.0f}")
        st.metric(f"🌾 {t('crop_coverage')}", f"${crop_coverage:,.0f}")
        st.metric(f"⚖️ {t('liability_coverage')}", f"${liability_coverage:,.0f}")
        
        # Estimate premiums
        property_premium = property_coverage * 0.012
        crop_premium = crop_coverage * 0.05
        liability_premium = 5000
        
        total_premium = property_premium + crop_premium + liability_premium
        
        st.markdown("---")
        st.markdown("#### 💵 Estimated Annual Premiums")
        
        st.success(f"""
        **Breakdown:**
        - Property Insurance: ${property_premium:,.0f}
        - Crop Insurance: ${crop_premium:,.0f}
        - Liability Insurance: ${liability_premium:,.0f}
        
        **Total: ${total_premium:,.0f}/year**
        
        *Note: Actual premiums vary based on location and history*
        """)
    
    # Additional calculator insights
    st.markdown("---")
    st.markdown("### 📈 Coverage Analysis")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        coverage_ratio = (property_coverage + crop_coverage) / total_assets if total_assets > 0 else 0
        st.metric("Coverage Ratio", f"{coverage_ratio:.1%}")
        st.caption("Percentage of assets covered")
    
    with col2:
        premium_ratio = total_premium / total_assets if total_assets > 0 else 0
        st.metric("Premium Rate", f"{premium_ratio:.2%}")
        st.caption("Premium as % of farm value")
    
    with col3:
        deductible_rec = total_assets * 0.01  # 1% of total assets
        st.metric("Recommended Deductible", f"${deductible_rec:,.0f}")
        st.caption("1% of total farm value")
# ========== TAB 5: INSURANCE TYPES ==========
with tab5:
    st.subheader("📚 Types of Farm Insurance")
    
    insurance_types = [
        {
            'name': '🌾 Crop Insurance',
            'description': 'Protects against crop loss due to natural disasters',
            'coverage': 'Weather damage, pests, disease, price fluctuations',
            'typical_cost': '5-10% of insured value',
            'recommended_for': 'All crop farmers'
        },
        {
            'name': '🚜 Equipment Insurance',
            'description': 'Covers farm machinery and equipment',
            'coverage': 'Theft, damage, mechanical breakdown',
            'typical_cost': '1-2% of equipment value',
            'recommended_for': 'Farmers with significant equipment investment'
        },
        {
            'name': '🏠 Property Insurance',
            'description': 'Protects farm buildings and structures',
            'coverage': 'Fire, storm, theft, vandalism',
            'typical_cost': '0.5-1.5% of property value',
            'recommended_for': 'All farm owners'
        },
        {
            'name': '🐄 Livestock Insurance',
            'description': 'Covers loss of animals',
            'coverage': 'Death, disease, accidents',
            'typical_cost': '2-5% of livestock value',
            'recommended_for': 'Livestock farmers'
        },
        {
            'name': '⚖️ Liability Insurance',
            'description': 'Protects against lawsuits and claims',
            'coverage': 'Bodily injury, property damage, product liability',
            'typical_cost': '$5,000-$15,000/year',
            'recommended_for': 'All farmers'
        }
    ]
    
    for insurance in insurance_types:
        with st.expander(insurance['name']):
            st.markdown(f"""
            **Description:** {insurance['description']}
            
            **What's Covered:**
            {insurance['coverage']}
            
            **Typical Cost:**
            {insurance['typical_cost']}
            
            **Recommended For:**
            {insurance['recommended_for']}
            """)

# ========== TAB 6: POLICY COMPARISON ==========
with tab6:
    st.subheader("⚙️ Insurance Policy Comparison")
    
    st.info("💡 Compare quotes from different providers")
    
    # Sample comparison data
    comparison_data = [
        {
            'Provider': 'AgriInsure Co.',
            'Type': 'Crop Insurance',
            'Coverage': 250000,
            'Premium': 8500,
            'Deductible': 5000,
            'Rating': 4.5
        },
        {
            'Provider': 'FarmGuard',
            'Type': 'Crop Insurance',
            'Coverage': 250000,
            'Premium': 9200,
            'Deductible': 3000,
            'Rating': 4.7
        },
        {
            'Provider': 'Rural Insurance',
            'Type': 'Crop Insurance',
            'Coverage': 250000,
            'Premium': 7800,
            'Deductible': 7500,
            'Rating': 4.2
        }
    ]
    
    comparison_df = pd.DataFrame(comparison_data)
    
    st.dataframe(comparison_df, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig = px.bar(comparison_df, x='Provider', y='Premium',
                    title="Premium Comparison", color='Premium',
                    color_continuous_scale='Blues')
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(30,41,59,0.5)',
            font=dict(color='#f0fdf4')
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = px.scatter(comparison_df, x='Premium', y='Rating',
                       size='Coverage', color='Provider',
                       title="Premium vs Rating")
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(30,41,59,0.5)',
            font=dict(color='#f0fdf4')
        )
        st.plotly_chart(fig, use_container_width=True)
    
    best_value = comparison_df.loc[comparison_df['Premium'].idxmin()]
    
    st.success(f"""
    ### 🎯 Best Value Recommendation
    
    **{best_value['Provider']}**
    - Lowest Premium: ${best_value['Premium']:,}/year
    - Coverage: ${best_value['Coverage']:,}
    - Deductible: ${best_value['Deductible']:,}
    - Rating: {best_value['Rating']}/5.0
    """)

# ============================================================================
# SIDEBAR
# ============================================================================

with st.sidebar:
    st.markdown("### 🛡️ Insurance Management")
    st.markdown("---")
    
    # Quick Stats
    st.markdown("#### 📊 Overview")
    st.metric("Active Policies", len(policies_df))
    st.metric("Total Coverage", f"${policies_df['coverage'].sum()/1000:.0f}K")
    st.metric("Pending Claims", len(claims_df[claims_df['status'] == 'Under Review']))
    
    st.markdown("---")
    
    # Policy Status Distribution
    st.markdown("#### 📋 Policy Status")
    active_count = len(policies_df[policies_df['status'] == 'Active'])
    expiring_count = len(policies_df[policies_df['status'] == 'Expiring Soon'])
    
    st.metric("Active", active_count)
    st.metric("Expiring Soon", expiring_count)
    
    st.markdown("---")
    
    # Claims Summary
    st.markdown("#### 💰 Claims Summary")
    total_claimed = claims_df['amount_claimed'].sum()
    total_approved = claims_df['amount_approved'].sum()
    
    st.metric("Total Claimed", f"${total_claimed:,}")
    st.metric("Total Approved", f"${total_approved:,}")
    
    st.markdown("---")
    
    # Refresh button
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.session_state.insurance_policies = generate_insurance_policies()
        st.session_state.insurance_claims = generate_claims()
        st.rerun()
    
    # Back to home
    if st.button(f"🏠 {t('back_home')}", use_container_width=True):
        st.switch_page("Home.py")

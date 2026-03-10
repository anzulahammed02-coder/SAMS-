# FILE: pages/invoice_billing.py
# Invoice & Billing System - COMPLETE WITH TRANSLATIONS

import streamlit as st
import pandas as pd
import plotly.express as px
from utils.pdf_generator import PDFReportGenerator
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random
import sys
import os

st.set_page_config(
    page_title="Invoice Billing",
    page_icon="📊",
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
    translator.load_page_translations('invoice')
    
    def t(key):
        return translator.t(key)
except:
    def t(key):
        fallback = {
            'page_title': 'Invoice & Billing System',
            'page_subtitle': 'Manage Invoices, Payments & Financial Records',
            'logout': 'Logout',
            'logout_success': 'Logged out successfully!',
            'back_home': 'Back to Home',
            'please_login': 'Please login first'
        }
        return fallback.get(key, key)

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
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #334155 100%);
        color: #f0fdf4;
    }}
    
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #1e293b 0%, #334155 100%);
    }}
    
    h1, h2, h3, p, div, span, label {{
        color: #f0fdf4 !important;
    }}
    
    .header-main {{
        background: linear-gradient(135deg, #0f766e 0%, #14b8a6 50%, #0d9488 100%);
        padding: 2.5rem 2rem;
        border-radius: 20px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(15, 118, 110, 0.3);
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
        background: linear-gradient(135deg, rgba(20, 184, 166, 0.15) 0%, rgba(13, 148, 136, 0.15) 100%);
        padding: 15px 20px;
        border-radius: 15px;
        border-left: 4px solid #14b8a6;
        margin-bottom: 20px;
    }}
    
    .stButton > button {{
        background: linear-gradient(135deg, #14b8a6 0%, #0d9488 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 24px !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 15px rgba(20, 184, 166, 0.3) !important;
    }}
    
    .stButton > button:hover {{
        transform: translateY(-3px) !important;
        box-shadow: 0 8px 25px rgba(20, 184, 166, 0.5) !important;
    }}
    
    .stTabs [data-baseweb="tab-list"] {{
        gap: 10px;
        background: rgba(15, 23, 42, 0.8);
        padding: 10px;
        border-radius: 15px;
    }}
    
    .stTabs [data-baseweb="tab"] {{
        background: rgba(30, 41, 59, 0.6);
        color: #cbd5e1 !important;
        border-radius: 10px;
        padding: 12px 24px;
        font-weight: 600;
    }}
    
    .stTabs [aria-selected="true"] {{
        background: linear-gradient(135deg, #14b8a6 0%, #0d9488 100%) !important;
        color: white !important;
        box-shadow: 0 5px 15px rgba(20, 184, 166, 0.4);
    }}
    
    [data-testid="stMetricValue"] {{
        color: #14b8a6 !important;
        font-size: 2rem !important;
        font-weight: 800 !important;
    }}
    
    [data-testid="stMetricLabel"] {{
        color: #cbd5e1 !important;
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
                <div style="font-weight: 700; color: #14b8a6; font-size: 1.1rem;">{user_name}</div>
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

st.markdown("""
<div class="header-main">
    <h1>🧾 Invoice & Billing System</h1>
    <p>Manage Invoices, Payments & Financial Records</p>
</div>
""", unsafe_allow_html=True)

# ============================================================================
# QUICK STATS
# ============================================================================

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("💰 Total Invoiced", "₹8,45,680", "+₹1,24,300")

with col2:
    st.metric("✅ Received", "₹7,12,400", "84.2%")

with col3:
    st.metric("⏰ Pending", "₹1,33,280", "15.8%")

with col4:
    st.metric("🔴 Overdue", "₹28,450", "3 invoices")

st.markdown("<br>", unsafe_allow_html=True)

# ============================================================================
# MAIN TABS
# ============================================================================

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📋 All Invoices",
    "➕ Create Invoice",
    "💰 Payments",
    "📊 Reports",
    "⚙️ Settings"
])

# ========== TAB 1: ALL INVOICES ==========
with tab1:
    st.subheader("📋 Invoice Management")
    
    # Filters
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        status_filter = st.selectbox("Status", ["All", "Draft", "Sent", "Paid", "Overdue", "Cancelled"])
    with col2:
        date_range = st.selectbox("Date Range", ["This Month", "Last Month", "Last 3 Months", "This Year", "Custom"])
    with col3:
        customer_search = st.text_input("Customer", placeholder="Search...")
    with col4:
        sort_by = st.selectbox("Sort by", ["Date (Newest)", "Date (Oldest)", "Amount", "Due Date"])
    
    st.markdown("---")
    
    # Invoices list
    invoices = [
        {
            "invoice_no": "INV-2025-0234",
            "customer": "FreshMart Retailers",
            "date": "Oct 25, 2025",
            "due_date": "Nov 24, 2025",
            "amount": "₹1,15,000",
            "paid": "₹0",
            "balance": "₹1,15,000",
            "status": "📤 Sent",
            "payment_terms": "30 days",
            "items": "Organic Wheat (500 kg)"
        },
        {
            "invoice_no": "INV-2025-0233",
            "customer": "Agro Foods Ltd",
            "date": "Oct 22, 2025",
            "due_date": "Nov 6, 2025",
            "amount": "₹28,500",
            "paid": "₹28,500",
            "balance": "₹0",
            "status": "✅ Paid",
            "payment_terms": "15 days",
            "items": "Basmati Rice (300 kg)"
        },
        {
            "invoice_no": "INV-2025-0232",
            "customer": "Organic Store",
            "date": "Oct 20, 2025",
            "due_date": "Oct 27, 2025",
            "amount": "₹18,450",
            "paid": "₹0",
            "balance": "₹18,450",
            "status": "🔴 Overdue",
            "payment_terms": "7 days",
            "items": "Fresh Tomatoes (200 kg)"
        },
        {
            "invoice_no": "INV-2025-0231",
            "customer": "Green Grocers",
            "date": "Oct 18, 2025",
            "due_date": "Nov 17, 2025",
            "amount": "₹45,200",
            "paid": "₹22,600",
            "balance": "₹22,600",
            "status": "🟡 Partial",
            "payment_terms": "30 days",
            "items": "Mixed Vegetables"
        },
        {
            "invoice_no": "INV-2025-0230",
            "customer": "Farm2Table",
            "date": "Oct 15, 2025",
            "due_date": "Oct 30, 2025",
            "amount": "₹67,800",
            "paid": "₹67,800",
            "balance": "₹0",
            "status": "✅ Paid",
            "payment_terms": "15 days",
            "items": "Organic Wheat, Seeds"
        }
    ]
    
    for invoice in invoices:
        expander_title = f"{invoice['status']} {invoice['invoice_no']} - {invoice['customer']} ({invoice['amount']})"
        with st.expander(expander_title, expanded=False):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown("**📄 Invoice Details**")
                st.markdown(f"Number: {invoice['invoice_no']}")
                st.markdown(f"Customer: {invoice['customer']}")
                st.markdown(f"Date: {invoice['date']}")
                st.markdown(f"Due Date: {invoice['due_date']}")
                st.markdown(f"Items: {invoice['items']}")
            
            with col2:
                st.markdown("**💰 Payment Details**")
                st.markdown(f"Amount: {invoice['amount']}")
                st.markdown(f"Paid: {invoice['paid']}")
                st.markdown(f"Balance: {invoice['balance']}")
                st.markdown(f"Terms: {invoice['payment_terms']}")
                
                if invoice['balance'] != "₹0":
                    paid_amt = float(invoice['paid'].replace('₹', '').replace(',', ''))
                    total_amt = float(invoice['amount'].replace('₹', '').replace(',', ''))
                    progress = (paid_amt / total_amt) if total_amt > 0 else 0
                    st.progress(progress)
            
            with col3:
                st.markdown("**⚡ Actions**")
                
                col_a, col_b = st.columns(2)
                with col_a:
                    if st.button(f"📄 View PDF", key=f"pdf_{invoice['invoice_no']}"):
                        st.info("Opening PDF...")
                    if st.button(f"💰 Payment", key=f"pay_{invoice['invoice_no']}"):
                        st.info("Recording payment...")
                with col_b:
                    if st.button(f"📧 Email", key=f"email_{invoice['invoice_no']}"):
                        st.success("Invoice emailed!")
                    if st.button(f"📱 Share", key=f"share_{invoice['invoice_no']}"):
                        st.info("Link generated")

# ========== TAB 2: CREATE INVOICE ==========
with tab2:
    st.subheader("➕ Create New Invoice")
    
    # Auto-generate invoice number
    invoice_no = f"INV-{datetime.now().year}-{random.randint(1000, 9999)}"
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**📋 Invoice Information**")
        
        edit_invoice_no = st.checkbox("Edit Invoice Number", value=False)
        if edit_invoice_no:
            invoice_no = st.text_input("Invoice Number", value=invoice_no)
        else:
            st.text_input("Invoice Number", value=invoice_no, disabled=True)
        invoice_date = st.date_input("Invoice Date", value=datetime.now())
        
        payment_terms = st.selectbox("Payment Terms", ["Immediate", "7 Days", "15 Days", "30 Days", "45 Days", "Custom"])
        
        if payment_terms == "Custom":
            custom_days = st.number_input("Days", 1, 365, 30)
            due_date = invoice_date + timedelta(days=custom_days)
        elif payment_terms == "Immediate":
            due_date = invoice_date
        else:
            days = int(payment_terms.split()[0])
            due_date = invoice_date + timedelta(days=days)
        
        st.date_input("Due Date", value=due_date, disabled=True)
    
    with col2:
        st.markdown("**👤 Customer Information**")
        
        customer_type = st.radio("Customer Type", ["Existing", "New"], horizontal=True)
        
        if customer_type == "Existing":
            customer = st.selectbox("Select Customer", [
                "FreshMart Retailers",
                "Agro Foods Ltd",
                "Organic Store",
                "Green Grocers",
                "Farm2Table"
            ])
        else:
            customer = st.text_input("Customer Name*")
            customer_email = st.text_input("Email")
            customer_phone = st.text_input("Phone")
            customer_address = st.text_area("Address", height=100)
    
    # Invoice items
    st.markdown("**📦 Invoice Items**")
    
    num_items = st.number_input("Number of Items", 1, 20, 1)
    
    items = []
    total_amount = 0
    
    for i in range(num_items):
        st.markdown(f"**Item {i+1}**")
        col1, col2, col3, col4, col5 = st.columns([3, 1, 1, 1, 2])
        
        with col1:
            item_desc = st.text_input(f"Description", placeholder="e.g., Organic Wheat", key=f"desc_{i}")
        with col2:
            quantity = st.number_input(f"Qty", min_value=0.0, value=100.0, key=f"qty_{i}")
        with col3:
            unit = st.selectbox(f"Unit", ["kg", "liters", "pcs"], key=f"unit_{i}")
        with col4:
            rate = st.number_input(f"Rate (₹)", min_value=0.0, value=50.0, key=f"rate_{i}")
        with col5:
            amount = quantity * rate
            st.metric(f"Amount", f"₹{amount:,.0f}")
            total_amount += amount
        
        items.append({
            "description": item_desc,
            "quantity": quantity,
            "unit": unit,
            "rate": rate,
            "amount": amount
        })
    
    st.markdown("---")
    
    # Additional charges
    col1, col2, col3 = st.columns(3)
    
    with col1:
        shipping = st.number_input("Shipping Charges (₹)", min_value=0.0, value=0.0)
    with col2:
        tax_rate = st.number_input("Tax Rate (%)", min_value=0.0, max_value=100.0, value=0.0)
    with col3:
        discount = st.number_input("Discount (₹)", min_value=0.0, value=0.0)
    
    # Calculate totals
    subtotal = total_amount
    tax_amount = (subtotal + shipping) * (tax_rate / 100)
    grand_total = subtotal + shipping + tax_amount - discount
    
    # Summary
    st.markdown("**💰 Invoice Summary**")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Subtotal", f"₹{subtotal:,.0f}")
    with col2:
        st.metric("Tax", f"₹{tax_amount:,.0f}")
    with col3:
        st.metric("Shipping", f"₹{shipping:,.0f}")
    with col4:
        st.metric("Total", f"₹{grand_total:,.0f}")
    
    # Notes
    notes = st.text_area("Notes/Terms", placeholder="Payment terms, bank details, additional notes...", height=100)
    
    # Actions
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("💾 Save as Draft", use_container_width=True):
            st.success("Invoice saved as draft")
    with col2:
        if st.button("📄 Generate PDF", use_container_width=True):
            st.success("PDF generated")
    with col3:
        if st.button("📤 Create & Send", type="primary", use_container_width=True):
            st.success("✅ Invoice created and sent!")
            st.balloons()

# ========== TAB 3: PAYMENTS ==========
with tab3:
    st.subheader("💰 Payment Management")
    
    # Quick actions
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("➕ Record Payment", type="primary", use_container_width=True):
            st.session_state.show_payment_form = True
    with col2:
        if st.button("📊 Payment Report", use_container_width=True):
            st.info("Generating report...")
    with col3:
        if st.button("📧 Send Reminders", use_container_width=True):
            st.success("Reminders sent!")
    
    # Payment recording form
    if st.session_state.get('show_payment_form', False):
        with st.expander("💰 Record Payment", expanded=True):
            col1, col2 = st.columns(2)
            
            with col1:
                invoice_select = st.selectbox("Select Invoice", [
                    "INV-2025-0234 - FreshMart (₹1,15,000)",
                    "INV-2025-0232 - Organic Store (₹18,450)",
                    "INV-2025-0231 - Green Grocers (₹22,600)"
                ])
                
                payment_date = st.date_input("Payment Date", value=datetime.now())
                amount = st.number_input("Amount Received (₹)", min_value=0.0, value=0.0)
            
            with col2:
                payment_method = st.selectbox("Payment Method", [
                    "Bank Transfer",
                    "Cash",
                    "Cheque",
                    "UPI",
                    "Credit Card",
                    "Other"
                ])
                
                reference = st.text_input("Reference/Transaction ID")
                notes = st.text_area("Notes", placeholder="Any additional details...")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("💾 Record Payment", type="primary"):
                    st.success("✅ Payment recorded successfully!")
                    st.session_state.show_payment_form = False
                    st.rerun()
            with col2:
                if st.button("❌ Cancel"):
                    st.session_state.show_payment_form = False
                    st.rerun()
    
    st.markdown("---")
    
    # Recent payments
    st.markdown("##### 📋 Recent Payments")
    
    payments = pd.DataFrame({
        'Date': ['Oct 25, 2025', 'Oct 22, 2025', 'Oct 20, 2025', 'Oct 18, 2025', 'Oct 15, 2025'],
        'Invoice': ['INV-0233', 'INV-0230', 'INV-0231', 'INV-0228', 'INV-0225'],
        'Customer': ['Agro Foods', 'Farm2Table', 'Green Grocers', 'FreshMart', 'Organic Store'],
        'Amount': ['₹28,500', '₹67,800', '₹22,600', '₹1,15,000', '₹45,200'],
        'Method': ['Bank Transfer', 'UPI', 'Cash', 'Bank Transfer', 'Cheque'],
        'Status': ['✅ Cleared', '✅ Cleared', '⏳ Pending', '✅ Cleared', '✅ Cleared']
    })
    
    st.dataframe(payments, use_container_width=True, hide_index=True)
    
    # Outstanding payments
    st.markdown("##### ⏰ Outstanding Payments")
    
    outstanding = pd.DataFrame({
        'Invoice': ['INV-2025-0234', 'INV-2025-0232', 'INV-2025-0231'],
        'Customer': ['FreshMart Retailers', 'Organic Store', 'Green Grocers'],
        'Amount': ['₹1,15,000', '₹18,450', '₹22,600'],
        'Due Date': ['Nov 24, 2025', 'Oct 27, 2025', 'Nov 17, 2025'],
        'Days Overdue': ['-', '1 day', '-'],
        'Status': ['⏰ Due Soon', '🔴 Overdue', '🟢 On Track'],
        'Action': ['Reminder', 'Follow-up', 'Monitor']
    })
    
    st.dataframe(outstanding, use_container_width=True, hide_index=True)

# ========== TAB 4: REPORTS ==========
with tab4:
    st.subheader("📊 Financial Reports & Analytics")
    
    # Report period selector
    col1, col2, col3 = st.columns(3)
    with col1:
        report_period = st.selectbox("Report Period", ["This Month", "Last Month", "This Quarter", "This Year", "Custom"])
    with col2:
        report_type = st.selectbox("Report Type", ["Summary", "Detailed", "Customer-wise", "Product-wise"])
    with col3:
        if st.button("📥 Download Report", type="primary"):
            st.success("Report downloaded!")
    
    st.markdown("---")
    
    # Financial overview
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Invoiced", "₹8,45,680")
    with col2:
        st.metric("Total Received", "₹7,12,400")
    with col3:
        st.metric("Outstanding", "₹1,33,280")
    with col4:
        st.metric("Collection Rate", "84.2%")
    
    st.markdown("---")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("##### 📈 Monthly Revenue Trend")
        
        months = ['May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct']
        invoiced = [650000, 720000, 780000, 815000, 790000, 845680]
        received = [580000, 690000, 750000, 780000, 765000, 712400]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=months, y=invoiced, mode='lines+markers',
            name='Invoiced', line=dict(color='#14b8a6', width=3)
        ))
        fig.add_trace(go.Scatter(
            x=months, y=received, mode='lines+markers',
            name='Received', line=dict(color='#10b981', width=3)
        ))
        
        fig.update_layout(
            xaxis_title="Month",
            yaxis_title="Amount (₹)",
            height=300,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(30,41,59,0.5)',
            font=dict(color='#f0fdf4')
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("##### 💰 Revenue by Customer")
        
        customers = ['FreshMart', 'Agro Foods', 'Organic Store', 'Green Grocers', 'Others']
        revenue = [285000, 195000, 142000, 118000, 105680]
        
        fig = go.Figure(data=[go.Pie(
            labels=customers,
            values=revenue,
            hole=0.4,
            marker=dict(colors=['#14b8a6', '#10b981', '#06b6d4', '#0ea5e9', '#6366f1'])
        )])
        
        fig.update_layout(
            height=300,
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#f0fdf4')
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Aging report
    st.markdown("##### ⏰ Accounts Receivable Aging")
    
    aging = pd.DataFrame({
        'Age Bracket': ['Current (0-30 days)', '31-60 days', '61-90 days', '91+ days'],
        'Number of Invoices': [8, 3, 1, 1],
        'Amount': ['₹1,05,000', '₹22,600', '₹5,680', '₹0'],
        'Percentage': ['78.8%', '17.0%', '4.2%', '0%']
    })
    
    st.dataframe(aging, use_container_width=True, hide_index=True)

# ========== TAB 5: SETTINGS ==========
with tab5:
    st.subheader("⚙️ Billing Settings")
    
    # Company information
    st.markdown("##### 🏢 Company Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        company_name = st.text_input("Company Name", value="Green Valley Farms")
        company_address = st.text_area("Address", value="Farm Road, Village, District", height=100)
        company_email = st.text_input("Email", value="billing@greenvalley.com")
    
    with col2:
        company_phone = st.text_input("Phone", value="+91 98765 43210")
        gstin = st.text_input("GSTIN", value="22AAAAA0000A1Z5")
        pan = st.text_input("PAN", value="AAAAA0000A")
        
        logo_upload = st.file_uploader("Company Logo", type=['jpg', 'png'])
    
    # Bank details
    st.markdown("##### 🏦 Bank Details")
    
    col1, col2 = st.columns(2)
    
    with col1:
        bank_name = st.text_input("Bank Name", value="State Bank of India")
        account_number = st.text_input("Account Number", type="password")
    
    with col2:
        ifsc = st.text_input("IFSC Code", value="SBIN0001234")
        upi_id = st.text_input("UPI ID", value="greenvalley@upi")
    
    # Invoice preferences
    st.markdown("##### 📄 Invoice Preferences")
    
    col1, col2 = st.columns(2)
    
    with col1:
        invoice_prefix = st.text_input("Invoice Prefix", value="INV")
        auto_numbering = st.checkbox("Auto-generate Invoice Numbers", value=True)
        
        default_payment_terms = st.selectbox("Default Payment Terms", ["7 Days", "15 Days", "30 Days", "45 Days"])
    
    with col2:
        include_tax = st.checkbox("Include Tax by Default", value=True)
        if include_tax:
            default_tax_rate = st.number_input("Default Tax Rate (%)", 0.0, 100.0, 18.0)
        
        auto_reminder = st.checkbox("Send Automatic Payment Reminders", value=True)
        if auto_reminder:
            reminder_days = st.number_input("Days Before Due Date", 1, 30, 3)
    
    # Notification settings
    st.markdown("##### 🔔 Notifications")
    
    notify_new_payment = st.checkbox("Notify on New Payment", value=True)
    notify_overdue = st.checkbox("Notify on Overdue Invoices", value=True)
    notify_email = st.text_input("Notification Email", value="accounts@greenvalley.com")
    
    if st.button("💾 Save Settings", type="primary"):
        st.success("✅ Billing settings saved successfully!")

# ============================================================================
# SIDEBAR
# ============================================================================

with st.sidebar:
    st.markdown("### 🧾 Invoice & Billing")
    st.markdown("---")
    
    # Quick Stats
    st.markdown("#### 📊 Overview")
    st.metric("Total Invoiced", "₹8.45L")
    st.metric("Received", "₹7.12L")
    st.metric("Pending", "₹1.33L")
    
    st.markdown("---")
    
    # Status Distribution
    st.markdown("#### 📋 Invoice Status")
    st.metric("Paid", "8")
    st.metric("Pending", "5")
    st.metric("Overdue", "3")
    
    st.markdown("---")
    
    # Collection Rate
    st.markdown("#### 💰 Collection")
    st.metric("Rate", "84.2%")
    st.progress(0.842)
    
    st.markdown("---")
    
    # Back to home
    if st.button(f"🏠 {t('Back Home')}", use_container_width=True):
        st.switch_page("Home.py")

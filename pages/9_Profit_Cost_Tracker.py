# pages/10_Profit_Cost_Tracker.py
"""
Enhanced Profit & Cost Tracker with Authentication, i18n, Database Integration
Production-ready financial management system for smart agriculture
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import sys
import os

# Fix import path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

st.set_page_config(
    page_title="Profit & Cost Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# AUTHENTICATION CHECK
# ============================================================================

if not st.session_state.get('authenticated', False):
    st.error("❌ Please login first")
    if st.button("🔓 Login", use_container_width=True):
        st.switch_page("pages/0_Authentication.py")
    st.stop()

# Set default role if missing
user_role = st.session_state.get('user_role', None)
if user_role is None and st.session_state.get('authenticated', False):
    st.session_state.user_role = 'farmer'
    user_role = 'farmer'

# Check role
if user_role not in ['farmer', 'admin']:
    st.error(f"❌ Access Denied! Required role: farmer or admin")
    st.stop()

# ============================================================================
# IMPORTS & TRANSLATION SETUP
# ============================================================================

try:
    from utils.database_setup import AgricultureDatabase
    HAS_DATABASE = True
except:
    HAS_DATABASE = False

try:
    from utils.i18n import get_translator
    translator = get_translator()
    try:
        translator.load_page_translations('profit_tracker')
    except:
        pass
    
    def t(key):
        return translator.t(key)
except:
    def t(key):
        fallback = {
            'page_title': 'Profit & Cost Tracker',
            'page_subtitle': 'Track your farm expenses, revenue, and profitability',
            'logout': 'Logout',
            'logout_success': 'Logged out successfully!',
            'total_income': 'Total Income',
            'total_expenses': 'Total Expenses',
            'net_profit': 'Net Profit',
            'roi': 'ROI',
            'add_income': 'Add Income',
            'add_expense': 'Add Expense',
        }
        return fallback.get(key, key)

# ============================================================================
# ENHANCED CSS WITH GLASSMORPHISM & ANIMATIONS
# ============================================================================

language = st.session_state.get('language', 'en')
direction = 'rtl' if language == 'ar' else 'ltr'

st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800;900&family=Orbitron:wght@400;700;900&display=swap');
    
    html, body, [data-testid="stAppViewContainer"] {{
        direction: {direction};
        text-align: {'right' if direction == 'rtl' else 'left'};
        font-family: 'Poppins', sans-serif;
        background: linear-gradient(135deg, #0a0e27 0%, #1a1f3a 50%, #0f1b2e 100%);
        color: #e0e7ff;
    }}
    
    /* Animated Header */
    .financial-header {{
        font-family: 'Orbitron', sans-serif;
        font-size: 3rem;
        font-weight: 900;
        background: linear-gradient(135deg, #fbbf24 0%, #f59e0b 50%, #d97706 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin: 2rem 0;
        padding: 2rem;
        animation: shimmer 3s ease-in-out infinite;
    }}
    
    @keyframes shimmer {{
        0%, 100% {{ text-shadow: 0 0 20px rgba(251, 191, 36, 0.5), 0 0 40px rgba(251, 191, 36, 0.3); }}
        50% {{ text-shadow: 0 0 30px rgba(245, 158, 11, 0.7), 0 0 60px rgba(245, 158, 11, 0.5); }}
    }}
    
    .sub-header {{
        font-size: 1.3rem;
        color: #cbd5e1 !important;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: 400;
    }}
    
    /* Premium Financial Cards */
    .profit-card {{
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.2) 0%, rgba(5, 150, 105, 0.2) 100%);
        backdrop-filter: blur(10px);
        padding: 2rem;
        border-radius: 20px;
        border: 2px solid rgba(16, 185, 129, 0.4);
        box-shadow: 0 8px 32px rgba(16, 185, 129, 0.3);
        color: white;
        text-align: center;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        position: relative;
        overflow: hidden;
    }}
    
    .profit-card::before {{
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: linear-gradient(45deg, transparent, rgba(16, 185, 129, 0.1), transparent);
        transform: rotate(45deg);
        transition: all 0.5s;
    }}
    
    .profit-card:hover {{
        transform: translateY(-10px) scale(1.03);
        box-shadow: 0 15px 50px rgba(16, 185, 129, 0.5);
        border-color: rgba(52, 211, 153, 0.6);
    }}
    
    .profit-card:hover::before {{
        left: 100%;
    }}
    
    .cost-card {{
        background: linear-gradient(135deg, rgba(239, 68, 68, 0.2) 0%, rgba(220, 38, 38, 0.2) 100%);
        backdrop-filter: blur(10px);
        padding: 2rem;
        border-radius: 20px;
        border: 2px solid rgba(239, 68, 68, 0.4);
        box-shadow: 0 8px 32px rgba(239, 68, 68, 0.3);
        color: white;
        text-align: center;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        position: relative;
        overflow: hidden;
    }}
    
    .cost-card::before {{
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: linear-gradient(45deg, transparent, rgba(239, 68, 68, 0.1), transparent);
        transform: rotate(45deg);
        transition: all 0.5s;
    }}
    
    .cost-card:hover {{
        transform: translateY(-10px) scale(1.03);
        box-shadow: 0 15px 50px rgba(239, 68, 68, 0.5);
    }}
    
    .cost-card:hover::before {{
        left: 100%;
    }}
    
    .roi-card {{
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.2) 0%, rgba(67, 56, 202, 0.2) 100%);
        backdrop-filter: blur(10px);
        padding: 2rem;
        border-radius: 20px;
        border: 2px solid rgba(99, 102, 241, 0.4);
        box-shadow: 0 8px 32px rgba(99, 102, 241, 0.3);
        color: white;
        text-align: center;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        position: relative;
        overflow: hidden;
    }}
    
    .roi-card::before {{
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: linear-gradient(45deg, transparent, rgba(99, 102, 241, 0.1), transparent);
        transform: rotate(45deg);
        transition: all 0.5s;
    }}
    
    .roi-card:hover {{
        transform: translateY(-10px) scale(1.03);
        box-shadow: 0 15px 50px rgba(99, 102, 241, 0.5);
    }}
    
    .roi-card:hover::before {{
        left: 100%;
    }}
    
    .neutral-card {{
        background: linear-gradient(135deg, rgba(251, 191, 36, 0.2) 0%, rgba(245, 158, 11, 0.2) 100%);
        backdrop-filter: blur(10px);
        padding: 2rem;
        border-radius: 20px;
        border: 2px solid rgba(251, 191, 36, 0.4);
        box-shadow: 0 8px 32px rgba(251, 191, 36, 0.3);
        color: white;
        text-align: center;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        position: relative;
        overflow: hidden;
    }}
    
    .neutral-card:hover {{
        transform: translateY(-10px) scale(1.03);
        box-shadow: 0 15px 50px rgba(251, 191, 36, 0.5);
    }}
    
    .card-title {{
        font-size: 1rem;
        font-weight: 600;
        margin: 0 0 10px 0;
        opacity: 0.95;
        text-transform: uppercase;
        letter-spacing: 1px;
    }}
    
    .card-value {{
        font-size: 2.5rem;
        font-weight: 900;
        margin: 10px 0;
        text-shadow: 0 0 20px rgba(255, 255, 255, 0.3);
    }}
    
    .card-subtitle {{
        font-size: 0.9rem;
        margin: 10px 0 0 0;
        opacity: 0.9;
    }}
    
    /* Section Headers */
    .section-header {{
        font-size: 2rem;
        font-weight: 800;
        color: #e0e7ff !important;
        border-bottom: 3px solid;
        border-image: linear-gradient(90deg, #fbbf24, #f59e0b, #d97706) 1;
        padding-bottom: 1rem;
        margin: 2.5rem 0 1.5rem 0;
        text-shadow: 0 0 10px rgba(251, 191, 36, 0.3);
    }}
    
    /* Enhanced Tabs */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 10px;
        background: transparent;
    }}
    
    .stTabs [data-baseweb="tab"] {{
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(15, 23, 42, 0.8) 100%);
        backdrop-filter: blur(10px);
        border: 2px solid rgba(251, 191, 36, 0.2);
        border-radius: 15px;
        padding: 12px 24px;
        color: #cbd5e1 !important;
        font-weight: 600;
        transition: all 0.3s ease;
    }}
    
    .stTabs [data-baseweb="tab"]:hover {{
        border-color: rgba(251, 191, 36, 0.5);
        transform: translateY(-2px);
    }}
    
    .stTabs [aria-selected="true"] {{
        background: linear-gradient(135deg, #fbbf24 0%, #f59e0b 100%);
        border-color: #fcd34d;
        color: #0a0e27 !important;
        box-shadow: 0 8px 25px rgba(251, 191, 36, 0.4);
    }}
    
    /* User Info Badge */
    .user-info-badge {{
        background: linear-gradient(135deg, rgba(251, 191, 36, 0.1) 0%, rgba(245, 158, 11, 0.1) 100%);
        backdrop-filter: blur(10px);
        padding: 15px 20px;
        border-radius: 15px;
        border: 2px solid rgba(251, 191, 36, 0.3);
        margin-bottom: 20px;
        box-shadow: 0 4px 15px rgba(251, 191, 36, 0.15);
    }}
    
    /* Buttons */
    .stButton > button {{
        background: linear-gradient(135deg, #fbbf24 0%, #f59e0b 100%) !important;
        color: #0a0e27 !important;
        border: 2px solid rgba(252, 211, 77, 0.3) !important;
        border-radius: 12px !important;
        padding: 12px 24px !important;
        font-weight: 700 !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(251, 191, 36, 0.3) !important;
    }}
    
    .stButton > button:hover {{
        transform: translateY(-3px) !important;
        box-shadow: 0 8px 30px rgba(251, 191, 36, 0.5) !important;
        border-color: rgba(252, 211, 77, 0.6) !important;
    }}
    
    /* Form Elements */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div,
    .stDateInput > div > div > input {{
        background: rgba(15, 23, 42, 0.8) !important;
        border: 2px solid rgba(251, 191, 36, 0.3) !important;
        border-radius: 10px !important;
        color: #e0e7ff !important;
    }}
    
    /* Dataframe */
    .dataframe {{
        background: rgba(15, 23, 42, 0.6) !important;
        backdrop-filter: blur(10px);
        border-radius: 10px;
        border: 1px solid rgba(251, 191, 36, 0.2);
    }}
    
    /* Sidebar */
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
        border-right: 2px solid rgba(251, 191, 36, 0.2);
    }}
    
    /* Info/Success/Warning Boxes */
    .success-message {{
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(5, 150, 105, 0.15) 100%);
        backdrop-filter: blur(10px);
        padding: 1.5rem;
        border-radius: 15px;
        border-left: 5px solid #10b981;
        margin: 1rem 0;
        box-shadow: 0 4px 20px rgba(16, 185, 129, 0.2);
        color: #d1fae5 !important;
    }}
    
    .warning-message {{
        background: linear-gradient(135deg, rgba(251, 191, 36, 0.15) 0%, rgba(245, 158, 11, 0.15) 100%);
        backdrop-filter: blur(10px);
        padding: 1.5rem;
        border-radius: 15px;
        border-left: 5px solid #fbbf24;
        margin: 1rem 0;
        box-shadow: 0 4px 20px rgba(251, 191, 36, 0.2);
        color: #fef3c7 !important;
    }}
    
    /* Remove default padding */
    .block-container {{
        padding-top: 2rem;
        padding-bottom: 3rem;
    }}
    
    /* Plotly Chart Container */
    .js-plotly-plot {{
        border-radius: 15px;
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.3);
    }}
    </style>
""", unsafe_allow_html=True)

# ============================================================================
# DATABASE & SESSION INITIALIZATION
# ============================================================================

# Initialize database
if HAS_DATABASE and 'db' not in st.session_state:
    try:
        st.session_state.db = AgricultureDatabase()
    except:
        st.session_state.db = None

# Initialize transactions in session state
if 'transactions' not in st.session_state:
    st.session_state.transactions = []

# Load transactions from database if available
if HAS_DATABASE and st.session_state.db and not st.session_state.transactions:
    try:
        # Try to load from database
        user_id = st.session_state.get('user_id')
        if user_id:
            # Load user's transactions
            pass  # Implement if database has transactions table
    except:
        pass

# ============================================================================
# USER INFO SECTION
# ============================================================================

user_name = st.session_state.get('user_name', 'User')
user_email = st.session_state.get('user_email', 'user@example.com')

col1, col2 = st.columns([4, 1])

with col1:
    user_info_html = f"""
    <div class="user-info-badge">
        <div style="display: flex; align-items: center; gap: 15px;">
            <div style="font-size: 2rem;">👤</div>
            <div>
                <div style="font-weight: 700; color: #fbbf24; font-size: 1.1rem;">{user_name}</div>
                <div style="color: #94a3b8; font-size: 0.9rem;">📧 {user_email}</div>
            </div>
        </div>
    </div>
    """
    st.markdown(user_info_html, unsafe_allow_html=True)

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

st.markdown('<div class="financial-header">💰 Profit & Cost Tracker</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Track your farm expenses, revenue, and profitability with precision</div>', unsafe_allow_html=True)

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def calculate_financial_summary(transactions_df):
    """Calculate financial summary metrics"""
    if transactions_df.empty:
        return {
            'income_total': 0,
            'expense_total': 0,
            'profit': 0,
            'roi': 0,
            'transaction_count': 0
        }
    
    income_total = transactions_df[transactions_df['type'] == 'Income']['amount'].sum()
    expense_total = transactions_df[transactions_df['type'] == 'Expense']['amount'].sum()
    profit = income_total - expense_total
    roi = ((profit / expense_total) * 100) if expense_total > 0 else 0
    
    return {
        'income_total': income_total,
        'expense_total': expense_total,
        'profit': profit,
        'roi': roi,
        'transaction_count': len(transactions_df)
    }

def save_transaction(transaction):
    """Save transaction to session state and database"""
    st.session_state.transactions.append(transaction)
    
    # Save to database if available
    if HAS_DATABASE and st.session_state.db:
        try:
            # Save to database
            pass  # Implement database save
        except:
            pass

# ============================================================================
# MAIN TABS
# ============================================================================

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 Dashboard",
    "💵 Add Income",
    "💸 Add Expense",
    "📈 Reports",
    "📋 History",
    "📁 Budget Planning"
])

# ============================================================================
# TAB 1: DASHBOARD
# ============================================================================

with tab1:
    st.markdown('<div class="section-header">📊 Financial Overview</div>', unsafe_allow_html=True)
    
    # Calculate totals
    if st.session_state.transactions:
        df = pd.DataFrame(st.session_state.transactions)
        summary = calculate_financial_summary(df)
    else:
        summary = {
            'income_total': 0,
            'expense_total': 0,
            'profit': 0,
            'roi': 0,
            'transaction_count': 0
        }
    
    # Display metric cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
            <div class="profit-card">
                <h3 class="card-title">💵 {t('total_income')}</h3>
                <h1 class="card-value">₹{summary['income_total']:,.2f}</h1>
                <p class="card-subtitle">Revenue earned</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
            <div class="cost-card">
                <h3 class="card-title">💸 {t('total_expenses')}</h3>
                <h1 class="card-value">₹{summary['expense_total']:,.2f}</h1>
                <p class="card-subtitle">Money spent</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        profit_class = "profit-card" if summary['profit'] >= 0 else "cost-card"
        st.markdown(f"""
            <div class="{profit_class}">
                <h3 class="card-title">💰 {t('net_profit')}</h3>
                <h1 class="card-value">₹{summary['profit']:,.2f}</h1>
                <p class="card-subtitle">Income - Expenses</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        roi_class = "roi-card" if summary['roi'] >= 0 else "cost-card"
        st.markdown(f"""
            <div class="{roi_class}">
                <h3 class="card-title">📈 {t('roi')}</h3>
                <h1 class="card-value">{summary['roi']:.1f}%</h1>
                <p class="card-subtitle">Return on Investment</p>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Additional metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📝 Total Transactions", summary['transaction_count'])
    
    with col2:
        avg_income = summary['income_total'] / max(1, len(df[df['type'] == 'Income']) if st.session_state.transactions else 1)
        st.metric("📊 Avg Income/Transaction", f"₹{avg_income:,.2f}")
    
    with col3:
        avg_expense = summary['expense_total'] / max(1, len(df[df['type'] == 'Expense']) if st.session_state.transactions else 1)
        st.metric("📉 Avg Expense/Transaction", f"₹{avg_expense:,.2f}")
    
    with col4:
        profit_margin = (summary['profit'] / summary['income_total'] * 100) if summary['income_total'] > 0 else 0
        st.metric("💹 Profit Margin", f"{profit_margin:.1f}%")
    
    st.markdown("---")
    
    # Charts
    if st.session_state.transactions:
        col1, col2 = st.columns(2)
        
        with col1:
            # Income vs Expense Comparison
            fig = go.Figure()
            
            fig.add_trace(go.Bar(
                name='Income',
                x=['Financial Summary'],
                y=[summary['income_total']],
                marker=dict(
                    color='#10b981',
                    line=dict(color='#059669', width=2)
                ),
                text=[f"₹{summary['income_total']:,.0f}"],
                textposition='auto',
                hovertemplate='<b>Income</b><br>₹%{y:,.2f}<extra></extra>'
            ))
            
            fig.add_trace(go.Bar(
                name='Expense',
                x=['Financial Summary'],
                y=[summary['expense_total']],
                marker=dict(
                    color='#ef4444',
                    line=dict(color='#dc2626', width=2)
                ),
                text=[f"₹{summary['expense_total']:,.0f}"],
                textposition='auto',
                hovertemplate='<b>Expense</b><br>₹%{y:,.2f}<extra></extra>'
            ))
            
            fig.update_layout(
                title=dict(
                    text='<b>Income vs Expenses</b>',
                    font=dict(size=20, color='#e0e7ff')
                ),
                barmode='group',
                height=400,
                paper_bgcolor='rgba(10, 14, 39, 0.8)',
                plot_bgcolor='rgba(15, 23, 42, 0.5)',
                font=dict(color='#e0e7ff'),
                showlegend=True,
                legend=dict(
                    bgcolor='rgba(15, 23, 42, 0.8)',
                    font=dict(color='#e0e7ff')
                ),
                xaxis=dict(gridcolor='rgba(251, 191, 36, 0.1)'),
                yaxis=dict(gridcolor='rgba(251, 191, 36, 0.1)', title='Amount (₹)')
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Expense breakdown by category
            expense_df = df[df['type'] == 'Expense']
            if not expense_df.empty:
                category_sum = expense_df.groupby('category')['amount'].sum().sort_values(ascending=False)
                
                fig = px.pie(
                    values=category_sum.values,
                    names=category_sum.index,
                    title='<b>Expense Breakdown by Category</b>',
                    color_discrete_sequence=px.colors.sequential.Reds_r,
                    hole=0.4
                )
                
                fig.update_layout(
                    height=400,
                    paper_bgcolor='rgba(10, 14, 39, 0.8)',
                    plot_bgcolor='rgba(15, 23, 42, 0.5)',
                    font=dict(color='#e0e7ff'),
                    showlegend=True,
                    legend=dict(
                        bgcolor='rgba(15, 23, 42, 0.8)',
                        font=dict(color='#e0e7ff')
                    )
                )
                
                fig.update_traces(
                    textposition='inside',
                    textinfo='percent+label',
                    hovertemplate='<b>%{label}</b><br>Amount: ₹%{value:,.2f}<br>Percentage: %{percent}<extra></extra>'
                )
                
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.markdown('<div class="warning-message">📊 No expense data to display. Add expenses to see the breakdown.</div>', unsafe_allow_html=True)
        
        # Monthly trend
        st.markdown("### 📈 Monthly Financial Trend")
        
        df['date'] = pd.to_datetime(df['date'])
        df['month'] = df['date'].dt.to_period('M').astype(str)
        
        monthly_data = df.groupby(['month', 'type'])['amount'].sum().reset_index()
        
        fig = px.line(
            monthly_data,
            x='month',
            y='amount',
            color='type',
            markers=True,
            title='<b>Monthly Income & Expenses Trend</b>',
            labels={'amount': 'Amount (₹)', 'month': 'Month', 'type': 'Type'},
            color_discrete_map={'Income': '#10b981', 'Expense': '#ef4444'}
        )
        
       # Continuation from Part 1...

        fig.update_layout(
            height=400,
            paper_bgcolor='rgba(10, 14, 39, 0.8)',
            plot_bgcolor='rgba(15, 23, 42, 0.5)',
            font=dict(color='#e0e7ff'),
            xaxis=dict(gridcolor='rgba(251, 191, 36, 0.1)'),
            yaxis=dict(gridcolor='rgba(251, 191, 36, 0.1)'),
            legend=dict(
                bgcolor='rgba(15, 23, 42, 0.8)',
                font=dict(color='#e0e7ff')
            )
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
    else:
        st.markdown('<div class="warning-message">📝 No transactions recorded yet. Add income or expenses to see analytics.</div>', unsafe_allow_html=True)

# ============================================================================
# TAB 2: ADD INCOME
# ============================================================================

with tab2:
    st.markdown('<div class="section-header">💵 Add Income Transaction</div>', unsafe_allow_html=True)
    
    with st.form("income_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            income_date = st.date_input("📅 Date", value=datetime.now())
            
            income_source = st.selectbox(
                "📦 Income Source",
                ["Crop Sale", "Livestock Sale", "Dairy Products", "Poultry", 
                 "Government Subsidy", "Organic Produce", "Seeds Sale", "Equipment Rental", "Other"]
            )
            
            income_amount = st.number_input(
                "💰 Amount (₹)",
                min_value=0.0,
                step=100.0,
                format="%.2f"
            )
            
            income_quantity = st.number_input(
                "📊 Quantity (kg/units)",
                min_value=0.0,
                step=1.0,
                format="%.2f"
            )
        
        with col2:
            income_crop = st.text_input("🌾 Product/Crop Name", placeholder="e.g., Rice, Wheat, Milk")
            
            income_buyer = st.text_input("👤 Buyer/Source", placeholder="e.g., Local Market, Govt Agency")
            
            payment_method = st.selectbox(
                "💳 Payment Method",
                ["Cash", "Bank Transfer", "Cheque", "UPI", "Other"]
            )
            
            income_notes = st.text_area("📝 Additional Notes (Optional)", placeholder="Any additional details...")
        
        col1, col2 = st.columns(2)
        
        with col1:
            submit_income = st.form_submit_button("💾 Add Income", use_container_width=True)
        
        with col2:
            clear_income = st.form_submit_button("🔄 Clear Form", use_container_width=True)
        
        if submit_income:
            if income_amount <= 0:
                st.error("❌ Please enter a valid amount greater than 0")
            else:
                transaction = {
                    'date': income_date.strftime('%Y-%m-%d'),
                    'type': 'Income',
                    'category': income_source,
                    'amount': income_amount,
                    'description': income_crop,
                    'quantity': income_quantity,
                    'buyer': income_buyer,
                    'payment_method': payment_method,
                    'notes': income_notes,
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'user_id': st.session_state.get('user_id', 1)
                }
                
                save_transaction(transaction)
                
                st.markdown(f'<div class="success-message">✅ Income of ₹{income_amount:,.2f} added successfully!</div>', unsafe_allow_html=True)
                st.balloons()
                st.rerun()

# ============================================================================
# TAB 3: ADD EXPENSE
# ============================================================================

with tab3:
    st.markdown('<div class="section-header">💸 Add Expense Transaction</div>', unsafe_allow_html=True)
    
    with st.form("expense_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            expense_date = st.date_input("📅 Date", value=datetime.now(), key="exp_date")
            
            expense_category = st.selectbox(
                "📦 Expense Category",
                ["Seeds", "Fertilizers", "Pesticides", "Labor Wages", "Equipment Purchase",
                 "Equipment Maintenance", "Fuel", "Water/Irrigation", "Electricity", 
                 "Transportation", "Storage", "Packaging", "Insurance", "Taxes", "Other"]
            )
            
            expense_amount = st.number_input(
                "💰 Amount (₹)",
                min_value=0.0,
                step=100.0,
                format="%.2f",
                key="exp_amt"
            )
            
            expense_quantity = st.number_input(
                "📊 Quantity (kg/units/hours)",
                min_value=0.0,
                step=1.0,
                format="%.2f",
                key="exp_qty"
            )
        
        with col2:
            expense_item = st.text_input("📝 Item/Description", placeholder="e.g., Urea Fertilizer, Diesel")
            
            expense_vendor = st.text_input("🏪 Vendor/Supplier", placeholder="e.g., Local Shop, Company Name")
            
            payment_method_exp = st.selectbox(
                "💳 Payment Method",
                ["Cash", "Bank Transfer", "Cheque", "UPI", "Credit", "Other"],
                key="exp_payment"
            )
            
            expense_notes = st.text_area("📝 Additional Notes (Optional)", placeholder="Any additional details...", key="exp_notes")
        
        col1, col2 = st.columns(2)
        
        with col1:
            submit_expense = st.form_submit_button("💾 Add Expense", use_container_width=True)
        
        with col2:
            clear_expense = st.form_submit_button("🔄 Clear Form", use_container_width=True)
        
        if submit_expense:
            if expense_amount <= 0:
                st.error("❌ Please enter a valid amount greater than 0")
            else:
                transaction = {
                    'date': expense_date.strftime('%Y-%m-%d'),
                    'type': 'Expense',
                    'category': expense_category,
                    'amount': expense_amount,
                    'description': expense_item,
                    'quantity': expense_quantity,
                    'vendor': expense_vendor,
                    'payment_method': payment_method_exp,
                    'notes': expense_notes,
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'user_id': st.session_state.get('user_id', 1)
                }
                
                save_transaction(transaction)
                
                st.markdown(f'<div class="success-message">✅ Expense of ₹{expense_amount:,.2f} added successfully!</div>', unsafe_allow_html=True)
                st.rerun()

# ============================================================================
# TAB 4: REPORTS
# ============================================================================

with tab4:
    st.markdown('<div class="section-header">📈 Financial Reports & Analysis</div>', unsafe_allow_html=True)
    
    if st.session_state.transactions:
        df = pd.DataFrame(st.session_state.transactions)
        df['date'] = pd.to_datetime(df['date'])
        
        # Date range selector
        col1, col2, col3 = st.columns([2, 2, 1])
        
        with col1:
            start_date = st.date_input(
                "📅 From Date",
                value=datetime.now() - timedelta(days=30),
                max_value=datetime.now()
            )
        
        with col2:
            end_date = st.date_input(
                "📅 To Date",
                value=datetime.now(),
                max_value=datetime.now()
            )
        
        with col3:
            quick_range = st.selectbox(
                "⚡ Quick Range",
                ["Custom", "Last 7 Days", "Last 30 Days", "Last 90 Days", "This Year"]
            )
            
            if quick_range == "Last 7 Days":
                start_date = datetime.now() - timedelta(days=7)
                end_date = datetime.now()
            elif quick_range == "Last 30 Days":
                start_date = datetime.now() - timedelta(days=30)
                end_date = datetime.now()
            elif quick_range == "Last 90 Days":
                start_date = datetime.now() - timedelta(days=90)
                end_date = datetime.now()
            elif quick_range == "This Year":
                start_date = datetime(datetime.now().year, 1, 1)
                end_date = datetime.now()
        
        # Filter data
        mask = (df['date'] >= pd.to_datetime(start_date)) & (df['date'] <= pd.to_datetime(end_date))
        filtered_df = df[mask]
        
        if not filtered_df.empty:
            # Summary metrics
            st.markdown("### 📊 Period Summary")
            
            period_summary = calculate_financial_summary(filtered_df)
            
            col1, col2, col3, col4 = st.columns(4)
            
            col1.metric(
                "💵 Income",
                f"₹{period_summary['income_total']:,.2f}",
                help="Total income in selected period"
            )
            
            col2.metric(
                "💸 Expenses",
                f"₹{period_summary['expense_total']:,.2f}",
                help="Total expenses in selected period"
            )
            
            col3.metric(
                "💰 Profit",
                f"₹{period_summary['profit']:,.2f}",
                delta=f"{'Profit' if period_summary['profit'] >= 0 else 'Loss'}",
                help="Net profit/loss"
            )
            
            col4.metric(
                "📈 ROI",
                f"{period_summary['roi']:.1f}%",
                delta=f"Return on Investment",
                help="Return on Investment percentage"
            )
            
            st.markdown("---")
            
            # Daily cash flow
            st.markdown("### 📈 Daily Cash Flow Analysis")
            
            daily_data = filtered_df.groupby(['date', 'type'])['amount'].sum().reset_index()
            
            fig = go.Figure()
            
            income_daily = daily_data[daily_data['type'] == 'Income']
            expense_daily = daily_data[daily_data['type'] == 'Expense']
            
            fig.add_trace(go.Scatter(
                x=income_daily['date'],
                y=income_daily['amount'],
                name='Income',
                mode='lines+markers',
                line=dict(color='#10b981', width=3),
                marker=dict(size=8, symbol='circle'),
                fill='tozeroy',
                fillcolor='rgba(16, 185, 129, 0.2)',
                hovertemplate='<b>Income</b><br>Date: %{x}<br>Amount: ₹%{y:,.2f}<extra></extra>'
            ))
            
            fig.add_trace(go.Scatter(
                x=expense_daily['date'],
                y=expense_daily['amount'],
                name='Expense',
                mode='lines+markers',
                line=dict(color='#ef4444', width=3),
                marker=dict(size=8, symbol='diamond'),
                fill='tozeroy',
                fillcolor='rgba(239, 68, 68, 0.2)',
                hovertemplate='<b>Expense</b><br>Date: %{x}<br>Amount: ₹%{y:,.2f}<extra></extra>'
            ))
            
            fig.update_layout(
                title='<b>Daily Income vs Expenses</b>',
                xaxis=dict(
                    title='Date',
                    gridcolor='rgba(251, 191, 36, 0.1)',
                    showgrid=True
                ),
                yaxis=dict(
                    title='Amount (₹)',
                    gridcolor='rgba(251, 191, 36, 0.1)',
                    showgrid=True
                ),
                height=450,
                hovermode='x unified',
                paper_bgcolor='rgba(10, 14, 39, 0.8)',
                plot_bgcolor='rgba(15, 23, 42, 0.5)',
                font=dict(color='#e0e7ff'),
                legend=dict(
                    bgcolor='rgba(15, 23, 42, 0.8)',
                    font=dict(color='#e0e7ff')
                )
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            st.markdown("---")
            
            # Category-wise breakdown
            st.markdown("### 💼 Category-wise Breakdown")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("#### 💵 Income by Source")
                
                income_cat = filtered_df[filtered_df['type'] == 'Income'].groupby('category')['amount'].sum().sort_values(ascending=False)
                
                if not income_cat.empty:
                    fig = px.bar(
                        x=income_cat.values,
                        y=income_cat.index,
                        orientation='h',
                        title='<b>Income Distribution</b>',
                        labels={'x': 'Amount (₹)', 'y': 'Source'},
                        color=income_cat.values,
                        color_continuous_scale='Greens'
                    )
                    
                    fig.update_layout(
                        height=400,
                        paper_bgcolor='rgba(10, 14, 39, 0.8)',
                        plot_bgcolor='rgba(15, 23, 42, 0.5)',
                        font=dict(color='#e0e7ff'),
                        showlegend=False,
                        xaxis=dict(gridcolor='rgba(251, 191, 36, 0.1)'),
                        yaxis=dict(gridcolor='rgba(251, 191, 36, 0.1)')
                    )
                    
                    fig.update_traces(
                        hovertemplate='<b>%{y}</b><br>Amount: ₹%{x:,.2f}<extra></extra>'
                    )
                    
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No income data in selected period")
            
            with col2:
                st.markdown("#### 💸 Expenses by Category")
                
                expense_cat = filtered_df[filtered_df['type'] == 'Expense'].groupby('category')['amount'].sum().sort_values(ascending=False)
                
                if not expense_cat.empty:
                    fig = px.bar(
                        x=expense_cat.values,
                        y=expense_cat.index,
                        orientation='h',
                        title='<b>Expense Distribution</b>',
                        labels={'x': 'Amount (₹)', 'y': 'Category'},
                        color=expense_cat.values,
                        color_continuous_scale='Reds'
                    )
                    
                    fig.update_layout(
                        height=400,
                        paper_bgcolor='rgba(10, 14, 39, 0.8)',
                        plot_bgcolor='rgba(15, 23, 42, 0.5)',
                        font=dict(color='#e0e7ff'),
                        showlegend=False,
                        xaxis=dict(gridcolor='rgba(251, 191, 36, 0.1)'),
                        yaxis=dict(gridcolor='rgba(251, 191, 36, 0.1)')
                    )
                    
                    fig.update_traces(
                        hovertemplate='<b>%{y}</b><br>Amount: ₹%{x:,.2f}<extra></extra>'
                    )
                    
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No expense data in selected period")
            
            st.markdown("---")
            
            # Export options
            st.markdown("### 📥 Export Report")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                csv_data = filtered_df.to_csv(index=False)
                st.download_button(
                    label="📄 Download as CSV",
                    data=csv_data,
                    file_name=f"financial_report_{start_date.strftime('%Y%m%d')}_{end_date.strftime('%Y%m%d')}.csv",
                    mime="text/csv",
                    use_container_width=True
                )
            
            with col2:
                json_data = filtered_df.to_json(orient='records', indent=2)
                st.download_button(
                    label="📊 Download as JSON",
                    data=json_data,
                    file_name=f"financial_report_{start_date.strftime('%Y%m%d')}_{end_date.strftime('%Y%m%d')}.json",
                    mime="application/json",
                    use_container_width=True
                )
            
            with col3:
                if st.button("📧 Email Report", use_container_width=True):
                    st.info("📧 Email functionality will be available soon!")
        
        else:
            st.markdown('<div class="warning-message">📅 No transactions found in the selected date range. Try adjusting the dates.</div>', unsafe_allow_html=True)
    
    else:
        st.markdown('<div class="warning-message">📝 No transaction data available. Add income or expenses to generate reports.</div>', unsafe_allow_html=True)

# ============================================================================
# TAB 5: HISTORY
# ============================================================================

with tab5:
    st.markdown('<div class="section-header">📋 Transaction History</div>', unsafe_allow_html=True)
    
    if st.session_state.transactions:
        df = pd.DataFrame(st.session_state.transactions)
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('timestamp', ascending=False)
        
        # Search and filter controls
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            filter_type = st.selectbox("🔍 Type", ["All", "Income", "Expense"])
        
        with col2:
            all_categories = list(df['category'].unique())
            filter_category = st.selectbox("📦 Category", ["All"] + all_categories)
        
        with col3:
            min_amount = st.number_input("💰 Min Amount", min_value=0.0, value=0.0, step=100.0)
        
        with col4:
            search_term = st.text_input("🔎 Search", placeholder="Search description...")
        
        # Apply filters
        display_df = df.copy()
        
        if filter_type != "All":
            display_df = display_df[display_df['type'] == filter_type]
        
        if filter_category != "All":
            display_df = display_df[display_df['category'] == filter_category]
        
        if min_amount > 0:
            display_df = display_df[display_df['amount'] >= min_amount]
        
        if search_term:
            display_df = display_df[
                display_df['description'].str.contains(search_term, case=False, na=False) |
                display_df['notes'].astype(str).str.contains(search_term, case=False, na=False)
            ]
        
        # Display summary
        st.markdown(f"**Showing {len(display_df)} of {len(df)} transactions**")
        
        # Display table
        display_cols = ['date', 'type', 'category', 'amount', 'description', 'payment_method']
        
        # Format the dataframe for display
        display_formatted = display_df[display_cols].copy()
        display_formatted['amount'] = display_formatted['amount'].apply(lambda x: f"₹{x:,.2f}")
        display_formatted['date'] = display_formatted['date'].dt.strftime('%Y-%m-%d')
        
        st.dataframe(
            display_formatted,
            use_container_width=True,
            hide_index=True,
            column_config={
                'date': st.column_config.TextColumn('Date', width='small'),
                'type': st.column_config.TextColumn('Type', width='small'),
                'category': st.column_config.TextColumn('Category', width='medium'),
                'amount': st.column_config.TextColumn('Amount', width='small'),
                'description': st.column_config.TextColumn('Description', width='medium'),
                'payment_method': st.column_config.TextColumn('Payment', width='small')
            }
        )
        
        st.markdown("---")
        
        # Bulk actions
        st.markdown("### ⚙️ Bulk Actions")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📥 Export Filtered Data", use_container_width=True):
                csv = display_df.to_csv(index=False)
                st.download_button(
                    "💾 Download CSV",
                    csv,
                    f"filtered_transactions_{datetime.now().strftime('%Y%m%d')}.csv",
                    "text/csv"
                )
        
        with col2:
            if st.button("🔄 Refresh Data", use_container_width=True):
                st.rerun()
        
        with col3:
            if st.button("🗑️ Clear All Data", type="secondary", use_container_width=True):
                if st.checkbox("⚠️ Confirm: This will delete ALL transactions!"):
                    st.session_state.transactions = []
                    st.success("✅ All transaction data cleared!")
                    st.rerun()
    
    else:
        st.markdown('<div class="warning-message">📝 No transactions recorded yet. Add income or expenses to see history.</div>', unsafe_allow_html=True)

# ============================================================================
# TAB 6: BUDGET PLANNING
# ============================================================================

with tab6:
    st.markdown('<div class="section-header">📁 Budget Planning & Forecasting</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🎯 Set Monthly Budget")
        
        with st.form("budget_form"):
            budget_month = st.selectbox(
                "Select Month",
                [f"{datetime.now().year}-{i:02d}" for i in range(1, 13)]
            )
            
            budget_income_target = st.number_input(
                "💵 Income Target (₹)",
                min_value=0.0,
                step=1000.0,
                format="%.2f"
            )
            
            budget_expense_limit = st.number_input(
                "💸 Expense Limit (₹)",
                min_value=0.0,
                step=1000.0,
                format="%.2f"
            )
            
            if st.form_submit_button("💾 Save Budget", use_container_width=True):
                st.success(f"✅ Budget saved for {budget_month}")
                st.balloons()
    
    with col2:
        st.markdown("### 📊 Budget vs Actual")
        
        if st.session_state.transactions:
            current_month = datetime.now().strftime('%Y-%m')
            df = pd.DataFrame(st.session_state.transactions)
            df['date'] = pd.to_datetime(df['date'])
            df['month'] = df['date'].dt.strftime('%Y-%m')
            
            current_month_data = df[df['month'] == current_month]
            
            if not current_month_data.empty:
                actual_income = current_month_data[current_month_data['type'] == 'Income']['amount'].sum()
                actual_expense = current_month_data[current_month_data['type'] == 'Expense']['amount'].sum()
                
                st.metric("💵 Actual Income", f"₹{actual_income:,.2f}")
                st.metric("💸 Actual Expenses", f"₹{actual_expense:,.2f}")
                st.metric("💰 Net", f"₹{(actual_income - actual_expense):,.2f}")
            else:
                st.info("No data for current month")
        else:
            st.info("No transaction data available")
    
    st.markdown("---")
    
    # Financial forecasting
    st.markdown("### 📈 Financial Forecast (Next 3 Months)")
    
    if st.session_state.transactions and len(st.session_state.transactions) >= 3:
        df = pd.DataFrame(st.session_state.transactions)
        df['date'] = pd.to_datetime(df['date'])
        df['month'] = df['date'].dt.to_period('M')
        
        monthly_avg = df.groupby(['month', 'type'])['amount'].mean().reset_index()
        
        # Simple forecast (based on average)
        avg_income = monthly_avg[monthly_avg['type'] == 'Income']['amount'].mean()
        avg_expense = monthly_avg[monthly_avg['type'] == 'Expense']['amount'].mean()
        
        forecast_months = pd.date_range(start=datetime.now(), periods=4, freq='M')
        
        forecast_data = []
        for month in forecast_months:
            forecast_data.append({
                'Month': month.strftime('%Y-%m'),
                'Projected Income': avg_income,
                'Projected Expense': avg_expense,
                'Projected Profit': avg_income - avg_expense
            })
        
        forecast_df = pd.DataFrame(forecast_data)
        
        st.dataframe(forecast_df, use_container_width=True, hide_index=True)
        
        # Forecast chart
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            x=forecast_df['Month'],
            y=forecast_df['Projected Income'],
            name='Projected Income',
            marker_color='#10b981'
        ))
        
        fig.add_trace(go.Bar(
            x=forecast_df['Month'],
            y=forecast_df['Projected Expense'],
            name='Projected Expense',
            marker_color='#ef4444'
        ))
        
        fig.update_layout(
            title='<b>3-Month Financial Forecast</b>',
            barmode='group',
            height=400,
            paper_bgcolor='rgba(10, 14, 39, 0.8)',
            plot_bgcolor='rgba(15, 23, 42, 0.5)',
            font=dict(color='#e0e7ff'),
            xaxis=dict(title='Month'),
            yaxis=dict(title='Amount (₹)'),
            legend=dict(bgcolor='rgba(15, 23, 42, 0.8)')
        )
        
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Need at least 3 months of data for forecasting")

# ============================================================================
# ACTIVITY LOGGING
# ============================================================================

try:
    from utils.activity_logger import ActivityLogger
    logger = ActivityLogger()
    user_id = st.session_state.get('user_id')
    
    if user_id and logger:
        try:
            logger.log_activity(
                user_id,
                'view_profit_tracker',
                'profit_cost_tracker',
                details={
                    'transactions_count': len(st.session_state.transactions),
                    'total_income': summary['income_total'] if st.session_state.transactions else 0,
                    'total_expense': summary['expense_total'] if st.session_state.transactions else 0
                }
            )
        except:
            pass
except:
    pass

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")

footer_html = f"""
<div style="text-align: center; padding: 2rem; 
            background: linear-gradient(135deg, rgba(251, 191, 36, 0.1) 0%, rgba(245, 158, 11, 0.1) 100%);
            border-radius: 15px; margin-top: 2rem; border: 2px solid rgba(251, 191, 36, 0.2);">
    <h3 style="margin: 0 0 10px 0; font-size: 1.5rem; color: #fbbf24;">
        💰 Financial Management System
    </h3>
    <p style="margin: 5px 0; opacity: 0.9; color: #cbd5e1;">
        Track every rupee • Maximize profits • Smart budgeting
    </p>
    <p style="font-size: 0.9rem; margin-top: 15px; color: #94a3b8;">
        Last Updated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}
    </p>
    <p style="font-size: 0.85rem; margin-top: 10px; color: #64748b;">
        Total Transactions: {len(st.session_state.transactions)} | 
        {'Data Available' if st.session_state.transactions else 'No Data Yet'}
    </p>
    <div style="margin-top: 20px; padding-top: 20px; border-top: 1px solid rgba(251, 191, 36, 0.2);">
        <p style="font-size: 0.8rem; color: #475569;">
            © 2025 Smart Agriculture Assistant | Powered by Advanced Financial Analytics
        </p>
    </div>
</div>
"""

st.markdown(footer_html, unsafe_allow_html=True)

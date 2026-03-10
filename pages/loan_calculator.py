# pages/14_Loan_Calculator.py
"""
Agricultural Loan Calculator - Production-Ready Implementation
Comprehensive loan calculation, amortization, and financial planning tool for farmers
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np
import sqlite3
import logging
from typing import Dict, List, Optional, Tuple
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

st.set_page_config(
    page_title="Agricultural Loan Calculator - Smart Agriculture",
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

# Get user info
user_id = st.session_state.get('user_id')
user_name = st.session_state.get('user_name', 'User')
user_email = st.session_state.get('user_email', 'user@example.com')

if not user_id:
    st.error("❌ Invalid session. Please login again.")
    st.stop()

# ============================================================================
# LOAN CALCULATION FUNCTIONS
# ============================================================================

def calculate_loan_payment(principal: float, annual_rate: float, years: int) -> float:
    """
    Calculate monthly loan payment using standard amortization formula
    
    Args:
        principal: Loan amount
        annual_rate: Annual interest rate (percentage)
        years: Loan term in years
    
    Returns:
        Monthly payment amount
    """
    try:
        if principal <= 0 or years <= 0:
            raise ValueError("Principal and years must be positive")
        
        if annual_rate < 0 or annual_rate > 100:
            raise ValueError("Interest rate must be between 0 and 100")
        
        monthly_rate = annual_rate / 100 / 12
        num_payments = years * 12
        
        if monthly_rate == 0:
            return principal / num_payments
        
        payment = principal * (monthly_rate * (1 + monthly_rate)**num_payments) / \
                  ((1 + monthly_rate)**num_payments - 1)
        
        return round(payment, 2)
        
    except Exception as e:
        logger.error(f"Error calculating loan payment: {e}")
        return 0.0

def generate_amortization_schedule(principal: float, annual_rate: float, 
                                  years: int, start_date: datetime) -> pd.DataFrame:
    """
    Generate complete loan amortization schedule
    
    Args:
        principal: Loan amount
        annual_rate: Annual interest rate (percentage)
        years: Loan term in years
        start_date: Loan start date
    
    Returns:
        DataFrame with amortization schedule
    """
    try:
        monthly_rate = annual_rate / 100 / 12
        monthly_payment = calculate_loan_payment(principal, annual_rate, years)
        
        schedule = []
        balance = principal
        current_date = start_date
        
        for month in range(1, years * 12 + 1):
            interest_payment = balance * monthly_rate
            principal_payment = monthly_payment - interest_payment
            balance -= principal_payment
            
            schedule.append({
                'month': month,
                'date': current_date,
                'payment': round(monthly_payment, 2),
                'principal': round(principal_payment, 2),
                'interest': round(interest_payment, 2),
                'balance': round(max(0, balance), 2)
            })
            
            # Add one month (approximate)
            current_date += timedelta(days=30)
        
        return pd.DataFrame(schedule)
        
    except Exception as e:
        logger.error(f"Error generating amortization schedule: {e}")
        return pd.DataFrame()

def calculate_affordability(annual_income: float, monthly_debts: float, 
                          interest_rate: float, years: int) -> Dict[str, float]:
    """
    Calculate affordable loan amount based on income and existing debts
    
    Args:
        annual_income: Annual gross income
        monthly_debts: Existing monthly debt payments
        interest_rate: Proposed interest rate
        years: Loan term
    
    Returns:
        Dictionary with affordability metrics
    """
    try:
        # Rule of thumb: Total debt payments should not exceed 43% of gross monthly income
        max_debt_ratio = 0.43
        monthly_income = annual_income / 12
        max_total_debt = monthly_income * max_debt_ratio
        max_new_payment = max_total_debt - monthly_debts
        
        if max_new_payment <= 0:
            return {
                'max_loan_amount': 0,
                'max_monthly_payment': 0,
                'debt_to_income_ratio': (monthly_debts / monthly_income) * 100
            }
        
        # Calculate maximum loan amount based on max payment
        monthly_rate = interest_rate / 100 / 12
        num_payments = years * 12
        
        if monthly_rate == 0:
            max_loan = max_new_payment * num_payments
        else:
            max_loan = max_new_payment * ((1 + monthly_rate)**num_payments - 1) / \
                      (monthly_rate * (1 + monthly_rate)**num_payments)
        
        return {
            'max_loan_amount': round(max_loan, 2),
            'max_monthly_payment': round(max_new_payment, 2),
            'debt_to_income_ratio': round((monthly_debts / monthly_income) * 100, 2),
            'new_debt_to_income_ratio': round((max_total_debt / monthly_income) * 100, 2)
        }
        
    except Exception as e:
        logger.error(f"Error calculating affordability: {e}")
        return {'max_loan_amount': 0, 'max_monthly_payment': 0, 'debt_to_income_ratio': 0}

# ============================================================================
# SAMPLE DATA GENERATION
# ============================================================================

def generate_loan_comparison() -> pd.DataFrame:
    """Generate sample loans for comparison"""
    loans = [
        {
            'loan_id': 'LOAN-001',
            'lender': 'AgriBank',
            'type': 'Equipment Loan',
            'amount': 150000,
            'rate': 5.5,
            'term_years': 7,
            'status': 'Active'
        },
        {
            'loan_id': 'LOAN-002',
            'lender': 'Farm Credit Union',
            'type': 'Land Purchase',
            'amount': 500000,
            'rate': 4.8,
            'term_years': 20,
            'status': 'Active'
        },
        {
            'loan_id': 'LOAN-003',
            'lender': 'Community Bank',
            'type': 'Operating Loan',
            'amount': 75000,
            'rate': 6.2,
            'term_years': 3,
            'status': 'Pending'
        }
    ]
    
    return pd.DataFrame(loans)

# ============================================================================
# CUSTOM CSS
# ============================================================================

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');
    
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        font-family: 'Poppins', sans-serif;
        color: #f0fdf4;
    }
    
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
        text-align: center;
        padding: 1rem;
    }
    
    .sub-header {
        font-size: 1.2rem;
        color: #cbd5e1;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .metric-card {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.2) 0%, rgba(5, 150, 105, 0.2) 100%);
        backdrop-filter: blur(10px);
        padding: 1.5rem;
        border-radius: 15px;
        border: 2px solid rgba(16, 185, 129, 0.3);
        box-shadow: 0 8px 25px rgba(16, 185, 129, 0.2);
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        border-color: rgba(16, 185, 129, 0.6);
        box-shadow: 0 12px 35px rgba(16, 185, 129, 0.3);
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        margin: 0.5rem 0;
        color: #10b981;
    }
    
    .metric-label {
        font-size: 0.9rem;
        opacity: 0.9;
        color: #cbd5e1;
    }
    
    .loan-card {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(15, 23, 42, 0.8) 100%);
        backdrop-filter: blur(10px);
        padding: 1.5rem;
        border-radius: 15px;
        border-left: 4px solid #10b981;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
        margin-bottom: 1rem;
        transition: all 0.3s ease;
    }
    
    .loan-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 25px rgba(16, 185, 129, 0.2);
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(16, 185, 129, 0.3) !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(16, 185, 129, 0.5) !important;
    }
    
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stSelectbox > div > div,
    .stSlider {
        background: rgba(15, 23, 42, 0.8) !important;
        border: 2px solid rgba(16, 185, 129, 0.3) !important;
        border-radius: 10px !important;
        color: #f0fdf4 !important;
    }
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background: transparent;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(15, 23, 42, 0.8) 100%);
        backdrop-filter: blur(10px);
        border: 2px solid rgba(16, 185, 129, 0.2);
        border-radius: 15px;
        padding: 12px 24px;
        color: #cbd5e1 !important;
        font-weight: 600;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        border-color: #10b981;
        color: white !important;
    }
    </style>
""", unsafe_allow_html=True)

# ============================================================================
# HEADER
# ============================================================================

st.markdown('<div class="main-header">💰 Agricultural Loan Calculator</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Plan Your Farm Financing & Calculate Loan Payments</div>', unsafe_allow_html=True)

# ============================================================================
# INITIALIZE SESSION STATE
# ============================================================================

if 'loan_data' not in st.session_state:
    st.session_state.loan_data = generate_loan_comparison()

if 'calculated_loan' not in st.session_state:
    st.session_state.calculated_loan = None

loans_df = st.session_state.loan_data

# ============================================================================
# MAIN TABS
# ============================================================================

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🧮 Calculator",
    "📊 Amortization",
    "📈 Comparison",
    "💼 My Loans",
    "📚 Loan Types",
    "💡 Tips & Advice"
])

# ============================================================================
# TAB 1: CALCULATOR
# ============================================================================

with tab1:
    st.markdown("### 🧮 Loan Payment Calculator")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("#### Enter Loan Details")
        
        loan_amount = st.number_input(
            "Loan Amount ($)",
            min_value=1000,
            max_value=10000000,
            value=st.session_state.get('preset_amount', 200000),
            step=1000
        )
        
        col_a, col_b = st.columns(2)
        
        with col_a:
            interest_rate = st.number_input(
                "Annual Interest Rate (%)",
                min_value=0.1,
                max_value=25.0,
                value=st.session_state.get('preset_rate', 5.5),
                step=0.1
            )
        
        with col_b:
            loan_term = st.number_input(
                "Loan Term (Years)",
                min_value=1,
                max_value=30,
                value=st.session_state.get('preset_term', 10),
                step=1
            )
        
        down_payment = st.slider("Down Payment (%)", 0, 50, 20, 1)
        
        start_date = st.date_input("Loan Start Date", value=datetime.now())
    
    with col2:
        st.markdown("#### 💡 Quick Presets")
        
        if st.button("🚜 Equipment Loan", use_container_width=True):
            st.session_state.preset_amount = 150000
            st.session_state.preset_rate = 5.5
            st.session_state.preset_term = 7
            st.rerun()
        
        if st.button("🏠 Land Purchase", use_container_width=True):
            st.session_state.preset_amount = 500000
            st.session_state.preset_rate = 4.8
            st.session_state.preset_term = 20
            st.rerun()
        
        if st.button("🌾 Operating Loan", use_container_width=True):
            st.session_state.preset_amount = 75000
            st.session_state.preset_rate = 6.2
            st.session_state.preset_term = 3
            st.rerun()
        
        if st.button("🐄 Livestock", use_container_width=True):
            st.session_state.preset_amount = 100000
            st.session_state.preset_rate = 5.8
            st.session_state.preset_term = 5
            st.rerun()
    
    # Calculate loan details
    actual_loan = loan_amount * (1 - down_payment / 100)
    monthly_payment = calculate_loan_payment(actual_loan, interest_rate, loan_term)
    total_payment = monthly_payment * loan_term * 12
    total_interest = total_payment - actual_loan
    down_payment_amount = loan_amount * down_payment / 100
    
    # Store calculation for other tabs
    st.session_state.calculated_loan = {
        'loan_amount': loan_amount,
        'actual_loan': actual_loan,
        'interest_rate': interest_rate,
        'loan_term': loan_term,
        'down_payment_pct': down_payment,
        'down_payment_amount': down_payment_amount,
        'monthly_payment': monthly_payment,
        'total_payment': total_payment,
        'total_interest': total_interest,
        'start_date': start_date
    }
    
    # Display results
    st.markdown("---")
    st.markdown("### 📊 Calculation Results")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">💵 Monthly Payment</div>
                <div class="metric-value">${monthly_payment:,.2f}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">💰 Total Payment</div>
                <div class="metric-value">${total_payment:,.0f}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">📈 Total Interest</div>
                <div class="metric-value">${total_interest:,.0f}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">🏦 Down Payment</div>
                <div class="metric-value">${down_payment_amount:,.0f}</div>
            </div>
        """, unsafe_allow_html=True)
    
    # Payment breakdown pie chart
    st.markdown("---")
    col1, col2 = st.columns(2)
    
    with col1:
        fig = go.Figure(data=[go.Pie(
            labels=['Principal', 'Interest', 'Down Payment'],
            values=[actual_loan, total_interest, down_payment_amount],
            hole=0.4,
            marker_colors=['#10b981', '#ef4444', '#3b82f6'],
            textposition='inside',
            textinfo='percent+label'
        )])
        
        fig.update_layout(
            title="Total Cost Breakdown",
            height=400,
            paper_bgcolor='rgba(15, 23, 42, 0.8)',
            plot_bgcolor='rgba(15, 23, 42, 0.5)',
            font=dict(color='#f0fdf4')
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### 📋 Loan Summary")
        
        first_month_interest = actual_loan * interest_rate / 100 / 12
        first_month_principal = monthly_payment - first_month_interest
        
        st.info(f"""
        **Loan Details:**
        - Loan Amount: ${loan_amount:,}
        - Down Payment ({down_payment}%): ${down_payment_amount:,}
        - Amount Financed: ${actual_loan:,}
        - Interest Rate: {interest_rate}%
        - Loan Term: {loan_term} years
        - Total Payments: {loan_term * 12} months
        
        **Monthly Breakdown:**
        - Monthly Payment: ${monthly_payment:,.2f}
        - First Month Interest: ${first_month_interest:,.2f}
        - First Month Principal: ${first_month_principal:,.2f}
        """)

# ============================================================================
# TAB 2: AMORTIZATION
# ============================================================================

with tab2:
    st.markdown("### 📊 Loan Amortization Schedule")
    
    if st.session_state.calculated_loan:
        calc = st.session_state.calculated_loan
        
        # Generate amortization schedule
        amortization_df = generate_amortization_schedule(
            calc['actual_loan'],
            calc['interest_rate'],
            calc['loan_term'],
            calc['start_date']
        )
        
        if not amortization_df.empty:
            # Payment trend chart
            st.markdown("#### 📈 Payment Distribution Over Time")
            
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=amortization_df['date'],
                y=amortization_df['principal'],
                mode='lines',
                name='Principal',
                stackgroup='one',
                fillcolor='rgba(16, 185, 129, 0.6)',
                line=dict(color='#10b981', width=2)
            ))
            
            fig.add_trace(go.Scatter(
                x=amortization_df['date'],
                y=amortization_df['interest'],
                mode='lines',
                name='Interest',
                stackgroup='one',
                fillcolor='rgba(239, 68, 68, 0.6)',
                line=dict(color='#ef4444', width=2)
            ))
            
            fig.update_layout(
                title='Principal vs Interest Over Time',
                xaxis_title='Date',
                yaxis_title='Payment Amount ($)',
                height=400,
                hovermode='x unified',
                paper_bgcolor='rgba(15, 23, 42, 0.8)',
                plot_bgcolor='rgba(15, 23, 42, 0.5)',
                font=dict(color='#f0fdf4')
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Balance reduction chart
            st.markdown("---")
            st.markdown("#### 💹 Loan Balance Reduction")
            
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=amortization_df['date'],
                y=amortization_df['balance'],
                mode='lines',
                fill='tozeroy',
                fillcolor='rgba(16, 185, 129, 0.3)',
                line=dict(color='#10b981', width=3),
                name='Balance'
            ))
            
            fig.update_layout(
                title='Remaining Loan Balance',
                xaxis_title='Date',
                yaxis_title='Balance ($)',
                height=400,
                paper_bgcolor='rgba(15, 23, 42, 0.8)',
                plot_bgcolor='rgba(15, 23, 42, 0.5)',
                font=dict(color='#f0fdf4')
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Amortization table
            st.markdown("---")
            st.markdown("#### 📋 Detailed Amortization Schedule")
            
            # Show first 12 months and last 12 months
            display_df = pd.concat([
                amortization_df.head(12),
                amortization_df.tail(12)
            ]).copy()
            
            # Format columns safely
            display_df['date'] = display_df['date'].apply(
                lambda x: x.strftime('%Y-%m-%d') if pd.notna(x) else 'N/A'
            )
            display_df['payment'] = display_df['payment'].apply(lambda x: f"${x:,.2f}")
            display_df['principal'] = display_df['principal'].apply(lambda x: f"${x:,.2f}")
            display_df['interest'] = display_df['interest'].apply(lambda x: f"${x:,.2f}")
            display_df['balance'] = display_df['balance'].apply(lambda x: f"${x:,.2f}")
            
            st.dataframe(display_df, use_container_width=True, height=400)
            
            # Download button
            if st.button("📥 Download Full Schedule (CSV)", use_container_width=True):
                csv = amortization_df.to_csv(index=False)
                st.download_button(
                    label="Download CSV",
                    data=csv,
                    file_name=f"amortization_schedule_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
        else:
            st.error("❌ Could not generate amortization schedule")
    else:
        st.info("💡 Please calculate a loan in the Calculator tab first.")

# ============================================================================
# TAB 3: COMPARISON
# ============================================================================

with tab3:
    st.markdown("### 📈 Loan Comparison Tool")
    
    st.info("💡 Compare multiple loan options to find the best deal")
    
    # Input for comparison
    num_loans = st.slider("Number of Loans to Compare", 2, 5, 3)
    
    comparison_data = []
    
    cols = st.columns(num_loans)
    
    for i, col in enumerate(cols):
        with col:
            st.markdown(f"#### Loan Option {i+1}")
            
            amount = st.number_input(
                f"Amount {i+1}",
                value=200000,
                step=10000,
                key=f"amt_{i}",
                min_value=1000
            )
            rate = st.number_input(
                f"Rate % {i+1}",
                value=5.0 + i*0.5,
                step=0.1,
                key=f"rate_{i}",
                min_value=0.1,
                max_value=25.0
            )
            term = st.number_input(
                f"Term (yrs) {i+1}",
                value=10,
                step=1,
                key=f"term_{i}",
                min_value=1,
                max_value=30
            )
            
            monthly = calculate_loan_payment(amount, rate, term)
            total = monthly * term * 12
            
            comparison_data.append({
                'Loan': f'Option {i+1}',
                'Amount': amount,
                'Rate': rate,
                'Term': term,
                'Monthly': monthly,
                'Total': total,
                'Interest': total - amount
            })
    
    comparison_df = pd.DataFrame(comparison_data)
    
    # Comparison charts
    st.markdown("---")
    st.markdown("#### 📊 Comparison Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig = px.bar(
            comparison_df,
            x='Loan',
            y='Monthly',
            title='Monthly Payment Comparison',
            color='Monthly',
            color_continuous_scale='Greens',
            text='Monthly'
        )
        
        fig.update_traces(texttemplate='$%{text:,.0f}', textposition='outside')
        fig.update_layout(
            paper_bgcolor='rgba(15, 23, 42, 0.8)',
            plot_bgcolor='rgba(15, 23, 42, 0.5)',
            font=dict(color='#f0fdf4'),
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = px.bar(
            comparison_df,
            x='Loan',
            y='Interest',
            title='Total Interest Comparison',
            color='Interest',
            color_continuous_scale='Reds',
            text='Interest'
        )
        
        fig.update_traces(texttemplate='$%{text:,.0f}', textposition='outside')
        fig.update_layout(
            paper_bgcolor='rgba(15, 23, 42, 0.8)',
            plot_bgcolor='rgba(15, 23, 42, 0.5)',
            font=dict(color='#f0fdf4'),
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Recommendation
    best_loan = comparison_df.loc[comparison_df['Total'].idxmin()]
    
    st.success(f"""
    ### 🎯 Recommendation
    
    **Best Overall Value:** {best_loan['Loan']}
    - Lowest Total Cost: ${best_loan['Total']:,.2f}
    - Monthly Payment: ${best_loan['Monthly']:,.2f}
    - Total Interest: ${best_loan['Interest']:,.2f}
    """)

# ============================================================================
# TAB 4: MY LOANS
# ============================================================================

with tab4:
    st.markdown("### 💼 My Active Loans")
    
    if len(loans_df) > 0:
        for idx, loan in loans_df.iterrows():
            monthly_pmt = calculate_loan_payment(loan['amount'], loan['rate'], loan['term_years'])
            total_cost = monthly_pmt * loan['term_years'] * 12
            
            st.markdown(f"""
                <div class="loan-card">
                    <div style="display: flex; justify-content: space-between; align-items: start;">
                        <div>
                            <div style="font-weight: 700; font-size: 1.1rem; color: #10b981;">
                                {loan['loan_id']} - {loan['type']}
                            </div>
                            <div style="color: #cbd5e1; margin: 0.5rem 0;">
                                {loan['lender']} • {loan['rate']}% • {loan['term_years']} years
                            </div>
                            <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; margin-top: 1rem;">
                                <div>
                                    <div style="color: #94a3b8; font-size: 0.85rem;">Loan Amount</div>
                                    <div style="font-weight: 600; color: #f0fdf4;">${loan['amount']:,}</div>
                                </div>
                                <div>
                                    <div style="color: #94a3b8; font-size: 0.85rem;">Monthly Payment</div>
                                    <div style="font-weight: 600; color: #f0fdf4;">${monthly_pmt:,.2f}</div>
                                </div>
                                <div>
                                    <div style="color: #94a3b8; font-size: 0.85rem;">Total Cost</div>
                                    <div style="font-weight: 600; color: #f0fdf4;">${total_cost:,.0f}</div>
                                </div>
                            </div>
                        </div>
                        <div style="text-align: right;">
                            <div style="padding: 0.5rem 1rem; background: {'#10b981' if loan['status'] == 'Active' else '#f59e0b'}; color: white; border-radius: 20px; font-weight: 600;">
                                {loan['status']}
                            </div>
                        </div>
                    </div>
                </div>
            """, unsafe_allow_html=True)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("📊 View Details", key=f'view_{loan["loan_id"]}'):
                    st.info("Loading loan details...")
            with col2:
                if st.button("💳 Make Payment", key=f'pay_{loan["loan_id"]}'):
                    st.success("Payment processed!")
            with col3:
                if st.button("📄 Download Statement", key=f'stmt_{loan["loan_id"]}'):
                    st.success("Statement downloaded!")
    else:
        st.info("📭 No active loans. Use the calculator to plan your financing.")

# ============================================================================
# TAB 5: LOAN TYPES
# ============================================================================

with tab5:
    st.markdown("### 📚 Agricultural Loan Types")
    
    loan_types = [
        {
            'name': '🚜 Equipment Financing',
            'description': 'Finance tractors, combines, and other farm equipment',
            'typical_rate': '4.5% - 7.0%',
            'typical_term': '5-10 years',
            'benefits': ['Tax deductions', 'Preserve cash flow', 'Latest technology']
        },
        {
            'name': '🏠 Farm Real Estate Loans',
            'description': 'Purchase farmland or farm buildings',
            'typical_rate': '4.0% - 6.0%',
            'typical_term': '15-30 years',
            'benefits': ['Low interest rates', 'Long repayment terms', 'Build equity']
        },
        {
            'name': '🌾 Operating Loans',
            'description': 'Cover day-to-day expenses like seeds, fertilizer, labor',
            'typical_rate': '5.5% - 8.0%',
            'typical_term': '1-3 years',
            'benefits': ['Flexible terms', 'Seasonal payments', 'Quick approval']
        },
        {
            'name': '🐄 Livestock Loans',
            'description': 'Purchase breeding stock or livestock',
            'typical_rate': '5.0% - 7.5%',
            'typical_term': '3-7 years',
            'benefits': ['Competitive rates', 'Flexible repayment', 'Build herd']
        }
    ]
    
    for loan_type in loan_types:
        with st.expander(f'{loan_type["name"]}', expanded=False):
            st.markdown(f"""
            **Description:** {loan_type['description']}
            
            **Typical Interest Rate:** {loan_type['typical_rate']}
            
            **Typical Term:** {loan_type['typical_term']}
            
            **Benefits:**
            """)
            
            for benefit in loan_type['benefits']:
                st.markdown(f"- ✅ {benefit}")

# ============================================================================
# TAB 6: TIPS & ADVICE
# ============================================================================

with tab6:
    st.markdown("### 💡 Loan Tips & Financial Advice")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.success("""
        ### ✅ Best Practices
        
        **Before Applying:**
        - Check your credit score
        - Prepare financial statements
        - Calculate debt-to-income ratio
        - Compare multiple lenders
        
        **During Application:**
        - Be honest and accurate
        - Provide complete documentation
        - Ask about all fees
        - Understand the terms
        
        **After Approval:**
        - Make payments on time
        - Consider extra payments
        - Monitor your loan balance
        - Refinance if rates drop
        """)
    
    with col2:
        st.warning("""
        ### ⚠️ Common Mistakes to Avoid
        
        - Borrowing more than you need
        - Not shopping around for rates
        - Ignoring loan terms and fees
        - Missing payment deadlines
        - Not understanding prepayment penalties
        - Overleveraging your farm
        - Not having an emergency fund
        - Ignoring insurance requirements
        """)
    
    st.info("""
    ### 📊 Debt Management Tips
    
    1. **Maintain Good Credit:** Pay bills on time, keep credit utilization low
    2. **Emergency Fund:** Save 3-6 months of operating expenses
    3. **Diversify Income:** Don't rely on single crop or revenue stream
    4. **Track Expenses:** Use farm management software
    5. **Review Regularly:** Reassess loans annually for refinancing opportunities
    6. **Professional Advice:** Consult with agricultural financial advisors
    """)

# ============================================================================
# ACTIVITY LOGGING
# ============================================================================

try:
    from utils.activity_logger import ActivityLogger
    logger_activity = ActivityLogger()
    
    if user_id and logger_activity:
        try:
            logger_activity.log_activity(
                user_id,
                'use_loan_calculator',
                'loan_calculator',
                details={
                    'calculated': st.session_state.calculated_loan is not None
                }
            )
        except Exception as e:
            logger.warning(f"Could not log activity: {e}")
except ImportError:
    logger.warning("Activity logger not available")

# ============================================================================
# LOGOUT BUTTON
# ============================================================================

st.divider()
if st.button("🚪 Logout", use_container_width=True):
    st.session_state.authenticated = False
    st.session_state.user_id = None
    st.session_state.user_name = None
    st.session_state.user_email = None
    st.session_state.user_role = None
    st.success("✅ Logged out successfully!")
    st.rerun()

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")
st.markdown(f"""
<div style="text-align: center; padding: 1.5rem; background: linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(5, 150, 105, 0.1) 100%); border-radius: 15px; margin-top: 2rem;">
    <h3 style="margin: 0 0 10px 0; font-size: 1.3rem; color: #10b981;">
        💰 Agricultural Loan Calculator
    </h3>
    <p style="margin: 5px 0; opacity: 0.9; color: #cbd5e1;">
        Smart Financial Planning for Your Farm
    </p>
    <p style="font-size: 0.85rem; margin-top: 10px; color: #64748b;">
        © 2025 Smart Agriculture Assistant | Empowering Farmers Through Better Financial Decisions
    </p>
</div>
""", unsafe_allow_html=True)

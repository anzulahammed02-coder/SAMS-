import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime

st.set_page_config(page_title="Tax Calculator", page_icon="🧾", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');
    
    * {
        font-family: 'Poppins', sans-serif;
    }
    
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f4c3a 100%);
        color: #f0fdf4;
    }
    
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e293b 0%, #0f4c3a 100%);
    }
    
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #f0fdf4;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    
    .metric-card {
        background: linear-gradient(135deg, rgba(34, 197, 94, 0.15) 0%, rgba(6, 182, 212, 0.15) 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        border: 2px solid rgba(34, 197, 94, 0.3);
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        margin: 0.5rem 0;
        color: #86efac;
    }
    
    .stTabs [data-baseweb="tab"] {
        color: #f0fdf4 !important;
        font-weight: 600 !important;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%) !important;
        color: white !important;
        font-weight: 600 !important;
    }
</style>
""", unsafe_allow_html=True)

def main():
    st.markdown('<div class="main-header">🧾 Agricultural Tax Calculator</div>', unsafe_allow_html=True)
    st.markdown('<div style="font-size: 1.2rem; color: #cbd5e1; text-align: center; margin-bottom: 2rem;">Calculate Farm Taxes & Maximize Deductions</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.markdown('<div class="metric-card"><div style="color: #cbd5e1;">💰 Gross Income</div><div class="metric-value">₹28.5L</div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="metric-card"><div style="color: #cbd5e1;">📉 Deductions</div><div class="metric-value">₹7.8L</div></div>', unsafe_allow_html=True)
    with col3:
        st.markdown('<div class="metric-card"><div style="color: #cbd5e1;">💵 Taxable Income</div><div class="metric-value">₹20.7L</div></div>', unsafe_allow_html=True)
    with col4:
        st.markdown('<div class="metric-card"><div style="color: #cbd5e1;">🧾 Est. Tax</div><div class="metric-value">₹4.2L</div></div>', unsafe_allow_html=True)
    with col5:
        st.markdown('<div class="metric-card"><div style="color: #cbd5e1;">📊 Eff. Rate</div><div class="metric-value">20.3%</div></div>', unsafe_allow_html=True)
    
    st.divider()
    
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["🧮 Tax Calculator", "💰 Deductions", "📊 Tax Summary", "📅 Quarterly Estimates", "💡 Tax Tips"])
    
    with tab1:
        st.markdown("### 🧮 Farm Income Tax Calculator")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### Income Sources")
            crop_sales = st.number_input("Crop Sales (₹)", value=2000000, step=10000)
            livestock_sales = st.number_input("Livestock Sales (₹)", value=500000, step=10000)
            other_income = st.number_input("Other Farm Income (₹)", value=350000, step=10000)
            
            gross_income = crop_sales + livestock_sales + other_income
            st.metric("Gross Farm Income", f"₹{gross_income:,}")
        
        with col2:
            st.markdown("#### Expenses & Deductions")
            seed_fertilizer = st.number_input("Seeds & Fertilizer (₹)", value=250000, step=10000)
            fuel_oil = st.number_input("Fuel & Oil (₹)", value=180000, step=10000)
            equipment_rent = st.number_input("Equipment Rental (₹)", value=120000, step=10000)
            insurance = st.number_input("Insurance (₹)", value=150000, step=10000)
            depreciation = st.number_input("Depreciation (₹)", value=80000, step=10000)
            
            total_deductions = seed_fertilizer + fuel_oil + equipment_rent + insurance + depreciation
            st.metric("Total Deductions", f"₹{total_deductions:,}")
        
        taxable_income = gross_income - total_deductions
        
        if taxable_income <= 250000:
            tax = taxable_income * 0.05
        elif taxable_income <= 500000:
            tax = 12500 + (taxable_income - 250000) * 0.20
        elif taxable_income <= 1000000:
            tax = 62500 + (taxable_income - 500000) * 0.30
        else:
            tax = 212500 + (taxable_income - 1000000) * 0.30
        
        effective_rate = (tax / taxable_income * 100) if taxable_income > 0 else 0
        
        st.divider()
        st.markdown("### 📊 Tax Calculation Results")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Taxable Income", f"₹{taxable_income:,}")
        with col2:
            st.metric("Estimated Tax", f"₹{tax:,.0f}")
        with col3:
            st.metric("Effective Rate", f"{effective_rate:.2f}%")
        
        fig = go.Figure(data=[go.Pie(
            labels=['Tax Payable', 'After-Tax Income'],
            values=[tax, taxable_income - tax],
            hole=0.4,
            marker=dict(colors=['#ef4444', '#10b981'])
        )])
        fig.update_layout(title="Income Breakdown After Tax", height=400, paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        st.markdown("### 💰 Farm Tax Deductions Tracker")
        
        deductions = [
            {'category': 'Seeds & Fertilizer', 'amount': 250000, 'percentage': 32},
            {'category': 'Fuel & Oil', 'amount': 180000, 'percentage': 23},
            {'category': 'Insurance', 'amount': 150000, 'percentage': 19},
            {'category': 'Equipment Rental', 'amount': 120000, 'percentage': 15},
            {'category': 'Depreciation', 'amount': 80000, 'percentage': 11}
        ]
        
        deductions_df = pd.DataFrame(deductions)
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.bar(deductions_df, x='category', y='amount', title="Deductions by Category",
                        labels={'amount': 'Amount (₹)', 'category': 'Category'},
                        color='amount', color_continuous_scale='Greens')
            fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0.1)')
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.pie(deductions_df, values='amount', names='category', 
                        title="Deduction Distribution", hole=0.4)
            fig.update_layout(paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig, use_container_width=True)
        
        st.divider()
        st.markdown("#### 📋 Common Farm Tax Deductions")
        
        common_deductions = [
            "✅ Seeds, plants, and fertilizer",
            "✅ Livestock and feed costs",
            "✅ Equipment rental and repairs",
            "✅ Fuel, oil, and utilities",
            "✅ Insurance premiums",
            "✅ Property taxes",
            "✅ Interest on farm loans",
            "✅ Depreciation on equipment",
            "✅ Vehicle expenses (farm use %)",
            "✅ Labor and contract services"
        ]
        
        col1, col2 = st.columns(2)
        with col1:
            for item in common_deductions[:5]:
                st.success(item)
        with col2:
            for item in common_deductions[5:]:
                st.success(item)
    
    with tab3:
        st.markdown("### 📊 Annual Tax Summary")
        
        years = ['2021', '2022', '2023', '2024']
        income = [2450000, 2680000, 2750000, 2850000]
        taxes = [380000, 425000, 438000, 452000]
        
        fig = go.Figure()
        fig.add_trace(go.Bar(x=years, y=income, name='Gross Income', marker_color='#22c55e'))
        fig.add_trace(go.Bar(x=years, y=taxes, name='Taxes Paid', marker_color='#ef4444'))
        fig.update_layout(title='Income vs Taxes (4-Year History)', barmode='group', height=400,
                         paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0.1)')
        st.plotly_chart(fig, use_container_width=True)
        
        st.divider()
        st.markdown("#### 💵 2024 Monthly Income & Tax")
        
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        monthly_income = [150000, 180000, 220000, 280000, 320000, 380000, 420000, 380000, 280000, 240000, 200000, 180000]
        
        fig = px.line(x=months, y=monthly_income, title="Monthly Income Trend 2024",
                     labels={'x': 'Month', 'y': 'Income (₹)'})
        fig.update_traces(line_color='#22c55e', line_width=3)
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0.1)')
        st.plotly_chart(fig, use_container_width=True)
    
    with tab4:
        st.markdown("### 📅 Quarterly Tax Estimates")
        
        st.info("💡 Self-employed farmers must pay estimated taxes quarterly")
        
        annual_tax = 452000
        quarterly_payment = annual_tax / 4
        
        quarters = [
            {'quarter': 'Q1 2024', 'due': '2024-04-15', 'amount': quarterly_payment, 'status': 'Paid'},
            {'quarter': 'Q2 2024', 'due': '2024-06-15', 'amount': quarterly_payment, 'status': 'Paid'},
            {'quarter': 'Q3 2024', 'due': '2024-09-15', 'amount': quarterly_payment, 'status': 'Paid'},
            {'quarter': 'Q4 2024', 'due': '2025-01-15', 'amount': quarterly_payment, 'status': 'Upcoming'}
        ]
        
        for idx, q in enumerate(quarters):
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.write(f"**{q['quarter']}**")
            with col2:
                st.write(f"Due: {q['due']}")
            with col3:
                st.write(f"₹{q['amount']:,.0f}")
            with col4:
                if q['status'] == 'Paid':
                    st.success(f"✅ {q['status']}")
                else:
                    st.warning(f"⏰ {q['status']}")
        
        st.divider()
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("💳 Make Payment", use_container_width=True, type="primary"):
                st.success("Redirecting to payment portal...")
        with col2:
            if st.button("📅 Set Reminders", use_container_width=True):
                st.success("Quarterly reminders enabled!")
    
    with tab5:
        st.markdown("### 💡 Tax Planning Tips for Farmers")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.success("""
            ### ✅ Tax-Saving Strategies
            
            **Maximize Deductions:**
            - Keep detailed records of all expenses
            - Track mileage for farm vehicle use
            - Document equipment depreciation
            - Claim home office if applicable
            
            **Timing Income:**
            - Consider income deferral strategies
            - Time crop sales strategically
            - Plan livestock sales
            
            **Retirement Planning:**
            - Contribute to PPF or NPS
            - Save on taxes while building retirement
            - Deduct up to ₹1.5L annually
            """)
        
        with col2:
            st.warning("""
            ### ⚠️ Common Tax Mistakes
            
            **Avoid These Errors:**
            - Missing quarterly payments
            - Not separating personal/business expenses
            - Forgetting depreciation deductions
            - Inadequate record keeping
            - Not using accounting software
            
            **Important Deadlines:**
            - April 15: Annual return & Q1 payment
            - June 15: Q2 estimated tax
            - September 15: Q3 estimated tax
            - January 15: Q4 estimated tax
            
            **Professional Help:**
            - Consult agricultural tax specialist
            - Plan for major equipment purchases
            - Review tax strategy annually
            """)
        
        st.info("""
        ### 📚 Helpful Resources
        
        - **ITR Form**: Income Tax Return for individuals
        - **Schedule FSI**: Farming Income Schedule
        - **Form 4**: Depreciation and Amortization
        - **State Agricultural Extension Office**: Local tax guidance
        - **GST Registration**: If applicable
        
        💡 **Tip:** Consider working with a CPA who specializes in agricultural taxation for personalized advice.
        """)

if __name__ == "__main__":
    main()

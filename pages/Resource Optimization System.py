import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import numpy as np
from datetime import datetime, timedelta

st.set_page_config(
    page_title="Resource Optimization System",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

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
    
    .metric-card {
        background: linear-gradient(135deg, rgba(34, 197, 94, 0.15) 0%, rgba(6, 182, 212, 0.15) 100%);
        padding: 20px;
        border-radius: 12px;
        border: 2px solid rgba(34, 197, 94, 0.3);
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

def show():
    st.markdown("""
    <div style="background: linear-gradient(135deg, rgba(34, 197, 94, 0.15) 0%, rgba(6, 182, 212, 0.15) 100%); 
                padding: 30px; border-radius: 15px; border: 2px solid rgba(34, 197, 94, 0.3); margin-bottom: 20px;">
        <h1 style="color: #f0fdf4; margin: 0;">⚡ Resource Optimization System</h1>
        <p style="color: #cbd5e1; margin: 5px 0 0 0;">Maximize Efficiency, Minimize Waste</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">💧 Water Efficiency</div>
        <div style="font-size: 1.8rem; color: #22c55e; font-weight: 700;">72%</div>
        <div style="color: #86efac; font-size: 0.8rem;">+8%</div></div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">⚡ Energy Savings</div>
        <div style="font-size: 1.8rem; color: #06b6d4; font-weight: 700;">₹45,200</div>
        <div style="color: #86efac; font-size: 0.8rem;">+₹12,300</div></div>""", unsafe_allow_html=True)
    with col3:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">📊 Resource Score</div>
        <div style="font-size: 1.8rem; color: #f59e0b; font-weight: 700;">84/100</div>
        <div style="color: #86efac; font-size: 0.8rem;">+9 points</div></div>""", unsafe_allow_html=True)
    with col4:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">🌱 Waste Reduction</div>
        <div style="font-size: 1.8rem; color: #10b981; font-weight: 700;">35%</div>
        <div style="color: #86efac; font-size: 0.8rem;">+7%</div></div>""", unsafe_allow_html=True)
    
    st.divider()
    
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "💧 Water", "⚡ Energy", "🌱 Inputs", "👥 Labor", "📊 Overview"
    ])
    
    with tab1:
        show_water_optimization()
    with tab2:
        show_energy_optimization()
    with tab3:
        show_input_optimization()
    with tab4:
        show_labor_optimization()
    with tab5:
        show_overview()

def show_water_optimization():
    st.markdown("### 💧 Water Resource Optimization")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Daily Usage</div>
        <div style="font-size: 1.5rem; color: #22c55e; font-weight: 700;">8,500 L</div>
        <div style="color: #86efac; font-size: 0.8rem;">-1,200 L</div></div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Efficiency</div>
        <div style="font-size: 1.5rem; color: #06b6d4; font-weight: 700;">72%</div>
        <div style="color: #86efac; font-size: 0.8rem;">+8%</div></div>""", unsafe_allow_html=True)
    with col3:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Cost Savings</div>
        <div style="font-size: 1.5rem; color: #f59e0b; font-weight: 700;">₹18,400</div>
        <div style="color: #86efac; font-size: 0.8rem;">+₹3,200</div></div>""", unsafe_allow_html=True)
    with col4:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Waste</div>
        <div style="font-size: 1.5rem; color: #ef4444; font-weight: 700;">28%</div>
        <div style="color: #86efac; font-size: 0.8rem;">-8%</div></div>""", unsafe_allow_html=True)
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("##### 📈 30-Day Water Usage Trend")
        dates = pd.date_range(end=datetime.now(), periods=30, freq='D')
        actual_usage = np.random.randint(7500, 9500, 30)
        optimal_usage = np.random.randint(6000, 7500, 30)
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=dates, y=actual_usage, mode='lines+markers', name='Actual Usage', 
                                line=dict(color='#ef4444', width=2), fill='tozeroy'))
        fig.add_trace(go.Scatter(x=dates, y=optimal_usage, mode='lines', name='Optimal Usage',
                                line=dict(color='#22c55e', width=2, dash='dash')))
        fig.update_layout(xaxis_title="Date", yaxis_title="Water Usage (L)", height=350, 
                         paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0.1)')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("##### 🎯 Water Distribution by Field")
        fields = ['Field A', 'Field B', 'Field C', 'Field D', 'Field E']
        usage = [1800, 1500, 2100, 1600, 1500]
        optimal = [1500, 1300, 1700, 1400, 1300]
        
        fig = go.Figure()
        fig.add_trace(go.Bar(name='Current', x=fields, y=usage, marker_color='#636EFA'))
        fig.add_trace(go.Bar(name='Optimal', x=fields, y=optimal, marker_color='#22c55e', opacity=0.7))
        fig.update_layout(barmode='group', xaxis_title="Field", yaxis_title="Water Usage (L/day)", height=350,
                         paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0.1)')
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("##### 🎯 Water Optimization Opportunities")
    
    opportunities = [
        {
            "opportunity": "Switch to Drip Irrigation",
            "current": "Sprinkler in Fields B & D",
            "potential": "40% water savings",
            "investment": "₹85,000",
            "annual_savings": "₹52,000",
            "roi": "15 months",
            "impact": "High"
        },
        {
            "opportunity": "Optimize Irrigation Timing",
            "current": "Mid-day watering",
            "potential": "25% reduction in evaporation",
            "investment": "₹5,000",
            "annual_savings": "₹18,000",
            "roi": "3 months",
            "impact": "Medium"
        },
        {
            "opportunity": "Install Soil Moisture Sensors",
            "current": "Manual monitoring",
            "potential": "30% precision improvement",
            "investment": "₹25,000",
            "annual_savings": "₹32,000",
            "roi": "9 months",
            "impact": "High"
        },
        {
            "opportunity": "Rainwater Harvesting System",
            "current": "No collection system",
            "potential": "15% water independence",
            "investment": "₹1,20,000",
            "annual_savings": "₹45,000",
            "roi": "32 months",
            "impact": "Medium"
        }
    ]
    
    for idx, opp in enumerate(opportunities):
        title = opp['opportunity']
        potential = opp['potential']
        with st.expander(f"💧 {title} - {potential}", expanded=False):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown(f"**Current:** {opp['current']}")
                st.markdown(f"**Investment:** {opp['investment']}")
            with col2:
                st.markdown(f"**Annual Savings:** {opp['annual_savings']}")
                st.markdown(f"**ROI Period:** {opp['roi']}")
            with col3:
                st.markdown(f"**Impact:** {opp['impact']}")
                if st.button("✅ Implement", key=f'water_{idx}', use_container_width=True):
                    st.success("✅ Added to implementation plan!")

def show_energy_optimization():
    st.markdown("### ⚡ Energy Resource Optimization")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Daily Consumption</div>
        <div style="font-size: 1.5rem; color: #22c55e; font-weight: 700;">145 kWh</div>
        <div style="color: #86efac; font-size: 0.8rem;">-25 kWh</div></div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Monthly Cost</div>
        <div style="font-size: 1.5rem; color: #06b6d4; font-weight: 700;">₹28,400</div>
        <div style="color: #86efac; font-size: 0.8rem;">-₹5,200</div></div>""", unsafe_allow_html=True)
    with col3:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Efficiency Score</div>
        <div style="font-size: 1.5rem; color: #f59e0b; font-weight: 700;">78/100</div>
        <div style="color: #86efac; font-size: 0.8rem;">+12</div></div>""", unsafe_allow_html=True)
    with col4:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Green Energy</div>
        <div style="font-size: 1.5rem; color: #10b981; font-weight: 700;">15%</div>
        <div style="color: #86efac; font-size: 0.8rem;">+8%</div></div>""", unsafe_allow_html=True)
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("##### 📊 Energy by Source")
        sources = ['Irrigation Pumps', 'Cold Storage', 'Lighting', 'Equipment', 'Other']
        consumption = [45, 30, 10, 12, 3]
        
        fig = go.Figure(data=[go.Pie(labels=sources, values=consumption, hole=0.4, 
                            marker=dict(colors=['#22c55e', '#06b6d4', '#f59e0b', '#ef4444', '#8b5cf6']),
                            textinfo='label+percent')])
        fig.update_layout(title="Energy Distribution (%)", height=350, 
                         paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("##### ⏰ Hourly Energy Consumption")
        hours = list(range(24))
        consumption_data = [10, 8, 6, 5, 5, 6, 8, 12, 15, 14, 16, 18, 20, 19, 17, 16, 18, 20, 19, 18, 16, 14, 12, 11]
        
        fig = go.Figure()
        colors = ['#ef4444' if c > 18 else '#f59e0b' if c > 15 else '#22c55e' for c in consumption_data]
        fig.add_trace(go.Bar(x=hours, y=consumption_data, marker_color=colors, text=consumption_data, textposition='outside'))
        fig.update_layout(xaxis_title="Hour of Day", yaxis_title="Consumption (kWh)", height=350,
                         paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0.1)')
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("##### ⚡ Energy Optimization Recommendations")
    
    energy_opps = [
        {"action": "☀️ Install Solar Panels (5 kW)", "savings": "₹72,000/year", "investment": "₹2,50,000", "roi": "42 months", "reduction": "35% energy cost", "priority": "High"},
        {"action": "🔋 Use Battery Storage", "savings": "₹28,000/year", "investment": "₹1,20,000", "roi": "52 months", "reduction": "Peak hour savings", "priority": "Medium"},
        {"action": "💡 LED Lighting Upgrade", "savings": "₹12,000/year", "investment": "₹18,000", "roi": "18 months", "reduction": "60% lighting cost", "priority": "High"},
        {"action": "⏰ Load Shifting", "savings": "₹15,000/year", "investment": "₹8,000", "roi": "6 months", "reduction": "25% cost reduction", "priority": "High"},
        {"action": "🔧 Pump Efficiency Upgrade", "savings": "₹32,000/year", "investment": "₹65,000", "roi": "24 months", "reduction": "30% pump energy", "priority": "Medium"}
    ]
    
    for idx, opp in enumerate(energy_opps):
        title = opp['action']
        savings = opp['savings']
        with st.expander(f"⚡ {title} - {savings}", expanded=False):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown(f"**Investment:** {opp['investment']}")
                st.markdown(f"**ROI Period:** {opp['roi']}")
            with col2:
                st.markdown(f"**Reduction:** {opp['reduction']}")
                st.markdown(f"**Priority:** {opp['priority']}")
            with col3:
                if st.button("✅ Add to Plan", key=f'energy_{idx}', use_container_width=True):
                    st.success("✅ Added to implementation plan!")

def show_input_optimization():
    st.markdown("### 🌱 Input Resource Optimization")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Fertilizer Efficiency</div>
        <div style="font-size: 1.5rem; color: #22c55e; font-weight: 700;">75%</div>
        <div style="color: #86efac; font-size: 0.8rem;">+12%</div></div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Seed Optimization</div>
        <div style="font-size: 1.5rem; color: #06b6d4; font-weight: 700;">92%</div>
        <div style="color: #86efac; font-size: 0.8rem;">+5%</div></div>""", unsafe_allow_html=True)
    with col3:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Pesticide Reduction</div>
        <div style="font-size: 1.5rem; color: #f59e0b; font-weight: 700;">35%</div>
        <div style="color: #86efac; font-size: 0.8rem;">+18%</div></div>""", unsafe_allow_html=True)
    with col4:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Cost Savings</div>
        <div style="font-size: 1.5rem; color: #10b981; font-weight: 700;">₹52,300</div>
        <div style="color: #86efac; font-size: 0.8rem;">+₹15,200</div></div>""", unsafe_allow_html=True)
    
    st.divider()
    
    st.markdown("##### 🌾 Fertilizer Management Recommendations")
    
    input_opps = pd.DataFrame({
        'Input': ['Nitrogen Fertilizer', 'Pesticides', 'Seeds', 'Micronutrients', 'Organic Matter'],
        'Current Use': ['48 kg/acre', '5.2 L/acre', '110 kg/acre', 'Minimal', '2 tons/acre'],
        'Optimal Use': ['42 kg/acre', '3.8 L/acre', '105 kg/acre', 'Regular foliar', '3.5 tons/acre'],
        'Potential Savings': ['₹8,500/year', '₹12,400/year', '₹6,200/year', 'Better yield', '₹15,000/year'],
        'Priority': ['Medium', 'High', 'Low', 'High', 'High']
    })
    
    st.dataframe(input_opps, use_container_width=True, hide_index=True)
    
    st.markdown("##### 💡 Precision Application Benefits")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.info("**Variable Rate Application**\n\n✓ 25% input reduction\n✓ Better uniformity\n✓ Higher ROI")
    with col2:
        st.success("**Soil-Based Mapping**\n\n✓ Nutrient-specific zones\n✓ Targeted application\n✓ Less waste")
    with col3:
        st.warning("**Real-time Monitoring**\n\n✓ Adjust on-the-fly\n✓ Data-driven decisions\n✓ Continuous improvement")

def show_labor_optimization():
    st.markdown("### 👥 Labor Resource Optimization")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Team Size</div>
        <div style="font-size: 1.5rem; color: #22c55e; font-weight: 700;">12 workers</div>
        <div style="color: #86efac; font-size: 0.8rem;">Optimal</div></div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Productivity</div>
        <div style="font-size: 1.5rem; color: #06b6d4; font-weight: 700;">425 kg/hr</div>
        <div style="color: #86efac; font-size: 0.8rem;">+45 kg/hr</div></div>""", unsafe_allow_html=True)
    with col3:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Efficiency</div>
        <div style="font-size: 1.5rem; color: #f59e0b; font-weight: 700;">87%</div>
        <div style="color: #86efac; font-size: 0.8rem;">+9%</div></div>""", unsafe_allow_html=True)
    with col4:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Cost per Unit</div>
        <div style="font-size: 1.5rem; color: #10b981; font-weight: 700;">₹2.8</div>
        <div style="color: #86efac; font-size: 0.8rem;">-₹0.4</div></div>""", unsafe_allow_html=True)
    
    st.divider()
    
    st.markdown("##### 🎯 Labor Optimization Strategies")
    
    strategies = [
        {"strategy": "🤖 Automate Irrigation", "current": "Manual valve operation", "benefit": "Save 15 hours/week", "investment": "₹45,000", "annual_savings": "₹78,000"},
        {"strategy": "📱 Mobile Task Management", "current": "Paper-based assignment", "benefit": "20% productivity gain", "investment": "₹12,000", "annual_savings": "₹45,000"},
        {"strategy": "🎓 Skill Training Program", "current": "Basic training only", "benefit": "30% efficiency", "investment": "₹25,000/year", "annual_savings": "₹92,000"},
        {"strategy": "⏱️ Task Scheduling System", "current": "Ad-hoc scheduling", "benefit": "Better allocation", "investment": "₹8,000", "annual_savings": "₹35,000"}
    ]
    
    for idx, strat in enumerate(strategies):
        title = strat['strategy']
        benefit = strat['benefit']
        with st.expander(f"👥 {title} - {benefit}", expanded=False):
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"**Current:** {strat['current']}")
                st.markdown(f"**Investment:** {strat['investment']}")
            with col2:
                st.markdown(f"**Annual Savings:** {strat['annual_savings']}")
                if st.button("✅ Implement", key=f'labor_{idx}', use_container_width=True):
                    st.success("✅ Strategy added to plan!")

def show_overview():
    st.markdown("### 📊 Resource Optimization Overview")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Overall Efficiency</div>
        <div style="font-size: 1.8rem; color: #22c55e; font-weight: 700;">81/100</div>
        <div style="color: #86efac; font-size: 0.8rem;">+8 points</div></div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Total Annual Savings</div>
        <div style="font-size: 1.8rem; color: #06b6d4; font-weight: 700;">₹2,45,600</div>
        <div style="color: #86efac; font-size: 0.8rem;">+₹45,200</div></div>""", unsafe_allow_html=True)
    with col3:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">ROI on Optimization</div>
        <div style="font-size: 1.8rem; color: #f59e0b; font-weight: 700;">4.8x</div>
        <div style="color: #86efac; font-size: 0.8rem;">+0.7x</div></div>""", unsafe_allow_html=True)
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("##### 💰 Annual Cost by Resource")
        resources_cost = ['Water', 'Energy', 'Fertilizer', 'Pesticides', 'Seeds', 'Labor']
        costs = [85000, 340000, 280000, 95000, 120000, 780000]
        
        fig = go.Figure(data=[go.Bar(x=resources_cost, y=costs, marker_color=['#22c55e', '#06b6d4', '#f59e0b', '#ef4444', '#8b5cf6', '#06b6d4'],
                                    text=[f"₹{c:,}" for c in costs], textposition='outside')])
        fig.update_layout(yaxis_title="Annual Cost (₹)", height=350, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0.1)')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("##### 📈 Potential Savings")
        savings = [18000, 72000, 52000, 32000, 15000, 78000]
        
        fig = go.Figure(data=[go.Bar(x=resources_cost, y=savings, marker_color='#22c55e',
                                    text=[f"₹{s:,}" for s in savings], textposition='outside')])
        fig.update_layout(yaxis_title="Annual Savings (₹)", height=350, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0.1)')
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("##### 🎯 Action Plan Summary")
    
    action_plan = pd.DataFrame({
        'Priority': ['🔴 High', '🔴 High', '🟡 Medium', '🟡 Medium', '🟢 Low'],
        'Action': ['Drip irrigation', 'LED lighting', 'Precision fertilizer', 'Soil sensors', 'Rainwater harvesting'],
        'Resource': ['Water', 'Energy', 'Fertilizer', 'Water', 'Water'],
        'Investment': ['₹85,000', '₹18,000', '₹35,000', '₹25,000', '₹1,20,000'],
        'Annual Savings': ['₹52,000', '₹12,000', '₹28,000', '₹32,000', '₹45,000'],
        'ROI Period': ['15 months', '18 months', '15 months', '9 months', '32 months']
    })
    
    st.dataframe(action_plan, use_container_width=True, hide_index=True)
    
    st.markdown("##### ⏱️ Implementation Timeline")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.info("**Short-term (1-3 months)**\n\n✓ LED lighting\n✓ Irrigation timing\n✓ Labor scheduling")
    with col2:
        st.warning("**Mid-term (3-6 months)**\n\n✓ Soil sensors\n✓ Drip irrigation\n✓ Precision fertilizer")
    with col3:
        st.success("**Long-term (6-12 months)**\n\n✓ Solar panels\n✓ Rainwater harvesting\n✓ Advanced automation")

if __name__ == "__main__":
    show()

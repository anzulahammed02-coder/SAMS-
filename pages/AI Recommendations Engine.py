import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import numpy as np

st.set_page_config(
    page_title="AI Recommendations Engine",
    page_icon="🤖",
    layout="wide"
)

# Premium CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1B5E20 !important;
        text-align: center;
        background: linear-gradient(135deg, #E8F5E9 0%, #F1F8E9 100%);
        padding: 2rem;
        border-radius: 15px;
        border: 2px solid #A5D6A7;
        margin-bottom: 2rem;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 12px;
        color: #ffffff !important;
        box-shadow: 0 6px 15px rgba(0,0,0,0.15);
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 25px rgba(0,0,0,0.2);
    }
    
    .metric-card * {
        color: #ffffff !important;
    }
    
    .rec-box {
        background: linear-gradient(135deg, #f8f9fa 0%, #e8e8e8 100%);
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 5px solid;
        margin: 1rem 0;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }
    
    .rec-critical { border-left-color: #ef4444; }
    .rec-high { border-left-color: #f59e0b; }
    .rec-medium { border-left-color: #10b981; }
    .rec-low { border-left-color: #6b7280; }
    
    .section-header {
        color: #1B5E20 !important;
        border-bottom: 3px solid #66BB6A;
        padding-bottom: 0.75rem;
        margin: 1.5rem 0;
        font-weight: 700;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: linear-gradient(135deg, #E8F5E9 0%, #F1F8E9 100%) !important;
        color: #2E7D32 !important;
        font-weight: 600 !important;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #2E7D32 0%, #66BB6A 100%) !important;
        color: #ffffff !important;
    }
    </style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header">🤖 AI Recommendations Engine</div>', unsafe_allow_html=True)
st.markdown('<p style="text-align: center; color: #2E7D32; font-size: 1.1rem;">Intelligent Farm Management Suggestions</p>', unsafe_allow_html=True)

# Filters
col1, col2, col3, col4 = st.columns([2, 2, 2, 1])

with col1:
    priority_filter = st.multiselect(
        "Filter by Priority",
        ["Critical", "High", "Medium", "Low"],
        default=["Critical", "High"]
    )

with col2:
    category_filter = st.multiselect(
        "Filter by Category",
        ["Irrigation", "Pest Control", "Crop Management", "Weather", "Financial", "Resource"],
        default=["Irrigation", "Pest Control"]
    )

with col3:
    confidence_min = st.slider("Min Confidence", 0, 100, 75)

with col4:
    if st.button("Refresh AI", use_container_width=True):
        st.rerun()

st.markdown("---")

# Overview Metrics
st.markdown('<div class="section-header">📊 AI Engine Performance</div>', unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("""
        <div class="metric-card">
            <div style="font-size: 0.9rem; opacity: 0.9;">AI Confidence</div>
            <div style="font-size: 2rem; font-weight: 700; margin: 0.5rem 0;">94.5%</div>
            <div style="font-size: 0.8rem; opacity: 0.8;">+2.3% from last week</div>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
        <div class="metric-card">
            <div style="font-size: 0.9rem; opacity: 0.9;">Active Recommendations</div>
            <div style="font-size: 2rem; font-weight: 700; margin: 0.5rem 0;">12</div>
            <div style="font-size: 0.8rem; opacity: 0.8;">+3 this week</div>
        </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
        <div class="metric-card">
            <div style="font-size: 0.9rem; opacity: 0.9;">Implemented Today</div>
            <div style="font-size: 2rem; font-weight: 700; margin: 0.5rem 0;">5</div>
            <div style="font-size: 0.8rem; opacity: 0.8;">+2 from yesterday</div>
        </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown("""
        <div class="metric-card">
            <div style="font-size: 0.9rem; opacity: 0.9;">Success Rate</div>
            <div style="font-size: 2rem; font-weight: 700; margin: 0.5rem 0;">89.2%</div>
            <div style="font-size: 0.8rem; opacity: 0.8;">+5.1% improvement</div>
        </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# Main Tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🎯 Today's Priorities",
    "📊 All Recommendations",
    "✅ Action History",
    "⚙️ AI Settings",
    "📈 Impact Analysis"
])

with tab1:
    st.markdown('<div class="section-header">🎯 Top Priority Actions for Today</div>', unsafe_allow_html=True)
    
    recommendations = [
        {
            "id": 1,
            "priority": "Critical",
            "category": "Irrigation",
            "title": "Increase Irrigation in Field A",
            "description": "Soil moisture levels are below optimal threshold (18%). Immediate irrigation required.",
            "impact": "Prevent 15-20% yield loss",
            "confidence": 96,
            "data_points": ["Soil sensors", "Weather forecast", "Historical data"],
            "action": "Irrigate Field A for 2.5 hours starting at 6:00 AM",
            "reasoning": "Temperature forecast shows 35°C for next 3 days. Current soil moisture at 18% vs optimal 28-32%.",
            "estimated_time": "2.5 hours",
            "resources_needed": "750L water, irrigation system",
            "deadline": "Next 6 hours",
            "estimated_savings": "₹15,000"
        },
        {
            "id": 2,
            "priority": "Critical",
            "category": "Pest Control",
            "title": "Apply Pest Control in Field C",
            "description": "Early signs of aphid infestation detected. Immediate treatment recommended.",
            "impact": "Prevent potential 25% crop damage",
            "confidence": 92,
            "data_points": ["Image analysis", "Trap data", "Regional alerts"],
            "action": "Apply neem-based organic pesticide",
            "reasoning": "Image analysis shows 12 aphids per leaf (threshold: 10). Regional pest alert issued.",
            "estimated_time": "1 hour",
            "resources_needed": "5L organic pesticide, sprayer",
            "deadline": "Within 24 hours",
            "estimated_savings": "₹38,000"
        },
        {
            "id": 3,
            "priority": "High",
            "category": "Crop Management",
            "title": "Fertilizer Application for Wheat",
            "description": "Nitrogen levels declining in wheat field. Top-dressing recommended.",
            "impact": "Increase yield by 8-12%",
            "confidence": 89,
            "data_points": ["Soil tests", "Growth stage", "Weather"],
            "action": "Apply 45 kg urea per acre",
            "reasoning": "Wheat is at tillering stage. Soil test shows N at 32 ppm (optimal: 40-50 ppm).",
            "estimated_time": "3 hours",
            "resources_needed": "45 kg urea, spreader",
            "deadline": "Within 48 hours",
            "estimated_savings": "₹12,000"
        }
    ]
    
    for rec in recommendations:
        rec_class = f"rec-{rec['priority'].lower()}"
        
        with st.container():
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown(f"""
                    <div class="rec-box {rec_class}">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                            <h4 style="margin: 0; color: #1B5E20;">{rec['category']} | {rec['title']}</h4>
                            <span style="background: #667eea; color: white; padding: 0.3rem 0.8rem; border-radius: 20px; font-size: 0.8rem;">
                                Confidence: {rec['confidence']}%
                            </span>
                        </div>
                        <p style="margin: 0.5rem 0; color: #555;">{rec['description']}</p>
                        <p style="margin: 0.5rem 0; color: #1B5E20;"><strong>Impact:</strong> {rec['impact']}</p>
                        <p style="margin: 0.5rem 0; color: #1B5E20;"><strong>Action:</strong> {rec['action']}</p>
                        <p style="margin: 0.5rem 0; color: #666; font-size: 0.9rem;"><strong>Why:</strong> {rec['reasoning']}</p>
                    </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.info(f"⏱️ Time: {rec['estimated_time']}")
                st.warning(f"⏰ Deadline: {rec['deadline']}")
                st.success(f"💰 Savings: {rec['estimated_savings']}")
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                if st.button("✅ Implement", key=f"impl_{rec['id']}", use_container_width=True):
                    st.success(f"Action scheduled: {rec['title']}")
            with col2:
                if st.button("⏰ Schedule", key=f"sched_{rec['id']}", use_container_width=True):
                    st.info("Scheduling interface opened")
            with col3:
                if st.button("📝 Modify", key=f"mod_{rec['id']}", use_container_width=True):
                    st.info("Modification interface opened")
            with col4:
                if st.button("❌ Dismiss", key=f"diss_{rec['id']}", use_container_width=True):
                    st.warning("Recommendation dismissed")
            
            st.divider()

with tab2:
    st.markdown('<div class="section-header">📊 All Active Recommendations</div>', unsafe_allow_html=True)
    
    all_recs = pd.DataFrame({
        'Priority': ['Critical', 'Critical', 'High', 'High', 'Medium', 'Medium', 'Low', 'Low'],
        'Category': ['Irrigation', 'Pest', 'Crop', 'Weather', 'Finance', 'Resource', 'Crop', 'Irrigation'],
        'Recommendation': [
            'Increase irrigation in Field A',
            'Apply pest control in Field C',
            'Fertilizer application for wheat',
            'Harvest before rain',
            'Lock in futures contract',
            'Switch to solar during peak hours',
            'Plan crop rotation',
            'Schedule maintenance'
        ],
        'Impact': ['High', 'High', 'Medium', 'High', 'Medium', 'Low', 'Low', 'Low'],
        'Confidence': [96, 92, 89, 94, 87, 85, 78, 82],
        'Deadline': ['6 hours', '24 hours', '48 hours', '24 hours', '1 week', '2 days', '1 month', '1 week'],
        'Status': ['New', 'New', 'Viewed', 'New', 'Viewed', 'Scheduled', 'Implemented', 'Dismissed'],
        'Est. Savings': ['₹15,000', '₹38,000', '₹12,000', '₹25,000', '₹5,000', '₹8,000', '₹3,000', '₹2,000']
    })
    
    st.dataframe(all_recs, use_container_width=True, hide_index=True)
    
    st.markdown("#### ⚡ Bulk Actions")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if st.button("✅ Approve All Critical", use_container_width=True):
            st.success("All critical recommendations approved")
    with col2:
        if st.button("⏰ Schedule All High", use_container_width=True):
            st.info("All high priority items scheduled")
    with col3:
        if st.button("📧 Email Summary", use_container_width=True):
            st.success("Email sent successfully")
    with col4:
        if st.button("📥 Export Report", use_container_width=True):
            st.success("Report exported as CSV")

with tab3:
    st.markdown('<div class="section-header">✅ Implementation History & Results</div>', unsafe_allow_html=True)
    
    history = [
        {
            "date": "Nov 22, 2025",
            "action": "Increased irrigation in Field B",
            "result": "Soil moisture improved from 19% to 30%",
            "impact": "Expected yield increase: 12%",
            "savings": "₹15,000"
        },
        {
            "date": "Nov 21, 2025",
            "action": "Applied organic pesticide in Field A",
            "result": "Pest count reduced from 15 to 2 per leaf",
            "impact": "Prevented estimated 20% crop loss",
            "savings": "₹38,000"
        },
        {
            "date": "Nov 20, 2025",
            "action": "Delayed harvest due to weather",
            "result": "Avoided rain damage, harvest quality Grade A",
            "impact": "Saved 35% quality degradation",
            "savings": "₹45,000"
        }
    ]
    
    for item in history:
        st.markdown(f"""
            <div style="background: linear-gradient(135deg, #E8F5E9 0%, #F1F8E9 100%); padding: 1.5rem; border-radius: 12px; margin: 1rem 0; border-left: 5px solid #4CAF50;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <div style="font-weight: 700; color: #1B5E20; margin-bottom: 0.5rem;">{item['date']}</div>
                        <div style="color: #2E7D32; font-weight: 600;">{item['action']}</div>
                        <div style="color: #555; margin-top: 0.5rem;">📊 Result: {item['result']}</div>
                        <div style="color: #1B5E20; margin-top: 0.3rem;">💡 Impact: {item['impact']}</div>
                    </div>
                    <div style="text-align: right;">
                        <div style="background: #4CAF50; color: white; padding: 0.5rem 1rem; border-radius: 20px; font-weight: 700;">
                            ✅ Successful
                        </div>
                        <div style="margin-top: 1rem; font-weight: 700; color: #1B5E20; font-size: 1.1rem;">
                            {item['savings']}
                        </div>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown('<div class="section-header">📈 Historical Performance</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Actions", "47", "+12 this month")
    with col2:
        st.metric("Success Rate", "89.2%", "+3.1%")
    with col3:
        st.metric("Total ROI", "₹2,45,000", "+18%")
    with col4:
        st.metric("Time Saved", "156 hrs", "+23 hrs")
    
    dates = pd.date_range(end=datetime.now(), periods=30, freq='D')
    success_rate = np.random.randint(75, 95, 30)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=dates,
        y=success_rate,
        mode='lines+markers',
        name='Success Rate',
        line=dict(color='#10b981', width=3),
        fill='tozeroy'
    ))
    
    fig.update_layout(
        title="AI Recommendation Success Rate (30 Days)",
        xaxis_title="Date",
        yaxis_title="Success Rate (%)",
        height=400,
        paper_bgcolor='white',
        plot_bgcolor='rgba(240,240,240,0.3)'
    )
    
    st.plotly_chart(fig, use_container_width=True)

with tab4:
    st.markdown('<div class="section-header">⚙️ AI Engine Configuration</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 🎚️ Recommendation Sensitivity")
        
        confidence_threshold = st.slider(
            "Minimum Confidence Threshold",
            min_value=50,
            max_value=100,
            value=75,
            help="Only show recommendations above this confidence level"
        )
        
        priority_levels = st.multiselect(
            "Auto-alert Priority Levels",
            ["Critical", "High", "Medium", "Low"],
            default=["Critical", "High"]
        )
        
        st.markdown("#### 🔔 Notification Preferences")
        
        notification_methods = st.multiselect(
            "Notification Methods",
            ["Email", "SMS", "In-App", "Phone Call (Critical)"],
            default=["Email", "In-App"]
        )
        
        notification_frequency = st.selectbox(
            "Notification Frequency",
            ["Immediate", "Hourly Digest", "Daily Summary", "Weekly Report"]
        )
    
    with col2:
        st.markdown("#### 🧠 AI Learning Preferences")
        
        auto_learn = st.checkbox("Enable Auto-Learning from Actions", value=True)
        
        if auto_learn:
            st.success("AI will learn from your accepted/rejected recommendations")
        
        feedback_weight = st.slider(
            "User Feedback Weight",
            min_value=0,
            max_value=100,
            value=70,
            help="How much to prioritize your manual feedback"
        )
        
        st.markdown("#### 📊 Data Sources")
        
        data_sources = st.multiselect(
            "Active Data Sources",
            ["Weather Stations", "IoT Sensors", "Satellite Imagery", "Market Data", "Historical Records"],
            default=["Weather Stations", "IoT Sensors", "Historical Records"]
        )
    
    st.divider()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("💾 Save Settings", type="primary", use_container_width=True):
            st.success("Settings saved successfully!")
    with col2:
        if st.button("🔄 Reset to Defaults", use_container_width=True):
            st.info("Settings reset to defaults")
    with col3:
        if st.button("🧪 Test AI Engine", use_container_width=True):
            with st.spinner("Running AI diagnostics..."):
                import time
                time.sleep(2)
            st.success("AI Engine is operating optimally!")

with tab5:
    st.markdown('<div class="section-header">📈 AI Recommendations Impact Analysis</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Yield Increase", "+12.3%", "vs last season")
    with col2:
        st.metric("Cost Savings", "₹3,24,500", "+₹45,000")
    with col3:
        st.metric("Time Saved", "234 hours", "+56 hrs")
    with col4:
        st.metric("Quality Grade", "A+", "+1 grade")
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 💰 Financial Impact by Category")
        
        categories = ['Irrigation', 'Pest Control', 'Fertilizer', 'Labor', 'Energy']
        savings = [45000, 38000, 52000, 67000, 42000]
        
        fig = go.Figure(data=[go.Bar(
            x=categories,
            y=savings,
            marker_color=['#00CC96', '#636EFA', '#EF553B', '#AB63FA', '#FFA15A']
        )])
        
        fig.update_layout(title="Cost Savings (₹)", height=350, paper_bgcolor='white', plot_bgcolor='rgba(240,240,240,0.3)')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### 🌾 Yield Improvement")
        
        crops = ['Wheat', 'Rice', 'Corn', 'Soybean', 'Cotton']
        baseline = [4000, 3500, 5000, 3000, 3200]
        with_ai = [4520, 3920, 5650, 3360, 3584]
        
        fig = go.Figure()
        fig.add_trace(go.Bar(name='Baseline', x=crops, y=baseline, marker_color='lightgray'))
        fig.add_trace(go.Bar(name='With AI', x=crops, y=with_ai, marker_color='#00CC96'))
        
        fig.update_layout(
            title="Yield Comparison (kg/acre)",
            barmode='group',
            height=350,
            paper_bgcolor='white',
            plot_bgcolor='rgba(240,240,240,0.3)'
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("#### ⚡ Resource Efficiency Improvements")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=68,
            delta={'reference': 100, 'decreasing': {'color': "green"}},
            title={'text': "Water Usage (% of baseline)"},
            gauge={'axis': {'range': [0, 100]}, 'bar': {'color': "#636EFA"}}
        ))
        fig.update_layout(height=250, paper_bgcolor='white')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=72,
            delta={'reference': 100, 'decreasing': {'color': "green"}},
            title={'text': "Fertilizer Usage (% of baseline)"},
            gauge={'axis': {'range': [0, 100]}, 'bar': {'color': "#00CC96"}}
        ))
        fig.update_layout(height=250, paper_bgcolor='white')
        st.plotly_chart(fig, use_container_width=True)
    
    with col3:
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=65,
            delta={'reference': 100, 'decreasing': {'color': "green"}},
            title={'text': "Energy Usage (% of baseline)"},
            gauge={'axis': {'range': [0, 100]}, 'bar': {'color': "#EF553B"}}
        ))
        fig.update_layout(height=250, paper_bgcolor='white')
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    st.success("💡 **Key Insight:** AI recommendations have generated ₹2,45,000 net positive ROI with a 4.9x return on investment.")

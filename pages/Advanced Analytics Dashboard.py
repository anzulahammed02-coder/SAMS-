import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime

st.set_page_config(
    page_title="Advanced Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

def require_auth(func):
    """Decorator for authentication"""
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper

@require_auth
def show():
    st.title("📊 Advanced Analytics Dashboard")
    st.markdown("### Comprehensive Farm Intelligence & Insights")
    
    # Initialize session state
    if 'analytics_data' not in st.session_state:
        st.session_state.analytics_data = generate_sample_data()
    
    # Time range selector
    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        date_range = st.selectbox(
            "📅 Time Period",
            ["Last 7 Days", "Last 30 Days", "Last 3 Months", "Last Year", "Custom Range"]
        )
    with col2:
        comparison = st.selectbox(
            "📈 Compare With",
            ["Previous Period", "Last Year", "Industry Average", "No Comparison"]
        )
    with col3:
        if st.button("🔄 Refresh Data"):
            st.session_state.analytics_data = generate_sample_data()
            st.rerun()
    
    # Key Metrics Row
    st.markdown("### 📌 Key Performance Indicators")
    kpi_cols = st.columns(5)
    
    metrics = [
        {"label": "Total Revenue", "value": "₹12,45,680", "change": "+15.3%", "icon": "💰"},
        {"label": "Crop Yield", "value": "4,250 kg", "change": "+8.2%", "icon": "🌾"},
        {"label": "Efficiency", "value": "87.5%", "change": "+12.1%", "icon": "⚡"},
        {"label": "Resource Use", "value": "92.3%", "change": "-5.4%", "icon": "💧"},
        {"label": "Profit Margin", "value": "34.2%", "change": "+3.8%", "icon": "📈"}
    ]
    
    for col, metric in zip(kpi_cols, metrics):
        with col:
            delta_color = "normal" if "+" in metric["change"] else "inverse"
            label_text = f"{metric['icon']} {metric['label']}"
            st.metric(
                label=label_text,
                value=metric['value'],
                delta=metric['change']
            )
    
    st.divider()
    
    # Main Analytics Sections
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Performance", "🌱 Crop Analytics", "💰 Financial", "🔬 Predictive", "📋 Reports"
    ])
    
    with tab1:
        show_performance_analytics()
    
    with tab2:
        show_crop_analytics()
    
    with tab3:
        show_financial_analytics()
    
    with tab4:
        show_predictive_analytics()
    
    with tab5:
        show_reports_section()

def show_performance_analytics():
    st.markdown("#### 🎯 Farm Performance Overview")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Multi-metric performance chart
        fig = go.Figure()
        
        dates = pd.date_range(end=datetime.now(), periods=30, freq='D')
        
        fig.add_trace(go.Scatter(
            x=dates, y=np.random.randint(70, 95, 30),
            name='Efficiency %', mode='lines+markers',
            line=dict(color='#00CC96', width=3)
        ))
        
        fig.add_trace(go.Scatter(
            x=dates, y=np.random.randint(60, 90, 30),
            name='Productivity %', mode='lines+markers',
            line=dict(color='#636EFA', width=3)
        ))
        
        fig.add_trace(go.Scatter(
            x=dates, y=np.random.randint(75, 98, 30),
            name='Quality Score %', mode='lines+markers',
            line=dict(color='#EF553B', width=3)
        ))
        
        fig.update_layout(
            title="30-Day Performance Trends",
            xaxis_title="Date",
            yaxis_title="Score (%)",
            hovermode='x unified',
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Resource utilization breakdown
        categories = ['Water', 'Fertilizer', 'Energy', 'Labor', 'Seeds']
        values = [85, 92, 78, 88, 95]
        targets = [90, 90, 85, 90, 95]
        
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            name='Current',
            y=categories,
            x=values,
            orientation='h',
            marker=dict(color='#00CC96')
        ))
        
        fig.add_trace(go.Bar(
            name='Target',
            y=categories,
            x=targets,
            orientation='h',
            marker=dict(color='#636EFA', opacity=0.5)
        ))
        
        fig.update_layout(
            title="Resource Utilization vs Target",
            xaxis_title="Efficiency (%)",
            barmode='overlay',
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # Detailed metrics table
    st.markdown("#### 📋 Detailed Performance Metrics")
    
    metrics_df = pd.DataFrame({
        'Metric': ['Crop Health Index', 'Soil Quality Score', 'Water Efficiency', 
                   'Pest Resistance', 'Growth Rate', 'Harvest Readiness'],
        'Current': [92, 88, 85, 94, 87, 91],
        'Target': [95, 90, 90, 95, 90, 95],
        'Last Month': [89, 86, 82, 92, 84, 88],
        'Trend': ['↑ +3.4%', '↑ +2.3%', '↑ +3.7%', '↑ +2.2%', '↑ +3.6%', '↑ +3.4%']
    })
    
    st.dataframe(metrics_df, use_container_width=True, hide_index=True)

def show_crop_analytics():
    st.markdown("#### 🌱 Crop Performance Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Crop yield comparison
        crops = ['Wheat', 'Rice', 'Corn', 'Soybean', 'Cotton']
        current_yield = [4200, 3800, 5100, 2900, 3400]
        expected_yield = [4000, 3500, 5000, 3000, 3200]
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            name='Actual Yield (kg/acre)',
            x=crops,
            y=current_yield,
            marker_color='#00CC96'
        ))
        fig.add_trace(go.Bar(
            name='Expected Yield (kg/acre)',
            x=crops,
            y=expected_yield,
            marker_color='#636EFA',
            opacity=0.6
        ))
        
        fig.update_layout(
            title="Crop Yield: Actual vs Expected",
            barmode='group',
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Crop health heatmap
        weeks = ['Week 1', 'Week 2', 'Week 3', 'Week 4']
        health_data = np.random.randint(70, 100, size=(len(crops), len(weeks)))
        
        fig = go.Figure(data=go.Heatmap(
            z=health_data,
            x=weeks,
            y=crops,
            colorscale='Greens',
            text=health_data,
            texttemplate='%{text}%',
            textfont={"size": 12}
        ))
        
        fig.update_layout(
            title="Crop Health Score Heatmap",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # Growth stage analysis
    st.markdown("#### 📈 Growth Stage Analysis")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("**🌱 Germination Phase**\n\nWheat: 95% complete\nRice: 88% complete")
    with col2:
        st.success("**🌿 Vegetative Phase**\n\nCorn: 72% complete\nSoybean: 65% complete")
    with col3:
        st.warning("**🌾 Maturity Phase**\n\nCotton: 45% complete\nWheat: 38% complete")

def show_financial_analytics():
    st.markdown("#### 💰 Financial Performance")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Revenue vs Expenses trend
        months = pd.date_range(end=datetime.now(), periods=12, freq='M')
        revenue = np.random.randint(80000, 150000, 12)
        expenses = np.random.randint(50000, 100000, 12)
        profit = revenue - expenses
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=months, y=revenue, name='Revenue',
            fill='tonexty', line=dict(color='#00CC96', width=3)
        ))
        fig.add_trace(go.Scatter(
            x=months, y=expenses, name='Expenses',
            fill='tozeroy', line=dict(color='#EF553B', width=3)
        ))
        fig.add_trace(go.Scatter(
            x=months, y=profit, name='Profit',
            line=dict(color='#636EFA', width=3, dash='dash')
        ))
        
        fig.update_layout(
            title="12-Month Financial Trend",
            xaxis_title="Month",
            yaxis_title="Amount (₹)",
            hovermode='x unified',
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Cost breakdown pie chart
        categories = ['Labor', 'Seeds', 'Fertilizer', 'Water', 'Energy', 'Equipment', 'Other']
        costs = [25000, 18000, 22000, 12000, 15000, 20000, 8000]
        
        fig = go.Figure(data=[go.Pie(
            labels=categories,
            values=costs,
            hole=0.4,
            marker=dict(colors=px.colors.qualitative.Set3)
        )])
        
        fig.update_layout(
            title="Cost Distribution by Category",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # ROI Analysis
    st.markdown("#### 📊 Return on Investment Analysis")
    
    roi_data = pd.DataFrame({
        'Crop': ['Wheat', 'Rice', 'Corn', 'Soybean', 'Cotton'],
        'Investment (₹)': [45000, 52000, 38000, 41000, 48000],
        'Revenue (₹)': [68000, 74000, 59000, 58000, 71000],
        'ROI (%)': [51.1, 42.3, 55.3, 41.5, 47.9],
        'Break-even Days': [85, 92, 78, 88, 86]
    })
    
    st.dataframe(roi_data, use_container_width=True, hide_index=True)

def show_predictive_analytics():
    st.markdown("#### 🔮 Predictive Analytics & Forecasts")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Yield prediction
        st.markdown("##### 📈 Yield Forecast (Next 6 Months)")
        
        months = pd.date_range(start=datetime.now(), periods=6, freq='M')
        predicted = np.random.randint(4000, 5500, 6)
        confidence_upper = predicted + np.random.randint(200, 500, 6)
        confidence_lower = predicted - np.random.randint(200, 500, 6)
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=months, y=confidence_upper,
            fill=None, mode='lines',
            line_color='rgba(99, 110, 250, 0)',
            showlegend=False
        ))
        
        fig.add_trace(go.Scatter(
            x=months, y=confidence_lower,
            fill='tonexty',
            mode='lines',
            line_color='rgba(99, 110, 250, 0)',
            name='Confidence Interval',
            fillcolor='rgba(99, 110, 250, 0.2)'
        ))
        
        fig.add_trace(go.Scatter(
            x=months, y=predicted,
            name='Predicted Yield',
            line=dict(color='#636EFA', width=3),
            mode='lines+markers'
        ))
        
        fig.update_layout(
            title="Expected Yield Trend",
            yaxis_title="Yield (kg)",
            height=350
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Risk assessment
        st.markdown("##### ⚠️ Risk Assessment")
        
        risks = pd.DataFrame({
            'Risk Factor': ['Pest Attack', 'Disease', 'Weather', 'Water Shortage', 'Market Price'],
            'Probability': [25, 15, 35, 20, 30],
            'Impact': ['Medium', 'Low', 'High', 'Medium', 'High'],
            'Status': ['🟡 Monitor', '🟢 Low', '🔴 Alert', '🟡 Monitor', '🟡 Monitor']
        })
        
        st.dataframe(risks, use_container_width=True, hide_index=True)
        
        st.info("**AI Recommendation:** Increase irrigation frequency by 15% in the next 2 weeks to mitigate water shortage risk.")
    
    # Machine Learning Insights
    st.markdown("#### 🤖 ML-Powered Insights")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Optimal Harvest Date", "Dec 28, 2025", "12 days early")
    with col2:
        st.metric("Expected Quality Grade", "A+", "+1 grade")
    with col3:
        st.metric("Market Price Peak", "Jan 5, 2026", "₹450/kg")

def show_reports_section():
    st.markdown("#### 📋 Analytics Reports")
    
    report_type = st.selectbox(
        "Select Report Type",
        ["Executive Summary", "Detailed Performance", "Financial Statement", 
         "Crop Analysis", "Resource Utilization", "Custom Report"]
    )
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        report_period = st.selectbox("Period", ["Weekly", "Monthly", "Quarterly", "Yearly"])
    with col2:
        report_format = st.selectbox("Format", ["PDF", "Excel", "CSV", "PowerPoint"])
    with col3:
        if st.button("📥 Generate Report", type="primary"):
            st.success(f"✅ {report_type} report generated successfully!")
            st.download_button(
                label="Download Report",
                data="Sample report data",
                file_name=f"farm_report_{datetime.now().strftime('%Y%m%d')}.{report_format.lower()}",
                mime="application/octet-stream"
            )
    
    # Scheduled reports
    st.markdown("#### ⏰ Scheduled Reports")
    
    scheduled = pd.DataFrame({
        'Report': ['Weekly Performance', 'Monthly Financial', 'Crop Health'],
        'Frequency': ['Every Monday', 'First of Month', 'Every Friday'],
        'Recipients': ['admin@farm.com', 'finance@farm.com', 'manager@farm.com'],
        'Last Sent': ['Oct 21, 2025', 'Oct 1, 2025', 'Oct 18, 2025'],
        'Status': ['✅ Active', '✅ Active', '✅ Active']
    })
    
    st.dataframe(scheduled, use_container_width=True, hide_index=True)
    
    if st.button("➕ Add New Scheduled Report"):
        st.info("New scheduled report configuration would open here")

def generate_sample_data():
    """Generate sample analytics data"""
    return {
        'timestamp': datetime.now(),
        'metrics': {
            'revenue': 1245680,
            'yield': 4250,
            'efficiency': 87.5
        }
    }

if __name__ == "__main__":
    show()

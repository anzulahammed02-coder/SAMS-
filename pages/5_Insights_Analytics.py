import numpy as np
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import sys
import os

# Fix import path - CRITICAL for Streamlit pages
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)


try:
    from utils.iot_simulator import generate_dataset
    from utils.database_setup import AgricultureDatabase
except Exception as e:
    st.error(f"⚠️ Import Error: {e}")
    st.info("💡 Run: python init_database.py first")
    st.stop()

st.set_page_config(
    page_title="Analytics & Insights",
    page_icon="📈",
    layout="wide"
)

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
    translator.load_page_translations('ai_prediction')
    
    def t(key):
        return translator.t(key)
except:
    # Fallback if translation fails
    def t(key):
        fallback_translations = {
            'page_title': 'AI Prediction System',
            'page_subtitle': 'Advanced machine learning predictions for smart farming decisions',
            'logout': 'Logout',
            'logout_success': 'Logged out successfully!',
            'back_home': 'Back to Home',
        }
        return fallback_translations.get(key, key)






# Initialize
if 'db' not in st.session_state:
    st.session_state.db = AgricultureDatabase(db_path="database/agriculture.db")

    

# Header
st.title("📈 Analytics & Insights Dashboard")
st.markdown("Comprehensive data analysis and visualization for informed decision-making")
st.markdown("---")

# Sidebar - Filters
with st.sidebar:
    st.header("🎯 Data Filters")
    
    date_range = st.date_input(
        "Select Date Range",
        value=(datetime.now() - timedelta(days=7), datetime.now()),
        max_value=datetime.now()
    )
    
    st.markdown("---")
    
    # Generate sample data option
    if st.button("📊 Generate Sample Data", use_container_width=True):
        with st.spinner("Generating analytics data..."):
            sample_data = generate_dataset(days=30, readings_per_day=24)
            st.session_state.analytics_data = sample_data
            st.success("✅ Sample data generated!")
            st.rerun()
    
    st.markdown("---")
    
    # Report generation
    st.subheader("📄 Reports")
    
    report_type = st.selectbox(
        "Select Report Type",
        ["Daily Summary", "Weekly Report", "Monthly Analysis", "Custom Period"]
    )
    
    if st.button("📥 Generate Report", use_container_width=True):
        st.info("Report generation coming soon!")



        

# Check for data
if 'analytics_data' not in st.session_state:
    st.warning("⚠️ No analytics data available. Generate sample data from the sidebar.")
    
    # Show preview
    col1, col2, col3 = st.columns(3)
    with col1:
        st.info("**📊 Comprehensive Charts**\n\nVisualize trends in temperature, humidity, moisture, and more")
    with col2:
        st.info("**🔍 Pattern Recognition**\n\nIdentify optimal conditions and anomalies in your data")
    with col3:
        st.info("**📈 Forecasting**\n\nPredict future conditions based on historical patterns")
    
    st.stop()

data = st.session_state.analytics_data

# Convert timestamp
data['timestamp'] = pd.to_datetime(data['timestamp'])
data['date'] = data['timestamp'].dt.date
data['hour'] = data['timestamp'].dt.hour

# Main Dashboard
tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "🌡️ Environmental Trends", "💧 Water Management", "🎯 Recommendations"])

with tab1:
    st.header("📊 System Overview")
    
    # KPI Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_temp = data['temperature'].mean()
        st.metric(
            "Avg Temperature",
            f"{avg_temp:.1f}°C",
            delta=f"{data['temperature'].iloc[-1] - avg_temp:.1f}°C"
        )
    
    with col2:
        avg_moisture = data['soil_moisture'].mean()
        st.metric(
            "Avg Soil Moisture",
            f"{avg_moisture:.1f}%",
            delta=f"{data['soil_moisture'].iloc[-1] - avg_moisture:.1f}%"
        )
    
    with col3:
        irrigation_needed = data['irrigation_needed'].sum() if 'irrigation_needed' in data.columns else 0
        st.metric(
            "Irrigation Events",
            irrigation_needed,
            delta=f"{(irrigation_needed/len(data)*100):.1f}% of time"
        )
    
    with col4:
        optimal_conditions = ((data['soil_moisture'] >= 60) & 
                             (data['soil_moisture'] <= 80) & 
                             (data['temperature'] >= 20) & 
                             (data['temperature'] <= 30)).sum()
        st.metric(
            "Optimal Conditions",
            f"{(optimal_conditions/len(data)*100):.1f}%",
            delta="Target: >70%"
        )
    
    st.markdown("---")
    
    # Multi-sensor overview
    st.subheader("🌐 All Sensors Overview (Last 7 Days)")
    
    # Daily averages
    daily_avg = data.groupby('date').agg({
        'temperature': 'mean',
        'humidity': 'mean',
        'soil_moisture': 'mean',
        'soil_ph': 'mean'
    }).reset_index()
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=daily_avg['date'], y=daily_avg['temperature'],
        name='Temperature (°C)', mode='lines+markers',
        line=dict(color='#FF6B6B', width=2)
    ))
    
    fig.add_trace(go.Scatter(
        x=daily_avg['date'], y=daily_avg['humidity'],
        name='Humidity (%)', mode='lines+markers',
        line=dict(color='#4ECDC4', width=2)
    ))
    
    fig.add_trace(go.Scatter(
        x=daily_avg['date'], y=daily_avg['soil_moisture'],
        name='Soil Moisture (%)', mode='lines+markers',
        line=dict(color='#95E1D3', width=2)
    ))
    
    fig.update_layout(
        title='Daily Average Sensor Readings',
        xaxis_title='Date',
        yaxis_title='Value',
        height=400,
        hovermode='x unified',
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Distribution analysis
    st.subheader("📊 Data Distribution")
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig = px.histogram(
            data,
            x='temperature',
            nbins=30,
            title='Temperature Distribution',
            labels={'temperature': 'Temperature (°C)', 'count': 'Frequency'},
            color_discrete_sequence=['#FF6B6B']
        )
        fig.add_vline(x=data['temperature'].mean(), line_dash="dash", 
                     annotation_text=f"Mean: {data['temperature'].mean():.1f}°C")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = px.histogram(
            data,
            x='soil_moisture',
            nbins=30,
            title='Soil Moisture Distribution',
            labels={'soil_moisture': 'Soil Moisture (%)', 'count': 'Frequency'},
            color_discrete_sequence=['#95E1D3']
        )
        fig.add_vline(x=data['soil_moisture'].mean(), line_dash="dash",
                     annotation_text=f"Mean: {data['soil_moisture'].mean():.1f}%")
        st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.header("🌡️ Environmental Trends")
    
    # Hourly patterns
    st.subheader("⏰ Hourly Patterns")
    
    hourly_avg = data.groupby('hour').agg({
        'temperature': 'mean',
        'humidity': 'mean',
        'light_intensity': 'mean'
    }).reset_index()
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig = px.line(
            hourly_avg,
            x='hour',
            y=['temperature', 'humidity'],
            title='Temperature vs Humidity (24-hour cycle)',
            labels={'value': 'Value', 'hour': 'Hour of Day', 'variable': 'Sensor'}
        )
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = px.area(
            hourly_avg,
            x='hour',
            y='light_intensity',
            title='Light Intensity Pattern',
            labels={'light_intensity': 'Light (lux)', 'hour': 'Hour of Day'}
        )
        fig.update_traces(line_color='#FFA502')
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)
    
    # Correlation analysis
    st.subheader("🔗 Correlation Analysis")
    
    correlation_data = data[['temperature', 'humidity', 'soil_moisture', 'light_intensity', 'soil_ph']].corr()
    
    fig = px.imshow(
        correlation_data,
        title='Sensor Correlation Matrix',
        color_continuous_scale='RdBu_r',
        aspect='auto',
        labels=dict(color="Correlation")
    )
    fig.update_layout(height=500)
    st.plotly_chart(fig, use_container_width=True)
    
    st.info("""
    **💡 Understanding Correlations:**
    - Positive correlation (red): Variables increase together
    - Negative correlation (blue): One increases as the other decreases
    - Values close to 0: Little to no relationship
    """)

with tab3:
    st.header("💧 Water Management Analysis")
    
    if 'irrigation_needed' in data.columns:
        # Irrigation patterns
        st.subheader("🚿 Irrigation Patterns")
        
        daily_irrigation = data.groupby('date')['irrigation_needed'].sum().reset_index()
        
        fig = px.bar(
            daily_irrigation,
            x='date',
            y='irrigation_needed',
            title='Daily Irrigation Requirements',
            labels={'irrigation_needed': 'Number of Irrigations', 'date': 'Date'},
            color='irrigation_needed',
            color_continuous_scale='Blues'
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Water efficiency metrics
        col1, col2, col3 = st.columns(3)
        
        total_irrigations = data['irrigation_needed'].sum()
        total_readings = len(data)
        efficiency_score = (1 - total_irrigations / total_readings) * 100
        
        with col1:
            st.metric("Total Irrigations", total_irrigations)
        with col2:
            st.metric("Irrigation Frequency", f"{(total_irrigations/total_readings*100):.1f}%")
        with col3:
            st.metric("Water Efficiency Score", f"{efficiency_score:.1f}%")
        
        # Moisture vs Irrigation
        st.subheader("💦 Moisture Level vs Irrigation Decisions")
        
        data['irrigation_status'] = data['irrigation_needed'].map({0: 'No Irrigation', 1: 'Irrigation'})
        
        fig = px.box(
            data,
            x='irrigation_status',
            y='soil_moisture',
            title='Soil Moisture Distribution by Irrigation Decision',
            labels={'soil_moisture': 'Soil Moisture (%)', 'irrigation_status': 'Decision'},
            color='irrigation_status',
            color_discrete_map={'No Irrigation': '#95E1D3', 'Irrigation': '#38ef7d'}
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Optimal irrigation times
        st.subheader("⏰ Best Irrigation Times")
        
        irrigation_by_hour = data[data['irrigation_needed'] == 1].groupby('hour').size().reset_index(name='count')
        
        fig = px.bar(
            irrigation_by_hour,
            x='hour',
            y='count',
            title='Irrigation Events by Hour of Day',
            labels={'hour': 'Hour', 'count': 'Frequency'},
            color='count',
            color_continuous_scale='Teal'
        )
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)
        
        st.success("💡 **Tip:** Schedule irrigations during early morning (5-7 AM) or evening (5-7 PM) for minimal evaporation")
    
    else:
        st.info("Irrigation data not available in current dataset")

with tab4:
    st.header("🎯 AI-Powered Recommendations")
    
    # Current status assessment
    latest_data = data.iloc[-24:] # Last 24 hours
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📋 System Health Report")
        
        # Temperature analysis
        avg_temp_recent = latest_data['temperature'].mean()
        if 20 <= avg_temp_recent <= 30:
            st.success(f"✅ **Temperature:** Optimal ({avg_temp_recent:.1f}°C)")
        elif avg_temp_recent < 20:
            st.warning(f"⚠️ **Temperature:** Below optimal ({avg_temp_recent:.1f}°C) - Consider cold protection")
        else:
            st.error(f"🔴 **Temperature:** Too high ({avg_temp_recent:.1f}°C) - Increase irrigation frequency")
        
        # Soil moisture analysis
        avg_moisture_recent = latest_data['soil_moisture'].mean()
        if 60 <= avg_moisture_recent <= 80:
            st.success(f"✅ **Soil Moisture:** Optimal ({avg_moisture_recent:.1f}%)")
        elif avg_moisture_recent < 60:
            st.error(f"🔴 **Soil Moisture:** Too low ({avg_moisture_recent:.1f}%) - Irrigation needed urgently")
        else:
            st.warning(f"⚠️ **Soil Moisture:** Too high ({avg_moisture_recent:.1f}%) - Risk of waterlogging")
        
        # pH analysis
        avg_ph_recent = latest_data['soil_ph'].mean()
        if 6.0 <= avg_ph_recent <= 7.5:
            st.success(f"✅ **Soil pH:** Optimal ({avg_ph_recent:.2f})")
        elif avg_ph_recent < 6.0:
            st.warning(f"⚠️ **Soil pH:** Acidic ({avg_ph_recent:.2f}) - Consider adding lime")
        else:
            st.warning(f"⚠️ **Soil pH:** Alkaline ({avg_ph_recent:.2f}) - Consider adding sulfur")
        
        # Humidity analysis
        avg_humidity_recent = latest_data['humidity'].mean()
        if 50 <= avg_humidity_recent <= 70:
            st.success(f"✅ **Humidity:** Optimal ({avg_humidity_recent:.1f}%)")
        else:
            st.info(f"ℹ️ **Humidity:** {avg_humidity_recent:.1f}% - Monitor for disease risk")
    
    with col2:
        st.subheader("🎯 Priority Actions")
        
        # Calculate urgency scores
        actions = []
        
        if avg_moisture_recent < 50:
            actions.append(("🚨 Urgent Irrigation Required", "HIGH", "Soil moisture critically low"))
        elif avg_moisture_recent < 60:
            actions.append(("💧 Schedule Irrigation", "MEDIUM", "Moisture below optimal"))
        
        if avg_temp_recent > 32:
            actions.append(("🌡️ Heat Management", "HIGH", "Temperature stress detected"))
        
        if avg_ph_recent < 5.5 or avg_ph_recent > 8.0:
            actions.append(("🧪 Soil Amendment", "MEDIUM", "pH adjustment needed"))
        
        if not actions:
            st.success("✅ **All systems optimal!**\n\nNo immediate actions required.")
        else:
            for i, (action, priority, reason) in enumerate(actions, 1):
                if priority == "HIGH":
                    st.error(f"**{i}. {action}**\n\n{reason}")
                else:
                    st.warning(f"**{i}. {action}**\n\n{reason}")
    
    st.markdown("---")
    
    # Optimization suggestions
    st.subheader("💡 Optimization Suggestions")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("""
        **💧 Water Conservation**
        
        - Use drip irrigation for 30% water savings
        - Irrigate early morning or evening
        - Install moisture sensors at multiple depths
        - Collect rainwater for irrigation
        """)
    
    with col2:
        st.info("""
        **🌱 Soil Health**
        
        - Test soil every 2-3 months
        - Add organic matter regularly
        - Rotate crops annually
        - Monitor pH and adjust as needed
        """)
    
    with col3:
        st.info("""
        **📊 Data Quality**
        
        - Calibrate sensors monthly
        - Clean sensor probes regularly
        - Check for anomalies daily
        - Backup data weekly
        """)
    
    # Forecasting section
    st.markdown("---")
    st.subheader("🔮 7-Day Trend Forecast")
    
    # Simple moving average forecast
    last_7_days = data.groupby('date').agg({
        'temperature': 'mean',
        'soil_moisture': 'mean',
        'humidity': 'mean'
    }).tail(7)
    
    # Calculate trends
    temp_trend = np.polyfit(range(len(last_7_days)), last_7_days['temperature'], 1)[0]
    moisture_trend = np.polyfit(range(len(last_7_days)), last_7_days['soil_moisture'], 1)[0]
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        trend_icon = "📈" if temp_trend > 0 else "📉"
        st.metric(
            "Temperature Trend",
            f"{temp_trend:+.2f}°C/day",
            delta=f"{'Rising' if temp_trend > 0 else 'Falling'}"
        )
        st.caption(f"{trend_icon} {'Expect warmer conditions' if temp_trend > 0 else 'Expect cooler conditions'}")
    
    with col2:
        trend_icon = "📈" if moisture_trend > 0 else "📉"
        st.metric(
            "Moisture Trend",
            f"{moisture_trend:+.2f}%/day",
            delta=f"{'Increasing' if moisture_trend > 0 else 'Decreasing'}"
        )
        st.caption(f"{trend_icon} {'Reduce irrigation' if moisture_trend > 0 else 'Increase irrigation'}")
    
    with col3:
        if 'irrigation_needed' in data.columns:
            recent_irrigation_rate = latest_data['irrigation_needed'].mean() * 100
            st.metric(
                "Irrigation Need",
                f"{recent_irrigation_rate:.0f}%",
                delta="Of readings"
            )
            st.caption("💧 Based on last 24 hours")
    
    # Forecast visualization
    future_dates = pd.date_range(
        start=data['date'].max() + timedelta(days=1),
        periods=7,
        freq='D'
    )
    
    # Simple linear extrapolation
    forecast_temps = [last_7_days['temperature'].iloc[-1] + temp_trend * i for i in range(1, 8)]
    forecast_moisture = [last_7_days['soil_moisture'].iloc[-1] + moisture_trend * i for i in range(1, 8)]
    
    fig = go.Figure()
    
    # Historical
    fig.add_trace(go.Scatter(
        x=last_7_days.index,
        y=last_7_days['temperature'],
        name='Temperature (Historical)',
        mode='lines+markers',
        line=dict(color='#FF6B6B', width=2)
    ))
    
    # Forecast
    fig.add_trace(go.Scatter(
        x=future_dates,
        y=forecast_temps,
        name='Temperature (Forecast)',
        mode='lines+markers',
        line=dict(color='#FF6B6B', width=2, dash='dash')
    ))
    
    fig.add_trace(go.Scatter(
        x=last_7_days.index,
        y=last_7_days['soil_moisture'],
        name='Moisture (Historical)',
        mode='lines+markers',
        line=dict(color='#95E1D3', width=2)
    ))
    
    fig.add_trace(go.Scatter(
        x=future_dates,
        y=forecast_moisture,
        name='Moisture (Forecast)',
        mode='lines+markers',
        line=dict(color='#95E1D3', width=2, dash='dash')
    ))
    
    fig.update_layout(
        title='7-Day Forecast: Temperature & Soil Moisture',
        xaxis_title='Date',
        yaxis_title='Value',
        height=400,
        hovermode='x unified',
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.caption("⚠️ Forecast based on linear trend analysis. Actual conditions may vary due to weather changes.")

# Export data option
st.markdown("---")
st.subheader("📥 Export Data")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("📊 Download CSV", use_container_width=True):
        csv = data.to_csv(index=False)
        st.download_button(
            label="💾 Save CSV File",
            data=csv,
            file_name=f"agriculture_data_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )

with col2:
    if st.button("📈 Generate PDF Report", use_container_width=True):
        st.info("PDF report generation coming soon!")

with col3:
    if st.button("📧 Email Report", use_container_width=True):
        st.info("Email integration coming soon!")

st.markdown("---")
st.caption("📈 Advanced Analytics Dashboard | Data-driven agriculture insights")


user_name = st.session_state.get('user_name', 'User')
user_email = st.session_state.get('user_email', 'user@example.com')

col1, col2 = st.columns([4, 1])

with col1:
    user_info_html = f"""
    <div class="user-info-badge">
        <div style="display: flex; align-items: center; gap: 15px;">
            <div style="font-size: 2rem;">👤</div>
            <div>
                <div style="font-weight: 700; color: #1B5E20; font-size: 1.1rem;">{user_name}</div>
                <div style="color: #666; font-size: 0.9rem;">📧 {user_email}</div>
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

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
    from utils.iot_simulator import IoTSensorSimulator
    from utils.ml_utils import IrrigationPredictor, WaterUsageOptimizer
    from utils.database_setup import AgricultureDatabase
except Exception as e:
    st.error(f"⚠️ Import Error: {e}")
    st.info("💡 Run: python init_database.py first")
    st.stop()

st.set_page_config(
    page_title="Automation Control",
    page_icon="⚙️",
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





# Custom CSS
st.markdown("""
    <style>
    .control-panel {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 30px;
        border-radius: 15px;
        color: white;
        text-align: center;
        box-shadow: 0 8px 16px rgba(0,0,0,0.2);
    }
    .pump-on {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        animation: pulse 2s infinite;
    }
    .pump-off {
        background: linear-gradient(135deg, #bdc3c7 0%, #2c3e50 100%);
    }
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.7; }
    }
    .control-button {
        font-size: 3rem;
        padding: 20px;
    }
    .status-text {
        font-size: 2rem;
        font-weight: bold;
        margin: 20px 0;
    }
    </style>
""", unsafe_allow_html=True)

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
        


# Initialize session state
if 'pump_status' not in st.session_state:
    st.session_state.pump_status = False
    st.session_state.pump_start_time = None
    st.session_state.total_runtime = 0
    st.session_state.total_water_used = 0

if 'auto_mode' not in st.session_state:
    st.session_state.auto_mode = False
    st.session_state.auto_threshold = 60

if 'simulator' not in st.session_state:
    st.session_state.simulator = IoTSensorSimulator()

if 'db' not in st.session_state:
    st.session_state.db = AgricultureDatabase(db_path="database/agriculture.db")

if 'predictor' not in st.session_state:
    st.session_state.predictor = IrrigationPredictor()
    st.session_state.predictor.load_model()

# Header
st.title("⚙️ Irrigation Automation & Control")
st.markdown("Manage your irrigation system manually or let AI automate it for you")
st.markdown("---")

# Sidebar - Settings
with st.sidebar:
    st.header("🎛️ Control Settings")
    
    # Mode Selection
    st.subheader("Mode Selection")
    control_mode = st.radio(
        "Select Control Mode:",
        ["🤚 Manual Control", "🤖 AI Automatic"],
        index=1 if st.session_state.auto_mode else 0
    )
    
    st.session_state.auto_mode = (control_mode == "🤖 AI Automatic")
    
    st.markdown("---")
    
    # Automatic Mode Settings
    if st.session_state.auto_mode:
        st.subheader("⚙️ Auto Mode Settings")
        
        st.session_state.auto_threshold = st.slider(
            "Soil Moisture Threshold (%)",
            min_value=40,
            max_value=80,
            value=60,
            help="Trigger irrigation when moisture falls below this level"
        )
        
        auto_duration = st.number_input(
            "Default Duration (min)",
            min_value=5,
            max_value=60,
            value=15
        )
        
        check_interval = st.slider(
            "Check Interval (seconds)",
            min_value=5,
            max_value=60,
            value=10
        )
        
        st.info(f"🤖 System will check sensors every {check_interval}s and irrigate if moisture < {st.session_state.auto_threshold}%")
    
    st.markdown("---")
    
    # System Stats
    st.subheader("📊 Session Statistics")
    st.metric("Total Runtime", f"{st.session_state.total_runtime:.1f} min")
    st.metric("Water Used", f"{st.session_state.total_water_used:.1f} L")
    
    if st.button("🔄 Reset Statistics", use_container_width=True):
        st.session_state.total_runtime = 0
        st.session_state.total_water_used = 0
        st.success("Statistics reset!")

# Main Content
col1, col2 = st.columns([2, 1])

with col1:
    # Control Panel
    st.subheader("🎮 Irrigation Control Panel")
    
    # Current pump status
    pump_class = "pump-on" if st.session_state.pump_status else "pump-off"
    status_text = "RUNNING" if st.session_state.pump_status else "STOPPED"
    status_icon = "💧" if st.session_state.pump_status else "⭕"
    
    st.markdown(f"""
        <div class="control-panel {pump_class}">
            <div class="control-button">{status_icon}</div>
            <div class="status-text">PUMP {status_text}</div>
            <div style="font-size: 1.2rem; margin-top: 15px;">
                {'Running in ' + control_mode if st.session_state.pump_status else 'Ready to start'}
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Manual Controls
    if not st.session_state.auto_mode:
        col_btn1, col_btn2, col_btn3 = st.columns(3)
        
        with col_btn1:
            if st.button("▶️ START", type="primary", use_container_width=True, disabled=st.session_state.pump_status):
                st.session_state.pump_status = True
                st.session_state.pump_start_time = datetime.now()
                
                # Log to database
                st.session_state.db.log_irrigation_action({
                    'action': 'START',
                    'duration_minutes': None,
                    'water_used_liters': None,
                    'trigger_type': 'MANUAL',
                    'notes': 'Manual start by user'
                })
                
                st.success("✅ Pump started!")
                st.rerun()
        
        with col_btn2:
            if st.button("⏹️ STOP", type="secondary", use_container_width=True, disabled=not st.session_state.pump_status):
                if st.session_state.pump_start_time:
                    # Calculate runtime
                    runtime = (datetime.now() - st.session_state.pump_start_time).total_seconds() / 60
                    st.session_state.total_runtime += runtime
                    
                    # Calculate water used (5L/min)
                    water_used = runtime * 5
                    st.session_state.total_water_used += water_used
                    
                    # Log to database
                    st.session_state.db.log_irrigation_action({
                        'action': 'STOP',
                        'duration_minutes': runtime,
                        'water_used_liters': water_used,
                        'trigger_type': 'MANUAL',
                        'notes': f'Manual stop after {runtime:.1f} minutes'
                    })
                
                st.session_state.pump_status = False
                st.session_state.pump_start_time = None
                
                st.success("✅ Pump stopped!")
                st.rerun()
        
        with col_btn3:
            duration_preset = st.selectbox(
                "Quick Start",
                [5, 10, 15, 20, 30],
                format_func=lambda x: f"{x} min"
            )
            
            if st.button("⏱️ TIMED", use_container_width=True, disabled=st.session_state.pump_status):
                st.session_state.pump_status = True
                st.session_state.pump_start_time = datetime.now()
                
                st.info(f"⏱️ Pump will run for {duration_preset} minutes")
                
                # In a real system, would set a timer
                st.session_state.db.log_irrigation_action({
                    'action': 'TIMED_START',
                    'duration_minutes': duration_preset,
                    'water_used_liters': duration_preset * 5,
                    'trigger_type': 'MANUAL_TIMED',
                    'notes': f'Timed irrigation for {duration_preset} minutes'
                })
                
                st.rerun()
    
    else:
        # Auto mode display
        st.info("""
        🤖 **Automatic Mode Active**
        
        The AI system is monitoring your sensors and will automatically control irrigation based on:
        - Soil moisture levels
        - Temperature conditions
        - ML model predictions
        
        You can override by switching to Manual mode.
        """)
        
        # Auto mode logic
        current_reading = st.session_state.simulator.generate_reading()
        
        if current_reading['soil_moisture'] < st.session_state.auto_threshold:
            if not st.session_state.pump_status:
                st.warning(f"⚠️ Moisture ({current_reading['soil_moisture']:.1f}%) below threshold ({st.session_state.auto_threshold}%)")
                
                if st.button("🤖 AI Recommends: START IRRIGATION", type="primary", use_container_width=True):
                    st.session_state.pump_status = True
                    st.session_state.pump_start_time = datetime.now()
                    
                    st.session_state.db.log_irrigation_action({
                        'action': 'AUTO_START',
                        'duration_minutes': None,
                        'water_used_liters': None,
                        'trigger_type': 'AUTOMATIC_AI',
                        'notes': f'Auto-triggered by AI: moisture {current_reading["soil_moisture"]:.1f}%'
                    })
                    
                    st.success("✅ Auto irrigation started!")
                    st.rerun()
        else:
            st.success(f"✅ Moisture level ({current_reading['soil_moisture']:.1f}%) is adequate")

with col2:
    # Current Conditions
    st.subheader("🌡️ Current Conditions")
    
    current_reading = st.session_state.simulator.generate_reading()
    
    # Moisture gauge
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=current_reading['soil_moisture'],
        title={'text': "Soil Moisture (%)"},
        gauge={
            'axis': {'range': [None, 100]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 50], 'color': "lightcoral"},
                {'range': [50, 70], 'color': "lightyellow"},
                {'range': [70, 100], 'color': "lightgreen"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': st.session_state.auto_threshold
            }
        }
    ))
    fig.update_layout(height=250)
    st.plotly_chart(fig, use_container_width=True)
    
    # Other metrics
    st.metric("🌡️ Temperature", f"{current_reading['temperature']:.1f}°C")
    st.metric("💧 Humidity", f"{current_reading['humidity']:.1f}%")
    st.metric("🧪 Soil pH", f"{current_reading['soil_ph']:.2f}")
    
    # Pump runtime
    if st.session_state.pump_status and st.session_state.pump_start_time:
        runtime = (datetime.now() - st.session_state.pump_start_time).total_seconds() / 60
        st.metric("⏱️ Current Runtime", f"{runtime:.1f} min")
        st.metric("💧 Water Flow", f"{runtime * 5:.1f} L")

st.markdown("---")

# Irrigation History
st.subheader("📊 Irrigation History")

tab1, tab2 = st.tabs(["📋 Recent Events", "📈 Analytics"])

with tab1:
    # Get irrigation logs
    history = st.session_state.db.get_irrigation_history(limit=20)
    
    if not history.empty:
        # Format the dataframe
        display_df = history[['timestamp', 'action', 'duration_minutes', 'water_used_liters', 'trigger_type']].copy()
        display_df.columns = ['Time', 'Action', 'Duration (min)', 'Water Used (L)', 'Trigger']
        
        st.dataframe(display_df, use_container_width=True, hide_index=True)
    else:
        st.info("No irrigation events recorded yet")

with tab2:
    if not history.empty:
        # Water usage over time
        history['date'] = pd.to_datetime(history['timestamp']).dt.date
        daily_usage = history.groupby('date')['water_used_liters'].sum().reset_index()
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.bar(
                daily_usage,
                x='date',
                y='water_used_liters',
                title='Daily Water Usage',
                labels={'water_used_liters': 'Water (L)', 'date': 'Date'},
                color='water_used_liters',
                color_continuous_scale='Blues'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Trigger type distribution
            trigger_counts = history['trigger_type'].value_counts()
            
            fig = px.pie(
                values=trigger_counts.values,
                names=trigger_counts.index,
                title='Irrigation Triggers',
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Summary statistics
        st.subheader("📊 Summary Statistics")
        col_a, col_b, col_c, col_d = st.columns(4)
        
        with col_a:
            st.metric("Total Events", len(history))
        with col_b:
            total_water = history['water_used_liters'].sum()
            st.metric("Total Water", f"{total_water:.1f} L")
        with col_c:
            avg_duration = history['duration_minutes'].mean()
            st.metric("Avg Duration", f"{avg_duration:.1f} min")
        with col_d:
            efficiency = (history['trigger_type'] == 'AUTOMATIC_AI').sum() / len(history) * 100
            st.metric("AI Automation", f"{efficiency:.0f}%")
    else:
        st.info("No data available for analytics")

st.markdown("---")

# Scheduling
with st.expander("📅 Schedule Irrigation (Coming Soon)"):
    st.write("Set up recurring irrigation schedules:")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.time_input("Start Time", value=None)
    with col2:
        st.number_input("Duration (min)", 5, 60, 15)
    with col3:
        st.multiselect("Days", ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
    
    st.button("💾 Save Schedule", disabled=True)
    st.caption("⚙️ This feature will be available in a future update")

st.markdown("---")
st.caption("⚙️ Smart Irrigation Control | Powered by IoT & AI")

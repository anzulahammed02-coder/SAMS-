import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime, timedelta

st.set_page_config(
    page_title="Automated Irrigation",
    page_icon="📊",
    layout="wide"
)

# --- audit C5: authentication required for this page ---
from utils.auth_guard import require_login, require_auth  # H4: require_auth was undefined
require_login()

@require_auth
def show():
    st.title("💧 Automated Irrigation Control")
    st.markdown("### Smart Water Management System")
    
    # System mode
    col1, col2, col3, col4 = st.columns([2, 2, 2, 1])
    with col1:
        if st.button("▶️ Start All Zones"):
            st.success("All zones starting...")
    with col2:
        if st.button("⏸️ Pause All"):
            st.warning("All zones paused")
    with col3:
        if st.button("⏹️ Stop All"):
            st.error("All zones stopped")
    with col4:
        if st.button("🔄 Reset Schedule"):
            st.info("Schedule reset")
    
    st.divider()
    
    # Operating mode
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        mode = st.selectbox("System Mode", ["🤖 Fully Automated", "🔄 Semi-Automated", "👤 Manual Control"])
    with col2:
        schedule = st.selectbox("Active Schedule", ["AI Optimized", "Fixed Schedule", "Custom Schedule"])
    with col3:
        st.metric("Mode Status", "Active", "✅ Running")
    with col4:
        if st.button("⏸️ Pause"):
            st.warning("System paused")
    
    # Quick stats
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Active Zones", "3 of 8")
    with col2:
        st.metric("Water Saved", "1,250 L", "+18%")
    with col3:
        st.metric("Efficiency", "92%", "+8%")
    with col4:
        st.metric("Next Cycle", "in 2h 15m")
    
    st.divider()
    
    # Main tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🗺️ Zone Control", "📅 Scheduling", "⚙️ Automation Rules", "📊 Analytics", "⚙️ Settings"
    ])
    
    with tab1:
        show_zone_control()
    
    with tab2:
        show_scheduling()
    
    with tab3:
        show_automation_rules()
    
    with tab4:
        show_irrigation_analytics()
    
    with tab5:
        show_irrigation_settings()

def show_scheduling():
    st.markdown("#### 📅 Irrigation Scheduling")
    
    # Schedule type selector
    schedule_type = st.radio(
        "Schedule Type",
        ["🤖 AI-Optimized (Recommended)", "📅 Fixed Time Schedule", "🎯 Soil Moisture Based", "🌡️ Weather Based"],
        horizontal=True
    )
    
    st.divider()
    
    if schedule_type == "🤖 AI-Optimized (Recommended)":
        show_ai_schedule()
    elif schedule_type == "📅 Fixed Time Schedule":
        show_fixed_schedule()
    elif schedule_type == "🎯 Soil Moisture Based":
        show_moisture_schedule()
    else:
        show_weather_schedule()
    
    # Weekly calendar view
    st.markdown("#### 📆 Weekly Schedule Overview")
    
    schedule_data = []
    days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    zones = ['Zone 1', 'Zone 2', 'Zone 3', 'Zone 4', 'Zone 5', 'Zone 6', 'Zone 7', 'Zone 8']
    
    for zone in zones:
        row = {'Zone': zone}
        for day in days:
            # Random schedule times
            if np.random.random() > 0.3:
                times = np.random.choice(['6:00 AM', '12:00 PM', '6:00 PM', '6:00 AM, 6:00 PM'])
                row[day] = times
            else:
                row[day] = '-'
        schedule_data.append(row)
    
    schedule_df = pd.DataFrame(schedule_data)
    st.dataframe(schedule_df, width="stretch", hide_index=True)

def show_ai_schedule():
    st.success("✅ AI optimization is active and learning from your farm's patterns")
    
    st.markdown("**🤖 How AI Optimizes Your Schedule:**")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **Factors Considered:**
        - Real-time soil moisture levels
        - Weather forecast (7-day)
        - Crop water requirements
        - Historical consumption patterns
        - Evapotranspiration rates
        - Energy cost optimization (off-peak hours)
        """)
    
    with col2:
        st.markdown("""
        **Benefits:**
        - 18% water savings on average
        - Optimal soil moisture maintenance
        - Reduced energy costs
        - Automatic weather adjustments
        - Prevents over/under watering
        - Learns from outcomes
        """)
    
    st.markdown("#### 🔮 Today's AI Recommendations")
    
    recommendations = [
        {
            "time": "11:15 AM",
            "zone": "Zone 1 - Field A",
            "duration": "15 min",
            "reason": "Soil moisture at 28%, target 32%. No rain forecast.",
            "confidence": 94
        },
        {
            "time": "11:30 AM",
            "zone": "Zone 6 - Greenhouse 1",
            "duration": "10 min",
            "reason": "Temperature rising. Maintain moisture before peak heat.",
            "confidence": 89
        },
        {
            "time": "2:00 PM",
            "zone": "Zone 2 - Field B",
            "duration": "20 min",
            "reason": "Rice crop requires consistent moisture. Current: 35%, target: 38%.",
            "confidence": 92
        },
        {
            "time": "Skip",
            "zone": "Zone 4 - Field D",
            "duration": "-",
            "reason": "Current moisture (29%) near target (30%). Rain expected tonight.",
            "confidence": 91
        }
    ]
    
    for rec in recommendations:
        with st.expander(f"**{rec['time']}** - {rec['zone']} ({rec['duration']})", expanded=True):
            st.markdown(f"**Reason:** {rec['reason']}")
            st.markdown(f"**AI Confidence:** {rec['confidence']}%")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button(f"✅ Approve", key=f"approve_{rec['zone']}"):
                    st.success("Scheduled!")
            with col2:
                if st.button(f"✏️ Modify", key=f"modify_{rec['zone']}"):
                    st.info("Modification interface")
            with col3:
                if st.button(f"❌ Skip", key=f"skip_{rec['zone']}"):
                    st.warning("Skipped")

def show_fixed_schedule():
    st.info("Configure fixed time-based irrigation schedules")
    
    st.markdown("#### ⏰ Set Fixed Schedule")
    
    selected_zone = st.selectbox("Select Zone", [f"Zone {i}" for i in range(1, 9)])
    
    col1, col2, col3 = st.columns(3)
    with col1:
        start_time = st.time_input("Start Time", value=datetime.strptime("06:00", "%H:%M").time())
    with col2:
        duration = st.number_input("Duration (minutes)", min_value=5, max_value=120, value=15, key="fixed_schedule_duration")
    with col3:
        frequency = st.selectbox("Frequency", ["Daily", "Every 2 days", "Every 3 days", "Weekly", "Custom"])
    
    days = st.multiselect("Active Days", ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], default=["Monday", "Wednesday", "Friday"])
    
    if st.button("💾 Save Schedule", type="primary"):
        st.success(f"Fixed schedule saved for {selected_zone}")

def show_moisture_schedule():
    st.info("Irrigation triggers based on soil moisture thresholds")
    
    st.markdown("#### 🎯 Moisture-Based Triggers")
    
    selected_zone = st.selectbox("Configure Zone", [f"Zone {i}" for i in range(1, 9)])
    
    col1, col2 = st.columns(2)
    with col1:
        trigger_threshold = st.slider("Trigger Below (%)", min_value=10, max_value=50, value=25)
        st.caption("Start irrigation when moisture falls below this level")
    
    with col2:
        target_moisture = st.slider("Target Moisture (%)", min_value=20, max_value=60, value=32)
        st.caption("Stop irrigation when moisture reaches this level")
    
    col1, col2 = st.columns(2)
    with col1:
        max_duration = st.number_input("Max Duration (min)", min_value=5, max_value=120, value=30)
    with col2:
        min_interval = st.number_input("Min Interval Between Cycles (hours)", min_value=1, max_value=24, value=6)
    
    # Time restrictions
    st.markdown("**⏰ Time Restrictions (Optional)**")
    allow_night = st.checkbox("Allow night irrigation (10 PM - 6 AM)")
    avoid_peak = st.checkbox("Avoid peak hours (12 PM - 3 PM)")
    
    if st.button("💾 Save Trigger Settings", type="primary"):
        st.success("Moisture-based triggers configured")

def show_weather_schedule():
    st.info("Smart scheduling based on weather forecast")
    
    st.markdown("#### 🌡️ Weather-Based Rules")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**🌧️ Rain Forecast Rules**")
        skip_if_rain = st.checkbox("Skip irrigation if rain >5mm expected within 24h", value=True)
        delay_if_rain = st.checkbox("Delay if rain expected within 6h", value=True)
        post_rain_delay = st.number_input("Hours to wait after rain", min_value=0, max_value=48, value=24)
    
    with col2:
        st.markdown("**☀️ Temperature Rules**")
        avoid_high_temp = st.checkbox("Avoid irrigation during peak heat (>35°C)", value=True)
        increase_if_hot = st.checkbox("Increase duration by 20% if temp >32°C", value=True)
        reduce_if_cool = st.checkbox("Reduce duration by 15% if temp <20°C")
    
    st.markdown("**💨 Wind Rules**")
    avoid_wind = st.checkbox("Skip if wind speed >25 km/h (reduces efficiency)", value=True)
    
    st.markdown("**📊 Current Weather Impact**")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Today's Adjustment", "-15%", "Rain forecast")
    with col2:
        st.metric("Next 3 Days", "Normal", "No adjustments")
    with col3:
        st.metric("Water Saved", "850 L", "Due to rain")
    
    if st.button("💾 Save Weather Rules", type="primary"):
        st.success("Weather-based rules configured")

def show_automation_rules():
    st.markdown("#### ⚙️ Automation Rules & Triggers")
    
    st.info("Create custom automation rules to control irrigation based on multiple conditions")
    
    # Create new rule
    with st.expander("➕ Create New Rule", expanded=True):
        rule_name = st.text_input("Rule Name", placeholder="e.g., Emergency Dry Soil Response")
        
        st.markdown("**Trigger Conditions** (All must be true)")
        
        col1, col2 = st.columns(2)
        with col1:
            trigger1 = st.selectbox("Condition 1", ["Soil Moisture", "Temperature", "Humidity", "Time of Day", "Weather Forecast"])
            if trigger1 == "Soil Moisture":
                operator1 = st.selectbox("Operator", ["Below", "Above", "Equals"], key="op1")
                value1 = st.number_input("Value (%)", min_value=0, max_value=100, value=20, key="val1")
        
        with col2:
            trigger2 = st.selectbox("Condition 2 (Optional)", ["None", "Temperature", "Time of Day", "Humidity"])
            if trigger2 != "None":
                operator2 = st.selectbox("Operator", ["Below", "Above", "Between"], key="op2")
                value2 = st.number_input("Value", min_value=0, max_value=100, value=30, key="val2")
        
        st.markdown("**Actions to Execute**")
        
        action_zone = st.multiselect("Target Zones", [f"Zone {i}" for i in range(1, 9)])
        action_type = st.selectbox("Action", ["Start Irrigation", "Stop Irrigation", "Adjust Duration", "Send Alert"])
        
        if action_type == "Start Irrigation":
            duration = st.number_input("Duration (minutes)", min_value=5, max_value=120, value=15, key="rule_action_duration")
        elif action_type == "Adjust Duration":
            adjustment = st.slider("Adjust by (%)", min_value=-50, max_value=50, value=20)
        
        priority = st.select_slider("Rule Priority", options=["Low", "Medium", "High", "Critical"])
        
        if st.button("💾 Create Rule", type="primary"):
            st.success(f"Rule '{rule_name}' created successfully!")
    
    # Existing rules
    st.markdown("#### 📋 Active Automation Rules")
    
    rules = [
        {
            "name": "Morning Irrigation Trigger",
            "condition": "Soil Moisture < 25% AND Time = 6:00 AM",
            "action": "Start irrigation for 15 minutes",
            "zones": "All zones",
            "priority": "High",
            "enabled": True,
            "triggers_today": 3
        },
        {
            "name": "Hot Weather Response",
            "condition": "Temperature > 35°C AND Humidity < 40%",
            "action": "Increase duration by 25%",
            "zones": "Field zones only",
            "priority": "Medium",
            "enabled": True,
            "triggers_today": 1
        },
        {
            "name": "Rain Forecast Skip",
            "condition": "Rain > 10mm forecast within 12h",
            "action": "Skip next irrigation cycle",
            "zones": "All zones",
            "priority": "High",
            "enabled": True,
            "triggers_today": 0
        },
        {
            "name": "Night Emergency",
            "condition": "Soil Moisture < 15%",
            "action": "Immediate irrigation + Alert",
            "zones": "All zones",
            "priority": "Critical",
            "enabled": True,
            "triggers_today": 0
        }
    ]
    
    for rule in rules:
        with st.expander(f"{'🟢' if rule['enabled'] else '⚪'} {rule['name']} - Priority: {rule['priority']}", expanded=False):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"**Condition:** {rule['condition']}")
                st.markdown(f"**Action:** {rule['action']}")
                st.markdown(f"**Target Zones:** {rule['zones']}")
            
            with col2:
                st.metric("Triggered Today", rule['triggers_today'])
                st.markdown(f"**Priority:** {rule['priority']}")
                st.markdown(f"**Status:** {'✅ Enabled' if rule['enabled'] else '⏸️ Disabled'}")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button(f"✏️ Edit", key=f"edit_{rule['name']}"):
                    st.info("Edit interface")
            with col2:
                toggle_text = "⏸️ Disable" if rule['enabled'] else "▶️ Enable"
                if st.button(toggle_text, key=f"toggle_{rule['name']}"):
                    st.success("Rule toggled")
            with col3:
                if st.button(f"🗑️ Delete", key=f"delete_{rule['name']}"):
                    st.warning("Rule deleted")

def show_irrigation_analytics():
    st.markdown("#### 📊 Irrigation Analytics & Performance")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Water Used", "28,450 L", "-12% vs last week")
    with col2:
        st.metric("Avg Efficiency", "92%", "+8%")
    with col3:
        st.metric("Cost Savings", "₹5,240", "+₹840")
    with col4:
        st.metric("Optimal Cycles", "87%", "+5%")
    
    st.divider()
    
    # Water usage trends
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("##### 📈 Daily Water Usage (Last 30 Days)")
        
        dates = pd.date_range(end=datetime.now(), periods=30, freq='D')
        usage = np.random.randint(24000, 32000, 30)
        target = np.full(30, 28000)
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=dates, y=usage, mode='lines+markers', name='Actual', line=dict(color='#636EFA', width=2)))
        fig.add_trace(go.Scatter(x=dates, y=target, mode='lines', name='Target', line=dict(color='#00CC96', width=2, dash='dash')))
        
        fig.update_layout(
            xaxis_title="Date",
            yaxis_title="Water Usage (L)",
            height=350
        )
        
        st.plotly_chart(fig, width="stretch")
    
    with col2:
        st.markdown("##### 💧 Usage by Zone")
        
        zones = [f'Zone {i}' for i in range(1, 9)]
        usage_by_zone = [4200, 3800, 5100, 3200, 4500, 2400, 1850, 3400]
        
        fig = go.Figure(data=[go.Bar(
            x=zones,
            y=usage_by_zone,
            marker_color='#636EFA',
            text=usage_by_zone,
            textposition='outside'
        )])
        
        fig.update_layout(
            xaxis_title="Zone",
            yaxis_title="Water Usage (L/week)",
            height=350
        )
        
        st.plotly_chart(fig, width="stretch")
    
    # Efficiency analysis
    st.markdown("##### ⚡ Efficiency Analysis")
    
    efficiency_data = pd.DataFrame({
        'Zone': [f'Zone {i}' for i in range(1, 9)],
        'Water Applied (L)': [4200, 3800, 5100, 3200, 4500, 2400, 1850, 3400],
        'Water Needed (L)': [4000, 3600, 4800, 3100, 4200, 2300, 1800, 3200],
        'Efficiency (%)': [95, 95, 94, 97, 93, 96, 97, 94],
        'Waste (L)': [200, 200, 300, 100, 300, 100, 50, 200],
        'Status': ['🟢 Good', '🟢 Good', '🟡 Fair', '🟢 Excellent', '🟡 Fair', '🟢 Excellent', '🟢 Excellent', '🟢 Good']
    })
    
    st.dataframe(efficiency_data, width="stretch", hide_index=True)
    
    # Cost analysis
    st.markdown("##### 💰 Cost Analysis")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Water Cost", "₹1,425", "-₹180")
    with col2:
        st.metric("Energy Cost", "₹840", "-₹95")
    with col3:
        st.metric("Total Savings", "₹5,240/month", "vs manual control")

def show_irrigation_settings():
    st.markdown("#### ⚙️ Irrigation System Settings")
    
    # System configuration
    st.markdown("##### 🔧 System Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**General Settings**")
        system_name = st.text_input("System Name", value="Main Irrigation System")
        default_duration = st.number_input("Default Duration (minutes)", min_value=5, max_value=120, value=15)
        min_pressure = st.number_input("Minimum Pressure (bar)", min_value=1.0, max_value=5.0, value=2.0, step=0.1)
        max_pressure = st.number_input("Maximum Pressure (bar)", min_value=2.0, max_value=8.0, value=4.0, step=0.1)
    
    with col2:
        st.markdown("**Safety Settings**")
        emergency_shutoff = st.checkbox("Enable Emergency Auto-Shutoff", value=True)
        leak_detection = st.checkbox("Enable Leak Detection", value=True)
        pressure_alert = st.checkbox("Alert on Pressure Anomaly", value=True)
        flow_alert = st.checkbox("Alert on Flow Anomaly", value=True)
    
    # Notification settings
    st.markdown("##### 🔔 Notification Preferences")
    
    col1, col2 = st.columns(2)
    
    with col1:
        notify_start = st.checkbox("Notify on irrigation start", value=True)
        notify_complete = st.checkbox("Notify on irrigation complete", value=True)
        notify_error = st.checkbox("Notify on system errors", value=True)
    
    with col2:
        notify_method = st.multiselect("Notification Methods", ["Email", "SMS", "In-App", "WhatsApp"], default=["Email", "In-App"])
        notify_contacts = st.text_area("Notification Contacts", placeholder="email@example.com, +1234567890")
    
    # Advanced settings
    with st.expander("🔬 Advanced Settings"):
        flow_calibration = st.slider("Flow Meter Calibration Factor", min_value=0.8, max_value=1.2, value=1.0, step=0.01)
        pressure_offset = st.slider("Pressure Sensor Offset (bar)", min_value=-0.5, max_value=0.5, value=0.0, step=0.05)
        data_logging_interval = st.selectbox("Data Logging Interval", ["1 second", "5 seconds", "10 seconds", "30 seconds", "1 minute"])
        retention_period = st.selectbox("Data Retention Period", ["7 days", "30 days", "90 days", "1 year", "Forever"])
    
    # Save button
    if st.button("💾 Save All Settings", type="primary"):
        st.success("✅ All settings saved successfully!")



def show_zone_control():
    st.markdown("#### 🗺️ Irrigation Zone Control Panel")
    
    # Zone cards
    zones = [
        {
            "id": 1,
            "name": "Field A - Wheat",
            "status": "🟢 Active",
            "flow": "18 L/min",
            "pressure": "2.8 bar",
            "soil_moisture": "28%",
            "target_moisture": "32%",
            "runtime": "15 min",
            "remaining": "10 min",
            "water_used": "180 L",
            "efficiency": "94%",
            "next_cycle": "12:30 PM"
        },
        {
            "id": 2,
            "name": "Field B - Rice",
            "status": "⚪ Idle",
            "flow": "0 L/min",
            "pressure": "-",
            "soil_moisture": "35%",
            "target_moisture": "38%",
            "runtime": "-",
            "remaining": "-",
            "water_used": "0 L",
            "efficiency": "-",
            "next_cycle": "2:00 PM"
        },
        {
            "id": 3,
            "name": "Field C - Corn",
            "status": "🟢 Active",
            "flow": "22 L/min",
            "pressure": "2.9 bar",
            "soil_moisture": "18%",
            "target_moisture": "30%",
            "runtime": "25 min",
            "remaining": "22 min",
            "water_used": "66 L",
            "efficiency": "91%",
            "next_cycle": "In progress"
        },
        {
            "id": 4,
            "name": "Field D - Soybean",
            "status": "⚪ Idle",
            "flow": "0 L/min",
            "pressure": "-",
            "soil_moisture": "29%",
            "target_moisture": "30%",
            "runtime": "-",
            "remaining": "-",
            "water_used": "0 L",
            "efficiency": "-",
            "next_cycle": "Not needed"
        },
        {
            "id": 5,
            "name": "Field E - Cotton",
            "status": "🟢 Active",
            "flow": "20 L/min",
            "pressure": "2.7 bar",
            "soil_moisture": "22%",
            "target_moisture": "28%",
            "runtime": "20 min",
            "remaining": "18 min",
            "water_used": "40 L",
            "efficiency": "93%",
            "next_cycle": "In progress"
        },
        {
            "id": 6,
            "name": "Greenhouse 1",
            "status": "⏰ Scheduled",
            "flow": "0 L/min",
            "pressure": "-",
            "soil_moisture": "31%",
            "target_moisture": "35%",
            "runtime": "10 min",
            "remaining": "Starts in 15 min",
            "water_used": "0 L",
            "efficiency": "-",
            "next_cycle": "11:30 AM"
        },
        {
            "id": 7,
            "name": "Greenhouse 2",
            "status": "⚪ Idle",
            "flow": "0 L/min",
            "pressure": "-",
            "soil_moisture": "33%",
            "target_moisture": "35%",
            "runtime": "-",
            "remaining": "-",
            "water_used": "0 L",
            "efficiency": "-",
            "next_cycle": "3:00 PM"
        },
        {
            "id": 8,
            "name": "Nursery Area",
            "status": "⏰ Scheduled",
            "flow": "0 L/min",
            "pressure": "-",
            "soil_moisture": "26%",
            "target_moisture": "32%",
            "runtime": "12 min",
            "remaining": "Starts in 45 min",
            "water_used": "0 L",
            "efficiency": "-",
            "next_cycle": "12:00 PM"
        }
    ]
    
    for zone in zones:
        with st.expander(f"{zone['status']} Zone {zone['id']}: {zone['name']}", expanded=(zone['status'] == '🟢 Active')):
            
            # Zone metrics
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Soil Moisture", zone['soil_moisture'], f"Target: {zone['target_moisture']}")
            with col2:
                st.metric("Flow Rate", zone['flow'])
            with col3:
                st.metric("Pressure", zone['pressure'])
            with col4:
                st.metric("Efficiency", zone['efficiency'])
            
            # Progress bar for active zones
            if zone['status'] == '🟢 Active':
                runtime_total = int(zone['runtime'].split()[0])
                remaining = int(zone['remaining'].split()[0])
                progress = (runtime_total - remaining) / runtime_total
                st.progress(progress)
                st.caption(f"Running for {runtime_total - remaining} of {runtime_total} minutes")
            
            # Zone info
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"**Runtime:** {zone['runtime']}")
                st.markdown(f"**Remaining:** {zone['remaining']}")
                st.markdown(f"**Water Used:** {zone['water_used']}")
            with col2:
                st.markdown(f"**Next Cycle:** {zone['next_cycle']}")
                
                # AI recommendation
                if int(zone['soil_moisture'].rstrip('%')) < int(zone['target_moisture'].rstrip('%')) - 5:
                    st.warning("⚠️ AI: Extend irrigation by 5 minutes")
            
            # Control buttons
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                if zone['status'] == '🟢 Active':
                    if st.button(f"⏸️ Pause", key=f"pause_{zone['id']}"):
                        st.info(f"Zone {zone['id']} paused")
                elif zone['status'] == '⚪ Idle':
                    if st.button(f"▶️ Start", key=f"start_{zone['id']}"):
                        st.success(f"Zone {zone['id']} started")
            with col2:
                if st.button(f"⏹️ Stop", key=f"stop_{zone['id']}"):
                    st.warning(f"Zone {zone['id']} stopped")
            with col3:
                if st.button(f"⚙️ Settings", key=f"settings_{zone['id']}"):
                    st.info("Zone settings")
            with col4:
                if st.button(f"📊 History", key=f"history_{zone['id']}"):
                    st.info("Zone history")


if __name__ == "__main__":
    show()

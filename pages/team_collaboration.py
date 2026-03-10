import streamlit as st
import pandas as pd
from datetime import datetime
import plotly.graph_objects as go

st.set_page_config(
    page_title="Team Collaboration",
    page_icon="🤝",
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
    
    .stTabs [data-baseweb="tab"] {
        color: #f0fdf4 !important;
        font-weight: 600 !important;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%) !important;
        color: white !important;
        font-weight: 600 !important;
    }
    
    .metric-card {
        background: linear-gradient(135deg, rgba(34, 197, 94, 0.15) 0%, rgba(6, 182, 212, 0.15) 100%);
        padding: 15px;
        border-radius: 10px;
        border: 2px solid rgba(34, 197, 94, 0.3);
    }
</style>
""", unsafe_allow_html=True)

if 'show_add_member' not in st.session_state:
    st.session_state.show_add_member = False
if 'show_new_task' not in st.session_state:
    st.session_state.show_new_task = False
if 'selected_channel' not in st.session_state:
    st.session_state.selected_channel = '# General'

st.markdown("""
<div style="background: linear-gradient(135deg, rgba(34, 197, 94, 0.15) 0%, rgba(6, 182, 212, 0.15) 100%); 
            padding: 30px; border-radius: 15px; border: 2px solid rgba(34, 197, 94, 0.3); margin-bottom: 20px;">
    <h1 style="color: #f0fdf4; margin: 0;">🤝 Team Collaboration Tools</h1>
    <p style="color: #cbd5e1; margin: 5px 0 0 0;">Manage Your Farm Team Efficiently</p>
</div>
""", unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">👥 Team Members</div>
    <div style="font-size: 1.8rem; color: #86efac; font-weight: 700;">12</div>
    <div style="color: #f0fdf4; font-size: 0.8rem;">3 online now</div></div>""", unsafe_allow_html=True)
with col2:
    st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">✅ Active Tasks</div>
    <div style="font-size: 1.8rem; color: #86efac; font-weight: 700;">28</div>
    <div style="color: #f0fdf4; font-size: 0.8rem;">8 due today</div></div>""", unsafe_allow_html=True)
with col3:
    st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">💬 Team Messages</div>
    <div style="font-size: 1.8rem; color: #86efac; font-weight: 700;">145</div>
    <div style="color: #f0fdf4; font-size: 0.8rem;">+23 today</div></div>""", unsafe_allow_html=True)
with col4:
    st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">📊 Productivity</div>
    <div style="font-size: 1.8rem; color: #86efac; font-weight: 700;">87%</div>
    <div style="color: #f0fdf4; font-size: 0.8rem;">+5%</div></div>""", unsafe_allow_html=True)

st.divider()

tab1, tab2, tab3, tab4, tab5 = st.tabs(["👥 Team", "✅ Tasks", "💬 Chat", "📊 Reports", "⚙️ Settings"])

with tab1:
    st.markdown("### 👥 Team Members")
    
    if st.button("➕ Add Team Member", type="primary", use_container_width=True):
        st.session_state.show_add_member = True
    
    if st.session_state.show_add_member:
        with st.expander("➕ Add New Member", expanded=True):
            col1, col2 = st.columns(2)
            with col1:
                name = st.text_input("Full Name *", placeholder="e.g., Rajesh Kumar")
                role = st.selectbox("Role *", ["Worker", "Supervisor", "Manager", "Expert"])
            with col2:
                phone = st.text_input("Phone Number *", placeholder="+91 9876543210")
                email = st.text_input("Email", placeholder="name@example.com")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("✅ Add Member", use_container_width=True):
                    st.success("✅ Team member added successfully!")
                    st.session_state.show_add_member = False
                    st.rerun()
            with col2:
                if st.button("❌ Cancel", use_container_width=True):
                    st.session_state.show_add_member = False
                    st.rerun()
    
    st.divider()
    
    st.markdown("#### Team Members List")
    
    members = [
        {"name": "Rajesh Kumar", "role": "Manager", "status": "🟢 Online", "tasks": "5 active", "rating": "4.8 ⭐"},
        {"name": "Priya Sharma", "role": "Supervisor", "status": "🟢 Online", "tasks": "3 active", "rating": "4.9 ⭐"},
        {"name": "Amit Patel", "role": "Worker", "status": "🟡 Away", "tasks": "2 active", "rating": "4.7 ⭐"},
        {"name": "Sunita Devi", "role": "Worker", "status": "🟢 Online", "tasks": "4 active", "rating": "4.8 ⭐"},
        {"name": "Vikram Singh", "role": "Worker", "status": "⚪ Offline", "tasks": "1 active", "rating": "4.6 ⭐"}
    ]
    
    for idx, member in enumerate(members):
        col1, col2, col3, col4, col5 = st.columns([2, 1, 1, 1, 0.8])
        with col1:
            st.markdown(f"**{member['name']}** ({member['role']})")
        with col2:
            st.caption(member['status'])
        with col3:
            st.caption(member['tasks'])
        with col4:
            st.caption(member['rating'])
        with col5:
            if st.button("💬", key=f"msg_{idx}"):
                st.info("Opening chat...")

with tab2:
    st.markdown("### ✅ Task Management")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("➕ New Task", type="primary", use_container_width=True):
            st.session_state.show_new_task = True
    with col2:
        view = st.selectbox("View", ["All Tasks", "My Tasks", "Team Tasks"])
    with col3:
        filter_status = st.selectbox("Status", ["All", "Pending", "In Progress", "Completed"])
    
    if st.session_state.show_new_task:
        with st.expander("➕ Create New Task", expanded=True):
            task_title = st.text_input("Task Title *", placeholder="e.g., Apply fertilizer to Field A")
            
            col1, col2 = st.columns(2)
            with col1:
                assign_to = st.multiselect("Assign To *", ["Rajesh Kumar", "Priya Sharma", "Amit Patel", "Sunita Devi"])
                priority = st.selectbox("Priority *", ["Low", "Medium", "High", "Urgent"])
            with col2:
                due_date = st.date_input("Due Date *")
                category = st.selectbox("Category", ["Field Work", "Equipment", "Irrigation", "Pest Control", "General"])
            
            description = st.text_area("Description", placeholder="Task details and instructions...", height=100)
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("✅ Create Task", use_container_width=True):
                    st.success("✅ Task created and assigned!")
                    st.session_state.show_new_task = False
                    st.rerun()
            with col2:
                if st.button("❌ Cancel", use_container_width=True):
                    st.session_state.show_new_task = False
                    st.rerun()
    
    st.divider()
    
    st.markdown("#### 📋 Task List")
    
    tasks_df = pd.DataFrame({
        'Task': ['Apply fertilizer - Field A', 'Check irrigation system', 'Pest inspection - Field C', 'Harvest wheat - Field B', 'Clean equipment'],
        'Assigned To': ['Amit Patel', 'Rajesh Kumar', 'Priya Sharma', 'Sunita Devi', 'Vikram Singh'],
        'Priority': ['🔴 High', '🟡 Medium', '🔴 High', '🟢 Low', '🟢 Low'],
        'Due Date': ['Today', 'Tomorrow', 'Today', 'Oct 30', 'Oct 28'],
        'Status': ['🟡 In Progress', '✅ Completed', '⏰ Pending', '⏰ Pending', '✅ Completed'],
        'Progress': ['60%', '100%', '0%', '0%', '100%']
    })
    
    st.dataframe(tasks_df, use_container_width=True, hide_index=True)

with tab3:
    st.markdown("### 💬 Team Chat")
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        st.markdown("**Channels**")
        channels = ["# General", "# Field Updates", "# Equipment", "# Announcements"]
        for channel in channels:
            if st.button(channel, key=f"channel_{channel}", use_container_width=True):
                st.session_state.selected_channel = channel
    
    with col2:
        channel = st.session_state.selected_channel
        st.markdown(f"**{channel}**")
        
        st.divider()
        
        st.markdown("**Rajesh Kumar** - 2 hours ago")
        st.markdown("Field A fertilizer application completed successfully.")
        st.divider()
        
        st.markdown("**Priya Sharma** - 1 hour ago")
        st.markdown("Irrigation system check done. Everything working fine.")
        st.divider()
        
        st.markdown("**You** - 30 minutes ago")
        st.markdown("Great work team! Let's prepare for tomorrow's harvest.")
        
        st.divider()
        
        new_msg = st.text_area("Type your message...", height=80)
        if st.button("📤 Send Message", type="primary", use_container_width=True):
            st.success("✅ Message sent!")

with tab4:
    st.markdown("### 📊 Team Performance Reports")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Tasks Completed</div>
        <div style="font-size: 1.5rem; color: #86efac; font-weight: 700;">156</div>
        <div style="color: #f0fdf4; font-size: 0.8rem;">+12 this week</div></div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">On-Time Rate</div>
        <div style="font-size: 1.5rem; color: #86efac; font-weight: 700;">92%</div>
        <div style="color: #f0fdf4; font-size: 0.8rem;">+3%</div></div>""", unsafe_allow_html=True)
    with col3:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Avg Response</div>
        <div style="font-size: 1.5rem; color: #86efac; font-weight: 700;">1.2 hrs</div>
        <div style="color: #f0fdf4; font-size: 0.8rem;">-0.3h</div></div>""", unsafe_allow_html=True)
    with col4:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Team Efficiency</div>
        <div style="font-size: 1.5rem; color: #86efac; font-weight: 700;">87%</div>
        <div style="color: #f0fdf4; font-size: 0.8rem;">+5%</div></div>""", unsafe_allow_html=True)
    
    st.divider()
    
    st.markdown("##### 👥 Individual Performance")
    
    performance_df = pd.DataFrame({
        'Member': ['Rajesh Kumar', 'Priya Sharma', 'Amit Patel', 'Sunita Devi', 'Vikram Singh'],
        'Role': ['Manager', 'Supervisor', 'Worker', 'Worker', 'Worker'],
        'Tasks': [45, 38, 32, 35, 28],
        'On-Time %': ['95%', '92%', '88%', '91%', '85%'],
        'Rating': ['4.8 ⭐', '4.9 ⭐', '4.7 ⭐', '4.8 ⭐', '4.6 ⭐'],
        'Attendance': ['98%', '100%', '95%', '97%', '93%']
    })
    
    st.dataframe(performance_df, use_container_width=True, hide_index=True)
    
    st.divider()
    
    st.markdown("##### 📈 Task Completion Trend")
    
    weeks = ['Week 1', 'Week 2', 'Week 3', 'Week 4']
    completed = [35, 38, 42, 41]
    
    fig = go.Figure()
    fig.add_trace(go.Bar(x=weeks, y=completed, marker_color='#22c55e', text=completed, textposition='outside'))
    fig.update_layout(xaxis_title="Week", yaxis_title="Tasks Completed", height=350, 
                     paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0.1)')
    st.plotly_chart(fig, use_container_width=True)

with tab5:
    st.markdown("### ⚙️ Team Settings")
    
    st.markdown("##### 🔧 Team Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        team_name = st.text_input("Team Name", value="Green Valley Farm Team")
        max_members = st.number_input("Maximum Team Size", 1, 100, 20)
        
        st.markdown("**Permissions**")
        workers_create_tasks = st.checkbox("Workers can create tasks", value=False)
        workers_assign_tasks = st.checkbox("Workers can assign tasks", value=False)
    
    with col2:
        work_hours_start = st.time_input("Work Hours Start", value=datetime.strptime("08:00", "%H:%M").time())
        work_hours_end = st.time_input("Work Hours End", value=datetime.strptime("18:00", "%H:%M").time())
        
        st.markdown("**Task Settings**")
        auto_remind = st.checkbox("Auto-remind before task deadline", value=True)
        if auto_remind:
            remind_hours = st.number_input("Remind (hours before)", 1, 48, 2)
    
    st.divider()
    
    st.markdown("##### 🔔 Team Notifications")
    
    col1, col2 = st.columns(2)
    
    with col1:
        notify_new_task = st.checkbox("Notify on new task assignment", value=True)
        notify_task_complete = st.checkbox("Notify on task completion", value=True)
        notify_overdue = st.checkbox("Notify on overdue tasks", value=True)
    
    with col2:
        notify_mentions = st.checkbox("Notify when mentioned in chat", value=True)
        notify_announcements = st.checkbox("Notify on team announcements", value=True)
        notification_method = st.multiselect("Notification Methods", ["In-app", "Email", "SMS"], default=["In-app"])
    
    st.divider()
    
    st.markdown("##### 📅 Work Schedule")
    
    work_days = st.multiselect("Working Days",
        ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
        default=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"])
    
    holidays = st.text_area("Holidays (one per line)",
        value="Jan 26 - Republic Day\nAug 15 - Independence Day\nOct 2 - Gandhi Jayanti",
        height=100)
    
    if st.button("💾 Save Team Settings", type="primary", use_container_width=True):
        st.success("✅ Team settings saved successfully!")

with st.sidebar:
    st.markdown("### 🤝 Team Collaboration")
    st.info("✅ Manage team members\n✅ Assign & track tasks\n✅ Real-time chat\n✅ Performance reports")
    
    st.divider()
    
    st.markdown("### 📊 Quick Stats")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Online", "3/12")
    with col2:
        st.metric("Tasks Today", "8")
    
    st.divider()
    
    st.markdown("### 📋 Team Leads")
    for lead in ["Rajesh Kumar", "Priya Sharma"]:
        st.caption(f"✅ {lead}")

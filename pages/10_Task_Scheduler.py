import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sys
import os

# Fix import path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

st.set_page_config(
    page_title="Task Scheduler",
    page_icon="📅",
    layout="wide"
)

# Enhanced Custom CSS
st.markdown("""
    <style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 20px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.2);
    }
    
    .task-card {
        padding: 20px;
        border-radius: 15px;
        margin: 15px 0;
        border-left: 6px solid;
        background: white;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        transition: all 0.3s ease;
    }
    
    .task-card:hover {
        transform: translateX(5px);
        box-shadow: 0 6px 20px rgba(0,0,0,0.15);
    }
    
    .task-pending { 
        border-color: #FF9800; 
        background: linear-gradient(135deg, #FFF3E0 0%, #FFE0B2 100%);
    }
    
    .task-completed { 
        border-color: #4CAF50; 
        background: linear-gradient(135deg, #E8F5E9 0%, #C8E6C9 100%);
    }
    
    .priority-badge {
        display: inline-block;
        padding: 5px 15px;
        border-radius: 20px;
        font-weight: bold;
        font-size: 0.85rem;
    }
    
    .priority-high { background: #F44336; color: white; }
    .priority-medium { background: #FF9800; color: white; }
    .priority-low { background: #4CAF50; color: white; }
    
    .category-badge {
        display: inline-block;
        padding: 5px 12px;
        border-radius: 15px;
        background: #E3F2FD;
        color: #1976D2;
        font-size: 0.85rem;
        font-weight: 500;
    }
    
    .stat-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 25px;
        border-radius: 15px;
        color: white;
        text-align: center;
        box-shadow: 0 6px 15px rgba(0,0,0,0.15);
        height: 100%;
    }
    
    .stat-number {
        font-size: 3rem;
        font-weight: bold;
        margin: 10px 0;
    }
    
    .stat-label {
        font-size: 1.1rem;
        opacity: 0.9;
    }
    
    .calendar-event {
        background: white;
        padding: 12px;
        border-radius: 10px;
        margin: 8px 0;
        border-left: 4px solid #667eea;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    }
    
    .progress-container {
        background: #f0f0f0;
        border-radius: 10px;
        overflow: hidden;
        height: 25px;
        margin: 10px 0;
    }
    
    .progress-bar {
        background: linear-gradient(90deg, #4CAF50 0%, #8BC34A 100%);
        height: 100%;
        text-align: center;
        line-height: 25px;
        color: white;
        font-weight: bold;
        transition: width 0.5s ease;
    }
    
    .time-badge {
        display: inline-block;
        padding: 5px 12px;
        border-radius: 15px;
        background: #E8F5E9;
        color: #2E7D32;
        font-weight: 500;
    }
    
    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateY(-20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .animate-in {
        animation: slideIn 0.5s ease;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'tasks' not in st.session_state:
    st.session_state.tasks = [
        {
            'id': 1,
            'title': 'Morning Irrigation Check',
            'category': 'Irrigation',
            'priority': 'High',
            'due_date': datetime.now().strftime('%Y-%m-%d'),
            'time': '06:00',
            'assignee': 'John',
            'description': 'Check all irrigation systems and water pressure',
            'notes': 'Focus on Field A and B',
            'status': 'Pending',
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'completed_at': None
        },
        {
            'id': 2,
            'title': 'Apply Fertilizer - Wheat Field',
            'category': 'Fertilization',
            'priority': 'Medium',
            'due_date': datetime.now().strftime('%Y-%m-%d'),
            'time': '09:00',
            'assignee': 'Mike',
            'description': 'Apply NPK fertilizer to wheat field section C',
            'notes': '50kg per acre',
            'status': 'Pending',
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'completed_at': None
        }
    ]

# Header
st.markdown("""
    <div class="main-header animate-in">
        <h1 style="margin: 0; font-size: 3rem;">📅 Smart Task Scheduler</h1>
        <p style="margin: 10px 0 0 0; font-size: 1.2rem; opacity: 0.95;">
            Automate and manage all your farm tasks efficiently
        </p>
    </div>
""", unsafe_allow_html=True)

# Quick Stats Bar
today = datetime.now().date()
today_tasks = [t for t in st.session_state.tasks 
               if datetime.strptime(t['due_date'], '%Y-%m-%d').date() == today]
completed_today = len([t for t in today_tasks if t['status'] == 'Completed'])
pending_today = len([t for t in today_tasks if t['status'] == 'Pending'])
overdue_tasks = len([t for t in st.session_state.tasks 
                     if datetime.strptime(t['due_date'], '%Y-%m-%d').date() < today 
                     and t['status'] == 'Pending'])

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
        <div class="stat-card" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
            <div class="stat-number">{len(today_tasks)}</div>
            <div class="stat-label">📋 Today's Tasks</div>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
        <div class="stat-card" style="background: linear-gradient(135deg, #4CAF50 0%, #8BC34A 100%);">
            <div class="stat-number">{completed_today}</div>
            <div class="stat-label">✅ Completed</div>
        </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
        <div class="stat-card" style="background: linear-gradient(135deg, #FF9800 0%, #FFA726 100%);">
            <div class="stat-number">{pending_today}</div>
            <div class="stat-label">⏳ Pending</div>
        </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
        <div class="stat-card" style="background: linear-gradient(135deg, #F44336 0%, #E53935 100%);">
            <div class="stat-number">{overdue_tasks}</div>
            <div class="stat-label">🚨 Overdue</div>
        </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📋 Today's Tasks",
    "➕ Add Task",
    "🔄 Recurring Tasks",
    "📆 Calendar View",
    "📊 Analytics"
])

with tab1:
    st.markdown("## 📋 Today's Schedule")
    
    if today_tasks:
        # Progress bar
        completion_pct = (completed_today / len(today_tasks) * 100) if len(today_tasks) > 0 else 0
        
        st.markdown(f"""
            <div style="margin: 20px 0;">
                <h4>Today's Progress: {completion_pct:.0f}%</h4>
                <div class="progress-container">
                    <div class="progress-bar" style="width: {completion_pct}%;">
                        {completed_today}/{len(today_tasks)} Completed
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Pending tasks
        pending = [t for t in today_tasks if t['status'] == 'Pending']
        completed = [t for t in today_tasks if t['status'] == 'Completed']
        
        if pending:
            st.markdown("### ⏳ Pending Tasks")
            for task in pending:
                priority_class = f"priority-{task['priority'].lower()}"
                
                col1, col2 = st.columns([5, 1])
                
                with col1:
                    priority_icon = '🔴' if task['priority'] == 'High' else '🟡' if task['priority'] == 'Medium' else '🟢'
                    st.markdown(f"""
                        <div class="task-card task-pending animate-in">
                            <h3 style="margin:0 0 10px 0; color: #333;">
                                {task['title']}
                            </h3>
                            <div style="margin: 10px 0;">
                                <span class="category-badge">📂 {task['category']}</span>
                                <span class="{priority_class} priority-badge">
                                    {priority_icon} {task['priority']}
                                </span>
                                <span class="time-badge">🕐 {task['time']}</span>
                            </div>
                            <p style="margin:10px 0; color: #666; line-height: 1.6;">
                                <strong>Description:</strong> {task['description']}
                            </p>
                            {f'<p style="margin:5px 0; color: #888;"><strong>Assigned to:</strong> {task["assignee"]}</p>' if task['assignee'] else ''}
                            {f'<p style="margin:5px 0; color: #888;"><strong>Notes:</strong> {task["notes"]}</p>' if task['notes'] else ''}
                        </div>
                    """, unsafe_allow_html=True)
                
                with col2:
                    if st.button(f"✅ Complete", key=f"complete_{task['id']}", use_container_width=True):
                        task['status'] = 'Completed'
                        task['completed_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        st.success("✅ Task completed!")
                        st.rerun()
        
        if completed:
            st.markdown("---")
            st.markdown("### ✅ Completed Tasks")
            for task in completed:
                st.markdown(f"""
                    <div class="task-card task-completed">
                        <h4 style="margin:0; color: #2E7D32;">
                            ✅ {task['title']}
                        </h4>
                        <p style="margin:5px 0; color: #666;">
                            <span class="category-badge">{task['category']}</span>
                            Completed at {task['completed_at']}
                        </p>
                    </div>
                """, unsafe_allow_html=True)
    else:
        st.markdown("""
            <div style="text-align: center; padding: 50px; background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%); 
                        border-radius: 20px; margin: 20px 0;">
                <h2 style="color: #1976D2;">🎉 No Tasks Scheduled for Today!</h2>
                <p style="color: #666; font-size: 1.2rem;">
                    Enjoy your day or add new tasks to stay productive.
                </p>
            </div>
        """, unsafe_allow_html=True)
    
    # Upcoming tasks
    st.markdown("---")
    st.markdown("## 📅 Upcoming Tasks (Next 7 Days)")
    
    upcoming = [t for t in st.session_state.tasks 
                if datetime.strptime(t['due_date'], '%Y-%m-%d').date() > today 
                and datetime.strptime(t['due_date'], '%Y-%m-%d').date() <= today + timedelta(days=7)
                and t['status'] == 'Pending']
    
    if upcoming:
        for task in upcoming[:5]:
            days_left = (datetime.strptime(task['due_date'], '%Y-%m-%d').date() - today).days
            st.markdown(f"""
                <div class="calendar-event">
                    <strong>📌 {task['title']}</strong><br>
                    <span style="color: #666;">
                        Due in {days_left} day{'s' if days_left > 1 else ''} ({task['due_date']}) at {task['time']}
                    </span>
                    <span class="category-badge" style="margin-left: 10px;">{task['category']}</span>
                </div>
            """, unsafe_allow_html=True)
    else:
        st.info("📭 No upcoming tasks in the next 7 days")

with tab2:
    st.markdown("## ➕ Create New Task")
    
    with st.form("add_task_form", clear_on_submit=True):
        st.markdown("### Task Details")
        
        col1, col2 = st.columns(2)
        
        with col1:
            task_title = st.text_input(
                "Task Title *",
                placeholder="e.g., Apply fertilizer to wheat field",
                help="Enter a clear, descriptive title"
            )
            task_category = st.selectbox(
                "Category *",
                ["Irrigation", "Fertilization", "Pest Control", "Harvesting", 
                 "Planting", "Maintenance", "Monitoring", "Livestock", "Equipment", "Other"],
                help="Select the task category"
            )
            task_priority = st.select_slider(
                "Priority Level *",
                options=["Low", "Medium", "High"],
                value="Medium"
            )
        
        with col2:
            task_date = st.date_input(
                "Due Date *",
                value=datetime.now(),
                help="When should this task be completed?"
            )
            task_time = st.time_input(
                "Time *",
                value=datetime.now().time(),
                help="Preferred time for this task"
            )
            task_assignee = st.text_input(
                "Assign To",
                placeholder="Team member name (optional)"
            )
        
        st.markdown("### Additional Information")
        
        task_description = st.text_area(
            "Description",
            placeholder="Provide details about what needs to be done...",
            height=100
        )
        task_notes = st.text_area(
            "Notes & Instructions",
            placeholder="Any special instructions or reminders...",
            height=80
        )
        
        col1, col2 = st.columns([1, 3])
        with col1:
            submitted = st.form_submit_button("💾 Save Task", use_container_width=True)
        with col2:
            st.form_submit_button("🔄 Reset", use_container_width=True)
        
        if submitted and task_title:
            new_task = {
                'id': len(st.session_state.tasks) + 1,
                'title': task_title,
                'category': task_category,
                'priority': task_priority,
                'due_date': task_date.strftime('%Y-%m-%d'),
                'time': task_time.strftime('%H:%M'),
                'assignee': task_assignee,
                'description': task_description,
                'notes': task_notes,
                'status': 'Pending',
                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'completed_at': None
            }
            st.session_state.tasks.append(new_task)
            st.success(f"✅ Task '{task_title}' added successfully!")
            st.balloons()
            st.rerun()
        elif submitted:
            st.error("⚠️ Please enter a task title")

with tab3:
    st.markdown("## 🔄 Recurring Tasks & Templates")
    
    st.markdown("### Create Recurring Schedule")
    
    with st.form("recurring_task"):
        col1, col2 = st.columns(2)
        
        with col1:
            recur_title = st.text_input("Task Name", placeholder="e.g., Daily irrigation check")
            recur_category = st.selectbox(
                "Category",
                ["Irrigation", "Fertilization", "Pest Control", "Monitoring", "Maintenance", "Other"],
                key="recur_cat"
            )
            recur_frequency = st.selectbox(
                "Frequency",
                ["Daily", "Every 2 Days", "Every 3 Days", "Weekly", "Bi-Weekly", "Monthly"]
            )
        
        with col2:
            recur_start = st.date_input("Start Date", value=datetime.now(), key="recur_start")
            recur_time = st.time_input("Time", value=datetime.strptime("06:00", "%H:%M").time())
            recur_duration = st.number_input("Duration (days)", min_value=1, max_value=365, value=30)
        
        recur_desc = st.text_area("Description", key="recur_desc", placeholder="Task details...")
        recur_priority = st.select_slider("Priority", options=["Low", "Medium", "High"], value="Medium")
        
        if st.form_submit_button("➕ Generate Recurring Tasks", use_container_width=True):
            if recur_title:
                freq_map = {
                    "Daily": 1, "Every 2 Days": 2, "Every 3 Days": 3,
                    "Weekly": 7, "Bi-Weekly": 14, "Monthly": 30
                }
                
                interval = freq_map[recur_frequency]
                num_tasks = recur_duration // interval
                
                for i in range(num_tasks):
                    task_date = recur_start + timedelta(days=i * interval)
                    
                    new_task = {
                        'id': len(st.session_state.tasks) + 1,
                        'title': f"{recur_title}",
                        'category': recur_category,
                        'priority': recur_priority,
                        'due_date': task_date.strftime('%Y-%m-%d'),
                        'time': recur_time.strftime('%H:%M'),
                        'assignee': '',
                        'description': recur_desc,
                        'notes': f'Recurring: {recur_frequency}',
                        'status': 'Pending',
                        'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        'completed_at': None
                    }
                    st.session_state.tasks.append(new_task)
                
                st.success(f"✅ Created {num_tasks} recurring tasks!")
                st.balloons()
                st.rerun()
    
    # Templates section - completely outside the form
    st.markdown("---")
    st.markdown("### 📋 Quick Templates")
    
    templates = {
        "🌅 Morning Check": {
            "category": "Monitoring",
            "time": "06:00",
            "description": "Check sensors, irrigation, and crop health"
        },
        "💧 Irrigation Cycle": {
            "category": "Irrigation",
            "time": "07:00",
            "description": "Run scheduled irrigation for all zones"
        },
        "🌱 Fertilizer Application": {
            "category": "Fertilization",
            "time": "08:00",
            "description": "Apply fertilizers to designated areas"
        },
        "🐛 Pest Inspection": {
            "category": "Pest Control",
            "time": "16:00",
            "description": "Inspect crops for pests and diseases"
        },
        "🌾 Harvest Preparation": {
            "category": "Harvesting",
            "time": "09:00",
            "description": "Prepare equipment and check crop readiness"
        },
        "🌙 Evening Rounds": {
            "category": "Monitoring",
            "time": "18:00",
            "description": "Final check of all systems before sunset"
        }
    }
    
    # Display templates in 3 columns
    cols = st.columns(3)
    for idx, (name, details) in enumerate(templates.items()):
        with cols[idx % 3]:
            if st.button(name, key=f"template_{idx}", use_container_width=True):
                new_task = {
                    'id': len(st.session_state.tasks) + 1,
                    'title': name,
                    'category': details['category'],
                    'priority': 'Medium',
                    'due_date': datetime.now().strftime('%Y-%m-%d'),
                    'time': details['time'],
                    'assignee': '',
                    'description': details['description'],
                    'notes': 'Created from template',
                    'status': 'Pending',
                    'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'completed_at': None
                }
                st.session_state.tasks.append(new_task)
                st.success(f"✅ Added '{name}' to today's tasks!")
                st.rerun()

with tab4:
    st.markdown("## 📆 Calendar View")
    
    if st.session_state.tasks:
        df = pd.DataFrame(st.session_state.tasks)
        df['due_date'] = pd.to_datetime(df['due_date'])
        
        col1, col2, col3 = st.columns([2, 2, 1])
        with col1:
            view_start = st.date_input("From Date", value=datetime.now(), key="cal_start")
        with col2:
            view_end = st.date_input("To Date", value=datetime.now() + timedelta(days=30), key="cal_end")
        with col3:
            view_filter = st.selectbox("Status", ["All", "Pending", "Completed"])
        
        mask = (df['due_date'] >= pd.to_datetime(view_start)) & (df['due_date'] <= pd.to_datetime(view_end))
        filtered_df = df[mask]
        
        if view_filter != "All":
            filtered_df = filtered_df[filtered_df['status'] == view_filter]
        
        if not filtered_df.empty:
            st.markdown("---")
            st.markdown(f"### 📅 Tasks from {view_start} to {view_end}")
            
            for date, tasks in filtered_df.groupby(filtered_df['due_date'].dt.date):
                date_str = date.strftime('%A, %B %d, %Y')
                
                with st.expander(f"📅 {date_str} ({len(tasks)} tasks)", expanded=(date == today)):
                    for _, task in tasks.iterrows():
                        priority_icon = "🔴" if task['priority'] == 'High' else "🟡" if task['priority'] == 'Medium' else "🟢"
                        status_icon = "✅" if task['status'] == 'Completed' else "⏳"
                        
                        st.markdown(f"""
                            <div class="calendar-event">
                                {status_icon} {priority_icon} <strong>{task['title']}</strong> 
                                <span class="time-badge">{task['time']}</span>
                                <span class="category-badge">{task['category']}</span>
                                <br>
                                <span style="color: #888; font-size: 0.9rem;">{task['description']}</span>
                            </div>
                        """, unsafe_allow_html=True)
            
            st.markdown("---")
            st.markdown("### 📊 Timeline Overview")
            
            fig = px.scatter(
                filtered_df,
                x='due_date',
                y='category',
                color='priority',
                size=[10] * len(filtered_df),
                hover_data=['title', 'status', 'time'],
                title='Task Timeline by Category',
                color_discrete_map={'High': '#F44336', 'Medium': '#FF9800', 'Low': '#4CAF50'}
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📭 No tasks found in the selected date range")
    else:
        st.info("📝 No tasks scheduled yet. Add your first task!")

with tab5:
    st.markdown("## 📊 Analytics Dashboard")
    
    if st.session_state.tasks:
        df = pd.DataFrame(st.session_state.tasks)
        # Convert date columns to datetime
        df['due_date'] = pd.to_datetime(df['due_date'])
        df['created_at'] = pd.to_datetime(df['created_at'])
        
        total_tasks = len(df)
        completed_tasks = len(df[df['status'] == 'Completed'])
        pending_tasks = len(df[df['status'] == 'Pending'])
        completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
        
        col1, col2, col3, col4 = st.columns(4)
        
        col1.metric("📝 Total Tasks", total_tasks)
        col2.metric("✅ Completed", completed_tasks, delta=f"{completion_rate:.1f}%")
        col3.metric("⏳ Pending", pending_tasks)
        col4.metric("🚨 Overdue", overdue_tasks)
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📊 Tasks by Category")
            category_counts = df['category'].value_counts()
            fig = px.pie(
                values=category_counts.values,
                names=category_counts.index,
                hole=0.4,
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            fig.update_traces(textposition='inside', textinfo='percent+label')
            fig.update_layout(showlegend=True, height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("### 🎯 Tasks by Priority")
            priority_counts = df['priority'].value_counts()
            colors = {'High': '#F44336', 'Medium': '#FF9800', 'Low': '#4CAF50'}
            fig = px.bar(
                x=priority_counts.index,
                y=priority_counts.values,
                labels={'x': 'Priority', 'y': 'Number of Tasks'},
                color=priority_counts.index,
                color_discrete_map=colors
            )
            fig.update_layout(showlegend=False, height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        st.markdown("### 📋 All Tasks Management")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            filter_status = st.selectbox("Filter Status", ["All", "Pending", "Completed"])
        with col2:
            filter_category = st.selectbox("Filter Category", ["All"] + list(df['category'].unique()))
        with col3:
            filter_priority = st.selectbox("Filter Priority", ["All", "High", "Medium", "Low"])
        
        display_df = df.copy()
        if filter_status != "All":
            display_df = display_df[display_df['status'] == filter_status]
        if filter_category != "All":
            display_df = display_df[display_df['category'] == filter_category]
        if filter_priority != "All":
            display_df = display_df[display_df['priority'] == filter_priority]
        
        st.dataframe(
            display_df[['title', 'category', 'priority', 'due_date', 'time', 'status', 'assignee']],
            use_container_width=True,
            hide_index=True
        )
        
        col1, col2 = st.columns([1, 3])
        with col1:
            csv = display_df.to_csv(index=False)
            st.download_button(
                "📥 Download CSV",
                csv,
                f"tasks_{datetime.now().strftime('%Y%m%d')}.csv",
                "text/csv",
                use_container_width=True
            )
        with col2:
            if st.button("🗑️ Clear Completed", use_container_width=True):
                st.session_state.tasks = [t for t in st.session_state.tasks if t['status'] != 'Completed']
                st.success("✅ Completed tasks cleared!")
                st.rerun()
        
        # Productivity insights
        st.markdown("---")
        st.markdown("### 💡 Productivity Insights")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            most_common_cat = df['category'].mode()[0] if not df.empty else "N/A"
            st.markdown(f"""
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                            padding: 20px; border-radius: 15px; color: white; text-align: center;">
                    <h4>📊 Most Common Category</h4>
                    <h2>{most_common_cat}</h2>
                </div>
            """, unsafe_allow_html=True)
        
        with col2:
            avg_daily = len(df) / max((df['due_date'].max() - df['due_date'].min()).days, 1) if len(df) > 0 else 0
            st.markdown(f"""
                <div style="background: linear-gradient(135deg, #4CAF50 0%, #8BC34A 100%); 
                            padding: 20px; border-radius: 15px; color: white; text-align: center;">
                    <h4>📈 Avg Tasks Per Day</h4>
                    <h2>{avg_daily:.1f}</h2>
                </div>
            """, unsafe_allow_html=True)
        
        with col3:
            high_priority_pct = (len(df[df['priority'] == 'High']) / len(df) * 100) if len(df) > 0 else 0
            st.markdown(f"""
                <div style="background: linear-gradient(135deg, #F44336 0%, #E53935 100%); 
                            padding: 20px; border-radius: 15px; color: white; text-align: center;">
                    <h4>🔴 High Priority Tasks</h4>
                    <h2>{high_priority_pct:.0f}%</h2>
                </div>
            """, unsafe_allow_html=True)
        
        # Recommendations
        st.markdown("---")
        st.markdown("### 🎯 Smart Recommendations")
        
        recommendations = []
        
        if overdue_tasks > 0:
            recommendations.append(f"⚠️ You have {overdue_tasks} overdue task(s). Consider rescheduling or completing them soon.")
        
        if pending_today > 5:
            recommendations.append(f"📋 You have {pending_today} tasks today. Prioritize high-priority tasks first.")
        
        if completion_rate < 50 and total_tasks > 5:
            recommendations.append("📈 Your completion rate is below 50%. Try breaking down tasks into smaller, manageable items.")
        
        if high_priority_pct > 50:
            recommendations.append("🔴 More than half your tasks are high priority. Consider reassessing priorities.")
        
        if not recommendations:
            recommendations.append("✅ Great job! You're managing your tasks well. Keep up the good work!")
        
        for rec in recommendations:
            st.info(rec)
        
    else:
        st.markdown("""
            <div style="text-align: center; padding: 80px; background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%); 
                        border-radius: 20px;">
                <h2 style="color: #667eea;">📊 No Data Available</h2>
                <p style="color: #666; font-size: 1.2rem;">
                    Start adding tasks to see analytics and insights!
                </p>
            </div>
        """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
    <div style="text-align: center; padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                border-radius: 15px; color: white; margin-top: 30px;">
        <h3 style="margin: 0;">📅 Smart Task Scheduler</h3>
        <p style="margin: 5px 0; opacity: 0.9;">Never miss a farm activity again!</p>
        <p style="margin: 5px 0; font-size: 0.9rem; opacity: 0.8;">
            Stay organized • Boost productivity • Achieve your goals
        </p>
    </div>
""", unsafe_allow_html=True)

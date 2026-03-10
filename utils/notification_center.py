"""
Notification Center for Smart Agriculture Assistant
Centralized notification management system
"""

import streamlit as st
from datetime import datetime, timedelta
import json
import os

class NotificationCenter:
    """Manage all application notifications"""
    
    def __init__(self, data_file="data/notifications.json"):
        self.data_file = data_file
        self.ensure_data_file()
        
    def ensure_data_file(self):
        """Create notifications data file if it doesn't exist"""
        os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
        if not os.path.exists(self.data_file):
            self.save_notifications([])
    
    def load_notifications(self):
        """Load all notifications"""
        try:
            with open(self.data_file, 'r') as f:
                return json.load(f)
        except:
            return []
    
    def save_notifications(self, notifications):
        """Save notifications to file"""
        with open(self.data_file, 'w') as f:
            json.dump(notifications, f, indent=4)
    
    def add_notification(self, title, message, type='info', priority='normal', action_url=None):
        """
        Add a new notification
        
        Args:
            title: Notification title
            message: Notification message
            type: info, success, warning, error
            priority: low, normal, high, critical
            action_url: Optional URL to navigate to
        """
        notifications = self.load_notifications()
        
        notification = {
            'id': len(notifications) + 1,
            'title': title,
            'message': message,
            'type': type,
            'priority': priority,
            'timestamp': datetime.now().isoformat(),
            'read': False,
            'action_url': action_url
        }
        
        notifications.insert(0, notification)  # Add to beginning
        self.save_notifications(notifications)
        
        return notification['id']
    
    def mark_as_read(self, notification_id):
        """Mark notification as read"""
        notifications = self.load_notifications()
        
        for notif in notifications:
            if notif['id'] == notification_id:
                notif['read'] = True
                break
        
        self.save_notifications(notifications)
    
    def mark_all_as_read(self):
        """Mark all notifications as read"""
        notifications = self.load_notifications()
        
        for notif in notifications:
            notif['read'] = True
        
        self.save_notifications(notifications)
    
    def delete_notification(self, notification_id):
        """Delete a notification"""
        notifications = self.load_notifications()
        notifications = [n for n in notifications if n['id'] != notification_id]
        self.save_notifications(notifications)
    
    def clear_all(self):
        """Clear all notifications"""
        self.save_notifications([])
    
    def get_unread_count(self):
        """Get count of unread notifications"""
        notifications = self.load_notifications()
        return sum(1 for n in notifications if not n['read'])
    
    def get_notifications_by_type(self, type=None, unread_only=False):
        """Get filtered notifications"""
        notifications = self.load_notifications()
        
        if unread_only:
            notifications = [n for n in notifications if not n['read']]
        
        if type:
            notifications = [n for n in notifications if n['type'] == type]
        
        return notifications


def show_notification_center():
    """Display notification center UI"""
    st.markdown("### 🔔 Notification Center")
    
    nc = NotificationCenter()
    
    # Tabs
    tab1, tab2, tab3 = st.tabs(["📬 All", "🆕 Unread", "⚙️ Settings"])
    
    with tab1:
        notifications = nc.load_notifications()
        
        if not notifications:
            st.info("📭 No notifications yet")
        else:
            # Action buttons
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("✅ Mark All as Read", use_container_width=True):
                    nc.mark_all_as_read()
                    st.rerun()
            with col2:
                if st.button("🗑️ Clear All", use_container_width=True):
                    nc.clear_all()
                    st.success("Notifications cleared!")
                    st.rerun()
            with col3:
                unread_count = nc.get_unread_count()
                st.metric("Unread", unread_count)
            
            st.markdown("---")
            
            # Display notifications
            for notif in notifications:
                display_notification(notif, nc)
    
    with tab2:
        unread_notifications = nc.get_notifications_by_type(unread_only=True)
        
        if not unread_notifications:
            st.success("✅ All caught up! No unread notifications")
        else:
            st.info(f"📬 {len(unread_notifications)} unread notifications")
            
            for notif in unread_notifications:
                display_notification(notif, nc)
    
    with tab3:
        st.markdown("#### ⚙️ Notification Preferences")
        
        enable_notifications = st.checkbox("Enable Notifications", value=True)
        
        st.markdown("**Notification Types:**")
        enable_weather = st.checkbox("Weather Alerts", value=True)
        enable_tasks = st.checkbox("Task Reminders", value=True)
        enable_finance = st.checkbox("Financial Updates", value=True)
        enable_system = st.checkbox("System Updates", value=True)
        
        st.markdown("**Sound & Display:**")
        enable_sound = st.checkbox("Enable Sound", value=False)
        enable_desktop = st.checkbox("Desktop Notifications", value=False)
        
        if st.button("💾 Save Preferences", type="primary"):
            st.success("✅ Preferences saved!")


def display_notification(notif, nc):
    """Display a single notification"""
    # Icon based on type
    type_icons = {
        'info': 'ℹ️',
        'success': '✅',
        'warning': '⚠️',
        'error': '❌',
        'weather': '🌤️',
        'task': '✓',
        'finance': '💰',
        'system': '🔧'
    }
    
    icon = type_icons.get(notif['type'], 'ℹ️')
    
    # Priority badge
    priority_colors = {
        'low': '#3b82f6',
        'normal': '#10b981',
        'high': '#f59e0b',
        'critical': '#ef4444'
    }
    
    priority_color = priority_colors.get(notif['priority'], '#10b981')
    
    # Background color based on read status
    bg_color = '#f8f9fa' if notif['read'] else '#ffffff'
    border_color = '#e2e8f0' if notif['read'] else '#667eea'
    
    # Format timestamp
    timestamp = datetime.fromisoformat(notif['timestamp'])
    time_diff = datetime.now() - timestamp
    
    if time_diff.days > 0:
        time_str = f"{time_diff.days}d ago"
    elif time_diff.seconds > 3600:
        time_str = f"{time_diff.seconds // 3600}h ago"
    elif time_diff.seconds > 60:
        time_str = f"{time_diff.seconds // 60}m ago"
    else:
        time_str = "Just now"
    
    # Display notification card
    with st.container():
        st.markdown(f"""
        <div style='
            background: {bg_color};
            padding: 1rem;
            border-radius: 10px;
            border-left: 4px solid {border_color};
            margin-bottom: 0.5rem;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        '>
            <div style='display: flex; justify-content: space-between; align-items: start;'>
                <div style='flex: 1;'>
                    <div style='display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.5rem;'>
                        <span style='font-size: 1.5rem;'>{icon}</span>
                        <strong style='font-size: 1.1rem;'>{notif['title']}</strong>
                        <span style='
                            background: {priority_color};
                            color: white;
                            padding: 0.2rem 0.5rem;
                            border-radius: 12px;
                            font-size: 0.7rem;
                            text-transform: uppercase;
                        '>{notif['priority']}</span>
                    </div>
                    <p style='margin: 0.5rem 0; color: #4b5563;'>{notif['message']}</p>
                    <div style='font-size: 0.85rem; color: #9ca3af; margin-top: 0.5rem;'>
                        🕐 {time_str}
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Action buttons
        col1, col2, col3, col4 = st.columns([1, 1, 1, 3])
        
        with col1:
            if not notif['read']:
                if st.button("✓ Read", key=f"read_{notif['id']}", use_container_width=True):
                    nc.mark_as_read(notif['id'])
                    st.rerun()
        
        with col2:
            if st.button("🗑️ Delete", key=f"delete_{notif['id']}", use_container_width=True):
                nc.delete_notification(notif['id'])
                st.rerun()
        
        with col3:
            if notif.get('action_url'):
                if st.button("➡️ View", key=f"view_{notif['id']}", use_container_width=True):
                    st.switch_page(notif['action_url'])


def show_notification_badge(position='top-right'):
    """Show notification badge with unread count"""
    nc = NotificationCenter()
    unread_count = nc.get_unread_count()
    
    if unread_count > 0:
        positions = {
            'top-right': 'top: 1rem; right: 1rem;',
            'top-left': 'top: 1rem; left: 1rem;',
            'bottom-right': 'bottom: 1rem; right: 1rem;',
            'bottom-left': 'bottom: 1rem; left: 1rem;'
        }
        
        pos_style = positions.get(position, positions['top-right'])
        
        st.markdown(f"""
        <div style='
            position: fixed;
            {pos_style}
            z-index: 9999;
            background: #ef4444;
            color: white;
            width: 2rem;
            height: 2rem;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            box-shadow: 0 4px 12px rgba(239, 68, 68, 0.4);
            animation: pulse 2s infinite;
        '>
            {unread_count if unread_count < 100 else '99+'}
        </div>
        
        <style>
        @keyframes pulse {{
            0%, 100% {{ transform: scale(1); }}
            50% {{ transform: scale(1.1); }}
        }}
        </style>
        """, unsafe_allow_html=True)


def add_sample_notifications():
    """Add sample notifications for testing"""
    nc = NotificationCenter()
    
    # Sample notifications
    samples = [
        {
            'title': '🌧️ Heavy Rain Alert',
            'message': 'Heavy rainfall expected in next 24 hours. Ensure proper drainage.',
            'type': 'warning',
            'priority': 'high'
        },
        {
            'title': '✅ Task Completed',
            'message': 'Irrigation schedule for North Field completed successfully.',
            'type': 'success',
            'priority': 'normal'
        },
        {
            'title': '💰 Payment Received',
            'message': '₹50,000 payment received for rice harvest. Check finance tracker.',
            'type': 'success',
            'priority': 'high',
            'action_url': 'pages/9_Profit_Cost_Tracker.py'
        },
        {
            'title': '🌾 Harvest Reminder',
            'message': 'North Field wheat is ready for harvest. Optimal time is next 3 days.',
            'type': 'info',
            'priority': 'high'
        },
        {
            'title': '⚠️ Low Inventory',
            'message': 'Fertilizer stock is low (15 kg remaining). Reorder soon.',
            'type': 'warning',
            'priority': 'normal'
        },
        {
            'title': '🔧 System Update',
            'message': 'New features added: QR Code Generator and Weather Widgets.',
            'type': 'info',
            'priority': 'low'
        }
    ]
    
    for sample in samples:
        nc.add_notification(**sample)
    
    return len(samples)


def show_notification_sidebar_widget():
    """Compact notification widget for sidebar"""
    nc = NotificationCenter()
    unread_count = nc.get_unread_count()
    recent_notifications = nc.load_notifications()[:3]  # Last 3
    
    st.markdown(f"""
    <div style='
        background: white;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    '>
        <div style='display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;'>
            <strong>🔔 Notifications</strong>
            <span style='
                background: #ef4444;
                color: white;
                padding: 0.2rem 0.5rem;
                border-radius: 10px;
                font-size: 0.8rem;
                font-weight: bold;
            '>{unread_count}</span>
        </div>
    """, unsafe_allow_html=True)
    
    if recent_notifications:
        for notif in recent_notifications:
            read_indicator = "📬" if not notif['read'] else "📭"
            st.markdown(f"{read_indicator} {notif['title'][:30]}...")
    else:
        st.markdown("<small>No new notifications</small>", unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    if st.button("View All", use_container_width=True, key="view_all_notifs"):
        st.switch_page("pages/Notification_Center.py")


# Initialize session state for notifications
def init_notifications():
    """Initialize notification system in session state"""
    if 'notification_center' not in st.session_state:
        st.session_state.notification_center = NotificationCenter()
    
    if 'notification_sound' not in st.session_state:
        st.session_state.notification_sound = True
    
    if 'notification_types' not in st.session_state:
        st.session_state.notification_types = {
            'weather': True,
            'tasks': True,
            'finance': True,
            'system': True
        }

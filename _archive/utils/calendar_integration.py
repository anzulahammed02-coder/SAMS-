"""
Calendar Integration for Smart Agriculture Assistant
Manage farming events, tasks, and schedules
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import calendar
import json
import os

class CalendarManager:
    """Manage calendar events and schedules"""
    
    def __init__(self, data_file="data/calendar_events.json"):
        self.data_file = data_file
        self.ensure_data_file()
    
    def ensure_data_file(self):
        """Create events data file if doesn't exist"""
        os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
        if not os.path.exists(self.data_file):
            self.save_events([])
    
    def load_events(self):
        """Load all calendar events"""
        try:
            with open(self.data_file, 'r') as f:
                return json.load(f)
        except:
            return []
    
    def save_events(self, events):
        """Save events to file"""
        with open(self.data_file, 'w') as f:
            json.dump(events, f, indent=4)
    
    def add_event(self, title, date, event_type, description="", reminder_days=1):
        """Add a new calendar event"""
        events = self.load_events()
        
        event = {
            'id': len(events) + 1,
            'title': title,
            'date': date if isinstance(date, str) else date.strftime('%Y-%m-%d'),
            'type': event_type,
            'description': description,
            'reminder_days': reminder_days,
            'completed': False,
            'created_at': datetime.now().isoformat()
        }
        
        events.append(event)
        self.save_events(events)
        return event['id']
    
    def get_events_for_date(self, date):
        """Get events for specific date"""
        date_str = date if isinstance(date, str) else date.strftime('%Y-%m-%d')
        events = self.load_events()
        return [e for e in events if e['date'] == date_str]
    
    def get_events_for_month(self, year, month):
        """Get all events for a month"""
        events = self.load_events()
        month_events = []
        
        for event in events:
            event_date = datetime.fromisoformat(event['date'])
            if event_date.year == year and event_date.month == month:
                month_events.append(event)
        
        return month_events
    
    def get_upcoming_events(self, days=7):
        """Get upcoming events"""
        events = self.load_events()
        today = datetime.now().date()
        future_date = today + timedelta(days=days)
        
        upcoming = []
        for event in events:
            event_date = datetime.fromisoformat(event['date']).date()
            if today <= event_date <= future_date and not event.get('completed'):
                upcoming.append(event)
        
        return sorted(upcoming, key=lambda x: x['date'])
    
    def mark_completed(self, event_id):
        """Mark event as completed"""
        events = self.load_events()
        for event in events:
            if event['id'] == event_id:
                event['completed'] = True
                break
        self.save_events(events)
    
    def delete_event(self, event_id):
        """Delete an event"""
        events = self.load_events()
        events = [e for e in events if e['id'] != event_id]
        self.save_events(events)


def show_calendar_view():
    """Display calendar view with events"""
    st.markdown("### 📅 Calendar")
    
    cm = CalendarManager()
    
    # Month/Year selector
    col1, col2, col3 = st.columns([2, 2, 1])
    
    with col1:
        current_year = datetime.now().year
        selected_year = st.selectbox("Year", range(current_year - 1, current_year + 3), 
                                    index=1)
    
    with col2:
        months = ['January', 'February', 'March', 'April', 'May', 'June',
                 'July', 'August', 'September', 'October', 'November', 'December']
        current_month = datetime.now().month
        selected_month = st.selectbox("Month", months, index=current_month - 1)
    
    with col3:
        if st.button("📅 Today", use_container_width=True):
            selected_year = current_year
            selected_month = months[current_month - 1]
    
    month_num = months.index(selected_month) + 1
    
    # Get events for selected month
    month_events = cm.get_events_for_month(selected_year, month_num)
    
    # Create calendar
    cal = calendar.monthcalendar(selected_year, month_num)
    
    # Display calendar grid
    st.markdown(f"#### {selected_month} {selected_year}")
    
    # Weekday headers
    weekdays = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    cols = st.columns(7)
    for idx, day in enumerate(weekdays):
        with cols[idx]:
            st.markdown(f"**{day}**")
    
    # Calendar days
    for week in cal:
        cols = st.columns(7)
        for idx, day in enumerate(week):
            with cols[idx]:
                if day == 0:
                    st.markdown("<div style='height: 80px;'></div>", unsafe_allow_html=True)
                else:
                    # Check if day has events
                    date_str = f"{selected_year}-{month_num:02d}-{day:02d}"
                    day_events = [e for e in month_events if e['date'] == date_str]
                    
                    # Highlight today
                    is_today = (day == datetime.now().day and 
                               month_num == datetime.now().month and 
                               selected_year == datetime.now().year)
                    
                    bg_color = '#667eea' if is_today else '#f0f0f0'
                    text_color = 'white' if is_today else 'black'
                    
                    event_indicator = ""
                    if day_events:
                        event_indicator = f"<div style='font-size: 0.7rem; color: #ef4444;'>●{len(day_events)}</div>"
                    
                    st.markdown(f"""
                    <div style='
                        background: {bg_color};
                        color: {text_color};
                        padding: 0.5rem;
                        border-radius: 5px;
                        text-align: center;
                        min-height: 60px;
                        cursor: pointer;
                    '>
                        <div style='font-weight: bold;'>{day}</div>
                        {event_indicator}
                    </div>
                    """, unsafe_allow_html=True)
    
    # Upcoming events
    st.markdown("---")
    st.markdown("### 📋 Upcoming Events")
    
    upcoming = cm.get_upcoming_events(30)
    
    if upcoming:
        for event in upcoming:
            event_date = datetime.fromisoformat(event['date'])
            days_until = (event_date.date() - datetime.now().date()).days
            
            type_icons = {
                'planting': '🌱',
                'harvest': '🌾',
                'irrigation': '💧',
                'fertilizer': '🧪',
                'pesticide': '🐛',
                'meeting': '👥',
                'other': '📌'
            }
            
            icon = type_icons.get(event['type'], '📌')
            
            col1, col2, col3 = st.columns([3, 2, 1])
            
            with col1:
                st.markdown(f"{icon} **{event['title']}**")
                if event.get('description'):
                    st.caption(event['description'])
            
            with col2:
                st.write(f"📅 {event_date.strftime('%b %d, %Y')}")
                if days_until == 0:
                    st.warning("Today!")
                elif days_until == 1:
                    st.info("Tomorrow")
                else:
                    st.info(f"In {days_until} days")
            
            with col3:
                if st.button("✓", key=f"complete_{event['id']}", use_container_width=True):
                    cm.mark_completed(event['id'])
                    st.rerun()
    else:
        st.info("📭 No upcoming events in the next 30 days")


def show_add_event_form():
    """Form to add new calendar event"""
    st.markdown("### ➕ Add Event")
    
    cm = CalendarManager()
    
    with st.form("add_event_form"):
        title = st.text_input("Event Title*", placeholder="e.g., Plant Rice in North Field")
        
        col1, col2 = st.columns(2)
        
        with col1:
            event_date = st.date_input("Date*", min_value=datetime.now().date())
        
        with col2:
            event_type = st.selectbox("Type", [
                'planting', 'harvest', 'irrigation', 'fertilizer', 
                'pesticide', 'meeting', 'other'
            ])
        
        description = st.text_area("Description", placeholder="Additional details...")
        
        reminder_days = st.slider("Remind me (days before)", 0, 7, 1)
        
        submitted = st.form_submit_button("➕ Add Event", use_container_width=True, type="primary")
        
        if submitted:
            if title:
                event_id = cm.add_event(title, event_date, event_type, description, reminder_days)
                st.success(f"✅ Event added! ID: {event_id}")
                st.balloons()
            else:
                st.error("❌ Please enter event title")


def show_event_list():
    """Display list of all events"""
    st.markdown("### 📋 All Events")
    
    cm = CalendarManager()
    events = cm.load_events()
    
    if not events:
        st.info("📭 No events yet. Add your first event!")
        return
    
    # Filter options
    col1, col2, col3 = st.columns(3)
    
    with col1:
        filter_type = st.selectbox("Filter by Type", 
                                   ['All'] + ['planting', 'harvest', 'irrigation', 
                                             'fertilizer', 'pesticide', 'meeting', 'other'])
    
    with col2:
        filter_status = st.selectbox("Status", ['All', 'Pending', 'Completed'])
    
    with col3:
        sort_by = st.selectbox("Sort by", ['Date (Newest)', 'Date (Oldest)', 'Title'])
    
    # Apply filters
    filtered_events = events
    
    if filter_type != 'All':
        filtered_events = [e for e in filtered_events if e['type'] == filter_type]
    
    if filter_status == 'Pending':
        filtered_events = [e for e in filtered_events if not e.get('completed')]
    elif filter_status == 'Completed':
        filtered_events = [e for e in filtered_events if e.get('completed')]
    
    # Sort
    if sort_by == 'Date (Newest)':
        filtered_events = sorted(filtered_events, key=lambda x: x['date'], reverse=True)
    elif sort_by == 'Date (Oldest)':
        filtered_events = sorted(filtered_events, key=lambda x: x['date'])
    elif sort_by == 'Title':
        filtered_events = sorted(filtered_events, key=lambda x: x['title'])
    
    # Display events
    st.info(f"📊 Showing {len(filtered_events)} events")
    
    for event in filtered_events:
        with st.expander(f"{event['title']} - {event['date']}"):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.write(f"**Type:** {event['type']}")
                st.write(f"**Date:** {event['date']}")
                if event.get('description'):
                    st.write(f"**Description:** {event['description']}")
                st.write(f"**Status:** {'✅ Completed' if event.get('completed') else '⏳ Pending'}")
            
            with col2:
                if not event.get('completed'):
                    if st.button("✓ Complete", key=f"comp_{event['id']}", use_container_width=True):
                        cm.mark_completed(event['id'])
                        st.rerun()
                
                if st.button("🗑️ Delete", key=f"del_{event['id']}", use_container_width=True):
                    cm.delete_event(event['id'])
                    st.rerun()


def export_calendar_to_ics(events):
    """Export events to iCalendar format"""
    ics_content = "BEGIN:VCALENDAR\nVERSION:2.0\nPRODID:-//Smart Agriculture Assistant//EN\n"
    
    for event in events:
        ics_content += f"""BEGIN:VEVENT
DTSTART:{event['date'].replace('-', '')}
SUMMARY:{event['title']}
DESCRIPTION:{event.get('description', '')}
STATUS:{'COMPLETED' if event.get('completed') else 'CONFIRMED'}
END:VEVENT
"""
    
    ics_content += "END:VCALENDAR"
    return ics_content

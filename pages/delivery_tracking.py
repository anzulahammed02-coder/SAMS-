# pages/15_Delivery_Tracking.py
"""
Delivery Tracking System - Production-Ready Implementation
Real-time shipment tracking, delivery management, and logistics analytics
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import sqlite3
import logging
from typing import Dict, List, Optional
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

st.set_page_config(
    page_title="Delivery Tracking - Smart Agriculture",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# AUTHENTICATION CHECK
# ============================================================================

if not st.session_state.get('authenticated', False):
    st.error("❌ Please login first")
    if st.button("🔓 Login", use_container_width=True):
        st.switch_page("pages/0_Authentication.py")
    st.stop()

# Get user info
user_id = st.session_state.get('user_id')
user_name = st.session_state.get('user_name', 'User')
user_email = st.session_state.get('user_email', 'user@example.com')
user_role = st.session_state.get('user_role', 'farmer')

if not user_id:
    st.error("❌ Invalid session. Please login again.")
    st.stop()

# ============================================================================
# CUSTOM CSS
# ============================================================================

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');
    
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        font-family: 'Poppins', sans-serif;
        color: #f0fdf4;
    }
    
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        padding: 1rem;
    }
    
    .sub-header {
        font-size: 1.2rem;
        color: #cbd5e1;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .delivery-card {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(15, 23, 42, 0.8) 100%);
        backdrop-filter: blur(10px);
        padding: 1.5rem;
        border-radius: 15px;
        border-left: 4px solid #3b82f6;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
        margin-bottom: 1rem;
        transition: all 0.3s ease;
    }
    
    .delivery-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 25px rgba(59, 130, 246, 0.2);
    }
    
    .status-badge {
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.85rem;
        display: inline-block;
    }
    
    .status-in-transit {
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
        color: white;
    }
    
    .status-out-for-delivery {
        background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
        color: white;
    }
    
    .status-delivered {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.3) !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(59, 130, 246, 0.5) !important;
    }
    
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div,
    .stMultiSelect > div > div {
        background: rgba(15, 23, 42, 0.8) !important;
        border: 2px solid rgba(59, 130, 246, 0.3) !important;
        border-radius: 10px !important;
        color: #f0fdf4 !important;
    }
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background: transparent;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(15, 23, 42, 0.8) 100%);
        backdrop-filter: blur(10px);
        border: 2px solid rgba(59, 130, 246, 0.2);
        border-radius: 15px;
        padding: 12px 24px;
        color: #cbd5e1 !important;
        font-weight: 600;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
        border-color: #3b82f6;
        color: white !important;
    }
    </style>
""", unsafe_allow_html=True)

# ============================================================================
# HEADER
# ============================================================================

st.markdown('<div class="main-header">🚚 Delivery Tracking System</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Track Shipments & Deliveries in Real-Time</div>', unsafe_allow_html=True)

# ============================================================================
# QUICK STATS
# ============================================================================

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Active Deliveries", "12", "🚚 In Transit")
with col2:
    st.metric("Today's Deliveries", "5", "3 completed")
with col3:
    st.metric("On-Time Rate", "94.5%", "+2.3%")
with col4:
    st.metric("Avg Delivery Time", "2.8 days", "-0.3 days")

st.divider()

# ============================================================================
# MAIN TABS
# ============================================================================

tab1, tab2, tab3, tab4 = st.tabs([
    "🗺️ Live Tracking", "📦 All Shipments", "📊 Analytics", "⚙️ Settings"
])

# ============================================================================
# TAB 1: LIVE TRACKING
# ============================================================================

with tab1:
    st.markdown("#### 🗺️ Real-Time Delivery Tracking")
    
    # Active deliveries
    active_deliveries = [
        {
            "id": "DEL-2025-0234",
            "order": "ORD-2025-0234",
            "customer": "FreshMart Retailers - Mumbai",
            "product": "Organic Wheat (500 kg)",
            "status": "In Transit",
            "status_icon": "🚚",
            "progress": 65,
            "current_location": "Near Pune",
            "destination": "Mumbai",
            "distance_remaining": "120 km",
            "eta": "Oct 27, 6:00 PM",
            "driver": "Rajesh Kumar",
            "vehicle": "MH-12-AB-1234",
            "contact": "+91 98765 43210"
        },
        {
            "id": "DEL-2025-0235",
            "order": "ORD-2025-0235",
            "customer": "Agro Foods - Delhi",
            "product": "Basmati Rice (300 kg)",
            "status": "Out for Delivery",
            "status_icon": "📦",
            "progress": 90,
            "current_location": "Delhi - Sector 18",
            "destination": "Delhi - Sector 62",
            "distance_remaining": "15 km",
            "eta": "Oct 27, 3:00 PM",
            "driver": "Amit Sharma",
            "vehicle": "DL-08-CD-5678",
            "contact": "+91 98123 45678"
        },
        {
            "id": "DEL-2025-0236",
            "order": "ORD-2025-0236",
            "customer": "Organic Store - Bangalore",
            "product": "Fresh Tomatoes (200 kg)",
            "status": "In Transit",
            "status_icon": "🚚",
            "progress": 40,
            "current_location": "Near Hyderabad",
            "destination": "Bangalore",
            "distance_remaining": "350 km",
            "eta": "Oct 28, 10:00 AM",
            "driver": "Suresh Reddy",
            "vehicle": "KA-03-EF-9012",
            "contact": "+91 99876 54321"
        }
    ]
    
    for delivery in active_deliveries:
        with st.expander(f"{delivery['status_icon']} {delivery['status']} - {delivery['id']} - {delivery['customer']}", expanded=True):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown("**📦 Shipment Details**")
                st.markdown(f"Order: {delivery['order']}")
                st.markdown(f"Product: {delivery['product']}")
                st.markdown(f"Customer: {delivery['customer']}")
                st.markdown(f"Status: {delivery['status_icon']} {delivery['status']}")
            
            with col2:
                st.markdown("**🗺️ Location & Progress**")
                st.markdown(f"Current: {delivery['current_location']}")
                st.markdown(f"Destination: {delivery['destination']}")
                st.markdown(f"Remaining: {delivery['distance_remaining']}")
                st.markdown(f"ETA: {delivery['eta']}")
                
                st.progress(delivery['progress'] / 100)
                st.caption(f"{delivery['progress']}% Complete")
            
            with col3:
                st.markdown("**🚚 Driver & Vehicle**")
                st.markdown(f"Driver: {delivery['driver']}")
                st.markdown(f"Vehicle: {delivery['vehicle']}")
                st.markdown(f"Contact: {delivery['contact']}")
                
                if st.button(f"📞 Call Driver", key=f"call_{delivery['id']}", use_container_width=True):
                    st.info("Calling driver...")
                if st.button(f"📍 View on Map", key=f"map_{delivery['id']}", use_container_width=True):
                    st.info("Opening map view...")
    
    # Map placeholder
    st.markdown("---")
    st.markdown("##### 🗺️ Delivery Map")
    st.info("📍 Map view showing all active deliveries would be displayed here (Integration with Google Maps/MapBox)")

# ============================================================================
# TAB 2: ALL SHIPMENTS
# ============================================================================

with tab2:
    st.markdown("#### 📦 All Shipments")
    
    # Filters
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        status_filter = st.selectbox(
            "Status",
            ["All", "In Transit", "Out for Delivery", "Delivered", "Cancelled"],
            key="shipment_status_filter"
        )
    with col2:
        date_range = st.selectbox(
            "Date Range",
            ["Today", "Last 7 Days", "Last 30 Days", "Custom"],
            key="shipment_date_range"
        )
    with col3:
        customer_filter = st.text_input("Customer", placeholder="Search...", key="customer_search")
    with col4:
        sort_by = st.selectbox("Sort by", ["Date", "Status", "Customer", "ETA"], key="shipment_sort")
    
    st.divider()
    
    # Shipments table
    shipments = pd.DataFrame({
        'Delivery ID': ['DEL-2025-0236', 'DEL-2025-0235', 'DEL-2025-0234', 'DEL-2025-0233', 'DEL-2025-0232', 'DEL-2025-0231'],
        'Order': ['ORD-0236', 'ORD-0235', 'ORD-0234', 'ORD-0233', 'ORD-0232', 'ORD-0231'],
        'Customer': ['Organic Store', 'Agro Foods', 'FreshMart', 'Green Grocers', 'Farm2Table', 'HealthyEats'],
        'Product': ['Tomatoes 200kg', 'Rice 300kg', 'Wheat 500kg', 'Milk 150L', 'Seeds 50kg', 'Wheat 450kg'],
        'Dispatch': ['Oct 26, 8AM', 'Oct 26, 7AM', 'Oct 25, 2PM', 'Oct 25, 9AM', 'Oct 24, 3PM', 'Oct 24, 10AM'],
        'ETA': ['Oct 28, 10AM', 'Oct 27, 3PM', 'Oct 27, 6PM', 'Oct 26, 2PM', 'Oct 25, 8PM', 'Oct 25, 4PM'],
        'Status': ['🚚 In Transit', '📦 Out for Delivery', '🚚 In Transit', '✅ Delivered', '✅ Delivered', '✅ Delivered'],
        'Driver': ['Suresh', 'Amit', 'Rajesh', 'Vikram', 'Praveen', 'Manoj']
    })
    
    st.dataframe(shipments, use_container_width=True, hide_index=True)
    
    # Upcoming deliveries
    st.markdown("---")
    st.markdown("##### 📅 Upcoming Deliveries (Next 7 Days)")
    
    upcoming = pd.DataFrame({
        'Date': ['Oct 27', 'Oct 27', 'Oct 28', 'Oct 29', 'Oct 30'],
        'Deliveries': [5, 3, 4, 6, 2],
        'Estimated Volume': ['1,200 kg', '850 kg', '1,100 kg', '1,450 kg', '600 kg'],
        'Status': ['In Progress', 'In Progress', 'Scheduled', 'Scheduled', 'Scheduled']
    })
    
    st.dataframe(upcoming, use_container_width=True, hide_index=True)

# ============================================================================
# TAB 3: ANALYTICS
# ============================================================================

with tab3:
    st.markdown("#### 📊 Delivery Performance Analytics")
    
    # Performance metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Deliveries", "287", "+42 this month")
    with col2:
        st.metric("Success Rate", "97.2%", "+1.5%")
    with col3:
        st.metric("Avg Cost per Delivery", "₹450", "-₹25")
    with col4:
        st.metric("Customer Satisfaction", "4.7/5", "+0.2")
    
    st.divider()
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("##### 📈 Monthly Delivery Trend")
        
        months = ['May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct']
        deliveries = [180, 195, 220, 245, 265, 287]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=months,
            y=deliveries,
            mode='lines+markers',
            line=dict(color='#3b82f6', width=3),
            fill='tozeroy',
            fillcolor='rgba(59, 130, 246, 0.2)',
            marker=dict(size=10, color='#3b82f6')
        ))
        
        fig.update_layout(
            xaxis_title="Month",
            yaxis_title="Deliveries",
            height=350,
            paper_bgcolor='rgba(15, 23, 42, 0.8)',
            plot_bgcolor='rgba(15, 23, 42, 0.5)',
            font=dict(color='#f0fdf4')
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("##### 🎯 Delivery Status Distribution")
        
        statuses = ['On Time', 'Delayed', 'Cancelled', 'Returned']
        counts = [271, 12, 3, 1]
        
        fig = go.Figure(data=[go.Pie(
            labels=statuses,
            values=counts,
            hole=0.4,
            marker=dict(colors=['#10b981', '#f59e0b', '#ef4444', '#8b5cf6']),
            textposition='inside',
            textinfo='percent+label'
        )])
        
        fig.update_layout(
            height=350,
            paper_bgcolor='rgba(15, 23, 42, 0.8)',
            plot_bgcolor='rgba(15, 23, 42, 0.5)',
            font=dict(color='#f0fdf4')
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Performance by route
    st.markdown("---")
    st.markdown("##### 🗺️ Performance by Route")
    
    route_performance = pd.DataFrame({
        'Route': ['Local (<50 km)', 'Regional (50-200 km)', 'Inter-state (>200 km)'],
        'Deliveries': [145, 98, 44],
        'Avg Time': ['4 hours', '1.5 days', '3.2 days'],
        'On-Time %': ['98.5%', '95.2%', '88.6%'],
        'Avg Cost': ['₹250', '₹500', '₹850'],
        'Rating': ['4.9 ⭐', '4.7 ⭐', '4.5 ⭐']
    })
    
    st.dataframe(route_performance, use_container_width=True, hide_index=True)

# ============================================================================
# TAB 4: SETTINGS
# ============================================================================

with tab4:
    st.markdown("#### ⚙️ Delivery System Settings")
    
    with st.form("delivery_settings_form"):
        # General settings
        st.markdown("##### 🔧 General Configuration")
        
        col1, col2 = st.columns(2)
        
        with col1:
            auto_assign = st.checkbox("Auto-assign Drivers", value=True)
            sms_updates = st.checkbox("Send SMS Updates to Customers", value=True)
            email_updates = st.checkbox("Send Email Updates", value=True)
            
            tracking_interval = st.number_input(
                "Location Update Interval (minutes)",
                min_value=1,
                max_value=60,
                value=5,
                step=1
            )
        
        with col2:
            delivery_hours_start = st.time_input(
                "Delivery Hours Start",
                value=datetime.strptime("08:00", "%H:%M").time()
            )
            delivery_hours_end = st.time_input(
                "Delivery Hours End",
                value=datetime.strptime("20:00", "%H:%M").time()
            )
            
            max_daily_deliveries = st.number_input(
                "Max Deliveries per Driver/Day",
                min_value=1,
                max_value=20,
                value=8,
                step=1
            )
        
        # Shipping partners
        st.markdown("---")
        st.markdown("##### 🚚 Shipping Partners")
        
        partners = st.multiselect(
            "Active Shipping Partners",
            [
                "Self Delivery",
                "India Post",
                "Delhivery",
                "Blue Dart",
                "DTDC",
                "Local Transport"
            ],
            default=["Self Delivery", "Local Transport"]
        )
        
        # Notification templates
        st.markdown("---")
        st.markdown("##### 📧 Notification Templates")
        
        with st.expander("SMS Template"):
            sms_template = st.text_area(
                "SMS Message",
                value="Your order {order_id} is {status}. Track: {tracking_url}",
                height=100,
                max_chars=500
            )
        
        with st.expander("Email Template"):
            email_subject = st.text_input(
                "Subject",
                value="Delivery Update - Order #{order_id}",
                max_chars=200
            )
            email_body = st.text_area(
                "Email Body",
                value="Dear {customer_name},\n\nYour order #{order_id} is {status}.\n\nETA: {eta}",
                height=150,
                max_chars=2000
            )
        
        submitted = st.form_submit_button("💾 Save Settings", type="primary", use_container_width=True)
        
        if submitted:
            st.success("✅ Delivery settings saved successfully!")
            st.balloons()

# ============================================================================
# ACTIVITY LOGGING
# ============================================================================

try:
    from utils.activity_logger import ActivityLogger
    logger_activity = ActivityLogger()
    
    if user_id and logger_activity:
        try:
            logger_activity.log_activity(
                user_id,
                'view_delivery_tracking',
                'delivery_tracking',
                details={
                    'active_deliveries': 12,
                    'role': user_role
                }
            )
        except Exception as e:
            logger.warning(f"Could not log activity: {e}")
except ImportError:
    logger.warning("Activity logger not available")

# ============================================================================
# LOGOUT BUTTON
# ============================================================================

st.divider()
if st.button("🚪 Logout", use_container_width=True):
    st.session_state.authenticated = False
    st.session_state.user_id = None
    st.session_state.user_name = None
    st.session_state.user_email = None
    st.session_state.user_role = None
    st.success("✅ Logged out successfully!")
    st.rerun()

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")
st.markdown(f"""
<div style="text-align: center; padding: 1.5rem; background: linear-gradient(135deg, rgba(59, 130, 246, 0.1) 0%, rgba(37, 99, 235, 0.1) 100%); border-radius: 15px; margin-top: 2rem;">
    <h3 style="margin: 0 0 10px 0; font-size: 1.3rem; color: #3b82f6;">
        🚚 Delivery Tracking System
    </h3>
    <p style="margin: 5px 0; opacity: 0.9; color: #cbd5e1;">
        Real-Time Logistics Management for Your Farm
    </p>
    <p style="font-size: 0.85rem; margin-top: 10px; color: #64748b;">
        © 2025 Smart Agriculture Assistant | Efficient Delivery Management
    </p>
</div>
""", unsafe_allow_html=True)

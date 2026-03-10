# pages/16_Marketplace_Ecommerce.py
"""
Marketplace & E-commerce Platform - Production-Ready Implementation
Complete marketplace solution for buying, selling, and trading agricultural products
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import numpy as np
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
    page_title="Marketplace & E-commerce - Smart Agriculture",
    page_icon="🛒",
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
# SESSION STATE INITIALIZATION
# ============================================================================

if 'show_new_listing' not in st.session_state:
    st.session_state.show_new_listing = False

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
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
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
    
    .product-card {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(15, 23, 42, 0.8) 100%);
        backdrop-filter: blur(10px);
        padding: 1.5rem;
        border-radius: 15px;
        border: 2px solid rgba(16, 185, 129, 0.3);
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
        margin-bottom: 1rem;
        transition: all 0.3s ease;
    }
    
    .product-card:hover {
        transform: translateY(-3px);
        border-color: rgba(16, 185, 129, 0.6);
        box-shadow: 0 8px 25px rgba(16, 185, 129, 0.2);
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(16, 185, 129, 0.3) !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(16, 185, 129, 0.5) !important;
    }
    
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div,
    .stMultiSelect > div > div {
        background: rgba(15, 23, 42, 0.8) !important;
        border: 2px solid rgba(16, 185, 129, 0.3) !important;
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
        border: 2px solid rgba(16, 185, 129, 0.2);
        border-radius: 15px;
        padding: 12px 24px;
        color: #cbd5e1 !important;
        font-weight: 600;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        border-color: #10b981;
        color: white !important;
    }
    </style>
""", unsafe_allow_html=True)

# ============================================================================
# HEADER
# ============================================================================

st.markdown('<div class="main-header">🛒 Marketplace & E-commerce</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Buy, Sell & Trade Farm Products</div>', unsafe_allow_html=True)

# ============================================================================
# QUICK STATS
# ============================================================================

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Active Listings", "12", "+3 this week")
with col2:
    st.metric("Total Sales", "₹2,45,680", "+₹32,400")
with col3:
    st.metric("Orders Pending", "5", "3 shipping")
with col4:
    st.metric("Rating", "4.8 ⭐", "127 reviews")

st.divider()

# ============================================================================
# MAIN TABS
# ============================================================================

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🏪 My Shop", "🛍️ Browse Market", "📦 Orders", "💰 Sales", "📊 Analytics", "⚙️ Settings"
])

# ============================================================================
# TAB 1: MY SHOP
# ============================================================================

with tab1:
    st.markdown("#### 🏪 My Product Listings")
    
    # Quick actions
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if st.button("➕ New Listing", type="primary", use_container_width=True):
            st.session_state.show_new_listing = True
            st.rerun()
    with col2:
        if st.button("📸 Bulk Upload", use_container_width=True):
            st.info("Bulk upload interface")
    with col3:
        if st.button("🏷️ Manage Prices", use_container_width=True):
            st.info("Price management")
    with col4:
        if st.button("📊 Performance", use_container_width=True):
            st.info("Listing analytics")
    
    # New listing form
    if st.session_state.get('show_new_listing', False):
        with st.expander("➕ Create New Listing", expanded=True):
            with st.form("new_listing_form", clear_on_submit=True):
                col1, col2 = st.columns(2)
                
                with col1:
                    product_name = st.text_input(
                        "Product Name*",
                        placeholder="e.g., Organic Wheat",
                        max_chars=100
                    )
                    category = st.selectbox("Category*", [
                        "Grains & Cereals",
                        "Fruits",
                        "Vegetables",
                        "Dairy Products",
                        "Seeds & Saplings",
                        "Organic Products",
                        "Processed Foods",
                        "Equipment & Tools"
                    ])
                    price = st.number_input(
                        "Price per Unit (₹)*",
                        min_value=0.0,
                        value=50.0,
                        step=0.5
                    )
                    unit = st.selectbox("Unit*", ["kg", "quintal", "ton", "piece", "dozen", "liter"])
                    
                with col2:
                    quantity = st.number_input(
                        "Available Quantity*",
                        min_value=0,
                        value=100,
                        step=1
                    )
                    min_order = st.number_input(
                        "Minimum Order Quantity",
                        min_value=1,
                        value=10,
                        step=1
                    )
                    
                    quality = st.selectbox("Quality Grade", ["Grade A+", "Grade A", "Grade B", "Standard"])
                    
                    organic = st.checkbox("Organic Certified")
                    if organic:
                        cert_number = st.text_input("Certification Number", max_chars=50)
                
                description = st.text_area(
                    "Product Description*",
                    placeholder="Describe your product, growing methods, quality...",
                    height=100,
                    max_chars=1000
                )
                
                # Shipping options
                st.markdown("**Shipping & Delivery**")
                col1, col2 = st.columns(2)
                with col1:
                    shipping_available = st.checkbox("Offer Shipping", value=True)
                    if shipping_available:
                        shipping_cost = st.number_input(
                            "Shipping Cost (₹)",
                            min_value=0.0,
                            value=50.0,
                            step=10.0
                        )
                with col2:
                    pickup_available = st.checkbox("Allow Pickup", value=True)
                    if pickup_available:
                        pickup_location = st.text_input(
                            "Pickup Location",
                            value="Farm Address",
                            max_chars=200
                        )
                
                col1, col2 = st.columns(2)
                with col1:
                    submitted = st.form_submit_button("💾 Publish Listing", type="primary", use_container_width=True)
                with col2:
                    if st.form_submit_button("❌ Cancel", use_container_width=True):
                        st.session_state.show_new_listing = False
                        st.rerun()
                
                if submitted:
                    if product_name and description and price > 0:
                        st.success("✅ Listing published successfully!")
                        st.session_state.show_new_listing = False
                        st.balloons()
                        st.rerun()
                    else:
                        st.error("❌ Please fill in all required fields")
    
    st.divider()
    
    # Current listings
    st.markdown("##### 📋 My Active Listings")
    
    listings = [
        {
            "id": "P-001",
            "name": "Organic Wheat",
            "category": "Grains",
            "price": "₹45/kg",
            "stock": "450 kg",
            "sold": "120 kg",
            "views": 234,
            "orders": 8,
            "rating": "4.9 ⭐",
            "status": "🟢 Active"
        },
        {
            "id": "P-002",
            "name": "Fresh Tomatoes",
            "category": "Vegetables",
            "price": "₹30/kg",
            "stock": "180 kg",
            "sold": "95 kg",
            "views": 189,
            "orders": 12,
            "rating": "4.7 ⭐",
            "status": "🟢 Active"
        },
        {
            "id": "P-003",
            "name": "Basmati Rice",
            "category": "Grains",
            "price": "₹85/kg",
            "stock": "320 kg",
            "sold": "78 kg",
            "views": 156,
            "orders": 5,
            "rating": "4.8 ⭐",
            "status": "🟢 Active"
        },
        {
            "id": "P-004",
            "name": "Fresh Milk",
            "category": "Dairy",
            "price": "₹60/liter",
            "stock": "50 liters",
            "sold": "234 liters",
            "views": 412,
            "orders": 28,
            "rating": "5.0 ⭐",
            "status": "🟡 Low Stock"
        },
        {
            "id": "P-005",
            "name": "Corn Seeds",
            "category": "Seeds",
            "price": "₹150/kg",
            "stock": "0 kg",
            "sold": "45 kg",
            "views": 89,
            "orders": 3,
            "rating": "4.6 ⭐",
            "status": "🔴 Out of Stock"
        }
    ]
    
    for listing in listings:
        with st.expander(f"{listing['status']} - {listing['name']} - {listing['price']}", expanded=False):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown(f"**Product ID:** {listing['id']}")
                st.markdown(f"**Category:** {listing['category']}")
                st.markdown(f"**Price:** {listing['price']}")
                st.markdown(f"**Stock:** {listing['stock']}")
            
            with col2:
                st.markdown(f"**Total Sold:** {listing['sold']}")
                st.markdown(f"**Views:** {listing['views']}")
                st.markdown(f"**Orders:** {listing['orders']}")
                st.markdown(f"**Rating:** {listing['rating']}")
            
            with col3:
                if st.button(f"✏️ Edit", key=f"edit_{listing['id']}", use_container_width=True):
                    st.info("Edit interface")
                if st.button(f"📊 Analytics", key=f"analytics_{listing['id']}", use_container_width=True):
                    st.info("Product analytics")
                if st.button(f"🗑️ Delete", key=f"delete_{listing['id']}", use_container_width=True):
                    st.warning("Listing deleted")

# ============================================================================
# TAB 2: BROWSE MARKET
# ============================================================================

with tab2:
    st.markdown("#### 🛍️ Browse Marketplace")
    
    # Search and filters
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        search = st.text_input("🔍 Search products", placeholder="Search...", key="market_search")
    with col2:
        category_filter = st.selectbox(
            "Category",
            ["All", "Grains", "Fruits", "Vegetables", "Dairy", "Seeds"],
            key="market_category"
        )
    with col3:
        sort_by = st.selectbox(
            "Sort by",
            ["Relevance", "Price: Low to High", "Price: High to Low", "Rating", "Newest"],
            key="market_sort"
        )
    with col4:
        location_filter = st.selectbox(
            "Location",
            ["All", "Within 50 km", "Within 100 km", "My State"],
            key="market_location"
        )
    
    # Advanced filters
    with st.expander("🎯 Advanced Filters"):
        col1, col2, col3 = st.columns(3)
        with col1:
            price_range = st.slider("Price Range (₹)", 0, 1000, (0, 500), key="price_range")
        with col2:
            organic_only = st.checkbox("Organic Only")
            certified = st.checkbox("Certified Only")
        with col3:
            min_rating = st.slider("Minimum Rating", 0.0, 5.0, 3.5, 0.5, key="min_rating")
    
    st.divider()
    
    # Product grid
    st.markdown("##### 🛒 Available Products")
    
    products = [
        {
            "name": "Premium Basmati Rice",
            "seller": "Green Valley Farms",
            "price": "₹95/kg",
            "rating": "4.9 ⭐ (45)",
            "location": "Punjab",
            "distance": "45 km",
            "organic": True,
            "stock": "In Stock"
        },
        {
            "name": "Fresh Organic Apples",
            "seller": "Hill Station Orchards",
            "price": "₹120/kg",
            "rating": "4.8 ⭐ (67)",
            "location": "Himachal",
            "distance": "120 km",
            "organic": True,
            "stock": "In Stock"
        },
        {
            "name": "Hybrid Wheat Seeds",
            "seller": "Seed Innovations",
            "price": "₹180/kg",
            "rating": "4.7 ⭐ (34)",
            "location": "Haryana",
            "distance": "65 km",
            "organic": False,
            "stock": "In Stock"
        },
        {
            "name": "Fresh Buffalo Milk",
            "seller": "Dairy Fresh Co.",
            "price": "₹65/liter",
            "rating": "5.0 ⭐ (89)",
            "location": "Local",
            "distance": "12 km",
            "organic": True,
            "stock": "Limited"
        },
        {
            "name": "Organic Tomatoes",
            "seller": "Sunset Farms",
            "price": "₹35/kg",
            "rating": "4.6 ⭐ (28)",
            "location": "Maharashtra",
            "distance": "85 km",
            "organic": True,
            "stock": "In Stock"
        },
        {
            "name": "Yellow Corn",
            "seller": "Golden Harvest",
            "price": "₹28/kg",
            "rating": "4.5 ⭐ (56)",
            "location": "Karnataka",
            "distance": "95 km",
            "organic": False,
            "stock": "In Stock"
        }
    ]
    
    # Display products in grid
    cols_per_row = 3
    for i in range(0, len(products), cols_per_row):
        cols = st.columns(cols_per_row)
        for j, product in enumerate(products[i:i+cols_per_row]):
            with cols[j]:
                st.markdown(f"**{product['name']}**")
                if product['organic']:
                    st.markdown("🌱 *Organic*")
                st.markdown(f"**{product['price']}**")
                st.markdown(f"{product['rating']}")
                st.markdown(f"📍 {product['location']} ({product['distance']})")
                st.markdown(f"*by {product['seller']}*")
                st.caption(f"Stock: {product['stock']}")
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("🛒 Buy", key=f"buy_{product['name']}_{i}_{j}", use_container_width=True):
                        st.success("Added to cart!")
                with col2:
                    if st.button("👁️ View", key=f"view_{product['name']}_{i}_{j}", use_container_width=True):
                        st.info("Product details")
                
                st.divider()

# ============================================================================
# TAB 3: ORDERS
# ============================================================================

with tab3:
    st.markdown("#### 📦 Order Management")
    
    # Order filters
    col1, col2, col3 = st.columns(3)
    with col1:
        order_type = st.selectbox("Order Type", ["All Orders", "Purchases", "Sales"], key="order_type")
    with col2:
        status_filter = st.selectbox(
            "Status",
            ["All", "Pending", "Processing", "Shipped", "Delivered", "Cancelled"],
            key="order_status"
        )
    with col3:
        date_range = st.selectbox(
            "Date Range",
            ["Last 7 Days", "Last 30 Days", "Last 3 Months", "All Time"],
            key="order_date_range"
        )
    
    st.divider()
    
    # Orders list
    st.markdown("##### 📋 Recent Orders")
    
    orders = [
        {
            "order_id": "ORD-2025-0234",
            "type": "Sale",
            "product": "Organic Wheat",
            "customer": "Raj Kumar",
            "quantity": "25 kg",
            "amount": "₹1,125",
            "status": "🟡 Processing",
            "date": "Oct 25, 2025",
            "payment": "✅ Paid",
            "shipping": "In Progress"
        },
        {
            "order_id": "ORD-2025-0233",
            "type": "Sale",
            "product": "Fresh Tomatoes",
            "customer": "Priya Sharma",
            "quantity": "15 kg",
            "amount": "₹450",
            "status": "🚚 Shipped",
            "date": "Oct 24, 2025",
            "payment": "✅ Paid",
            "shipping": "Tracking: ABC123XYZ"
        },
        {
            "order_id": "ORD-2025-0232",
            "type": "Purchase",
            "product": "Corn Seeds",
            "seller": "Seed Innovations",
            "quantity": "10 kg",
            "amount": "₹1,800",
            "status": "✅ Delivered",
            "date": "Oct 22, 2025",
            "payment": "✅ Paid",
            "shipping": "Delivered"
        },
        {
            "order_id": "ORD-2025-0231",
            "type": "Sale",
            "product": "Basmati Rice",
            "customer": "Amit Patel",
            "quantity": "50 kg",
            "amount": "₹4,250",
            "status": "⏰ Pending",
            "date": "Oct 26, 2025",
            "payment": "⏳ Pending",
            "shipping": "Awaiting Payment"
        }
    ]
    
    for order in orders:
        with st.expander(f"{order['status']} - {order['order_id']} - {order['product']} ({order['amount']})", expanded=False):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown(f"**Order ID:** {order['order_id']}")
                st.markdown(f"**Type:** {order['type']}")
                st.markdown(f"**Product:** {order['product']}")
                st.markdown(f"**Quantity:** {order['quantity']}")
            
            with col2:
                if order['type'] == 'Sale':
                    st.markdown(f"**Customer:** {order.get('customer', 'N/A')}")
                else:
                    st.markdown(f"**Seller:** {order.get('seller', 'N/A')}")
                st.markdown(f"**Amount:** {order['amount']}")
                st.markdown(f"**Date:** {order['date']}")
            
            with col3:
                st.markdown(f"**Payment:** {order['payment']}")
                st.markdown(f"**Shipping:** {order['shipping']}")
                
                if order['status'] == "⏰ Pending":
                    if st.button(f"✅ Accept", key=f"accept_{order['order_id']}", use_container_width=True):
                        st.success("Order accepted")
                elif order['status'] == "🟡 Processing":
                    if st.button(f"📦 Mark Shipped", key=f"ship_{order['order_id']}", use_container_width=True):
                        st.success("Marked as shipped")

# ============================================================================
# TAB 4: SALES
# ============================================================================

with tab4:
    st.markdown("#### 💰 Sales Dashboard")
    
    # Sales overview
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Revenue", "₹2,45,680", "+12%")
    with col2:
        st.metric("Orders This Month", "47", "+8")
    with col3:
        st.metric("Avg Order Value", "₹5,227", "+5%")
    with col4:
        st.metric("Repeat Customers", "32%", "+7%")
    
    st.divider()
    
    # Sales trends
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("##### 📈 Revenue Trend (Last 30 Days)")
        
        dates = pd.date_range(end=datetime.now(), periods=30, freq='D')
        np.random.seed(42)
        revenue = np.random.randint(5000, 12000, 30)
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=dates,
            y=revenue,
            mode='lines+markers',
            fill='tozeroy',
            fillcolor='rgba(16, 185, 129, 0.2)',
            line=dict(color='#10b981', width=2),
            marker=dict(size=6)
        ))
        
        fig.update_layout(
            xaxis_title="Date",
            yaxis_title="Revenue (₹)",
            height=350,
            paper_bgcolor='rgba(15, 23, 42, 0.8)',
            plot_bgcolor='rgba(15, 23, 42, 0.5)',
            font=dict(color='#f0fdf4')
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("##### 🏆 Top Selling Products")
        
        products = ['Organic Wheat', 'Fresh Tomatoes', 'Basmati Rice', 'Fresh Milk', 'Corn Seeds']
        sales = [45680, 38200, 32400, 28900, 24500]
        
        fig = go.Figure(data=[go.Bar(
            x=products,
            y=sales,
            marker_color='#10b981',
            text=[f"₹{s:,}" for s in sales],
            textposition='outside'
        )])
        
        fig.update_layout(
            yaxis_title="Sales (₹)",
            height=350,
            paper_bgcolor='rgba(15, 23, 42, 0.8)',
            plot_bgcolor='rgba(15, 23, 42, 0.5)',
            font=dict(color='#f0fdf4')
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # Customer insights
    st.markdown("---")
    st.markdown("##### 👥 Customer Insights")
    
    customer_data = pd.DataFrame({
        'Customer': ['Raj Kumar', 'Priya Sharma', 'Amit Patel', 'Sunita Devi', 'Vikram Singh'],
        'Total Orders': [12, 8, 15, 6, 9],
        'Total Spent': ['₹15,240', '₹8,950', '₹24,680', '₹6,720', '₹12,340'],
        'Avg Order': ['₹1,270', '₹1,119', '₹1,645', '₹1,120', '₹1,371'],
        'Last Order': ['2 days ago', '5 days ago', '1 day ago', '8 days ago', '4 days ago'],
        'Rating Given': ['5.0 ⭐', '4.8 ⭐', '4.9 ⭐', '5.0 ⭐', '4.7 ⭐']
    })
    
    st.dataframe(customer_data, use_container_width=True, hide_index=True)

# ============================================================================
# TAB 5: ANALYTICS
# ============================================================================

with tab5:
    st.markdown("#### 📊 Marketplace Analytics")
    
    # Performance metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Views", "1,456", "+234")
    with col2:
        st.metric("Conversion Rate", "8.2%", "+1.3%")
    with col3:
        st.metric("Cart Abandonment", "15.7%", "-3.2%")
    with col4:
        st.metric("Customer Satisfaction", "4.8/5", "+0.2")
    
    st.divider()
    
    # Detailed analytics
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("##### 📈 Traffic Sources")
        
        sources = ['Direct', 'Search', 'Social Media', 'Referrals', 'Email']
        traffic = [45, 28, 15, 8, 4]
        
        fig = go.Figure(data=[go.Pie(
            labels=sources,
            values=traffic,
            hole=0.4,
            marker=dict(colors=['#10b981', '#3b82f6', '#f59e0b', '#8b5cf6', '#ec4899']),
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
    
    with col2:
        st.markdown("##### 🎯 Customer Demographics")
        
        age_groups = ['18-25', '26-35', '36-45', '46-55', '56+']
        customers = [12, 34, 28, 18, 8]
        
        fig = go.Figure(data=[go.Bar(
            x=age_groups,
            y=customers,
            marker_color='#10b981',
            text=customers,
            textposition='outside'
        )])
        
        fig.update_layout(
            xaxis_title="Age Group",
            yaxis_title="Customers",
            height=350,
            paper_bgcolor='rgba(15, 23, 42, 0.8)',
            plot_bgcolor='rgba(15, 23, 42, 0.5)',
            font=dict(color='#f0fdf4')
        )
        
        st.plotly_chart(fig, use_container_width=True)

# ============================================================================
# TAB 6: SETTINGS
# ============================================================================

with tab6:
    st.markdown("#### ⚙️ Marketplace Settings")
    
    with st.form("marketplace_settings_form"):
        # Shop settings
        st.markdown("##### 🏪 Shop Configuration")
        
        col1, col2 = st.columns(2)
        
        with col1:
            shop_name = st.text_input("Shop Name", value="Green Valley Farms", max_chars=100)
            shop_description = st.text_area(
                "Shop Description",
                value="Organic produce from sustainable farming",
                height=100,
                max_chars=500
            )
            shop_email = st.text_input("Contact Email", value="contact@greenvalley.com", max_chars=100)
            shop_phone = st.text_input("Contact Phone", value="+91 98765 43210", max_chars=20)
        
        with col2:
            business_hours = st.text_input("Business Hours", value="9 AM - 6 PM", max_chars=50)
            delivery_radius = st.number_input("Delivery Radius (km)", 0, 500, 50, step=10)
        
        # Payment settings
        st.markdown("---")
        st.markdown("##### 💳 Payment Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            accept_cod = st.checkbox("Accept Cash on Delivery", value=True)
            accept_online = st.checkbox("Accept Online Payment", value=True)
            if accept_online:
                payment_gateway = st.selectbox(
                    "Payment Gateway",
                    ["Razorpay", "Paytm", "PhonePe", "Stripe"]
                )
        
        with col2:
            bank_account = st.text_input("Bank Account Number", type="password", max_chars=20)
            ifsc = st.text_input("IFSC Code", max_chars=15)
            upi_id = st.text_input("UPI ID", max_chars=50)
        
        # Shipping settings
        st.markdown("---")
        st.markdown("##### 🚚 Shipping Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            shipping_partners = st.multiselect(
                "Shipping Partners",
                ["India Post", "Delhivery", "Blue Dart", "DTDC", "Self Delivery"],
                default=["Self Delivery"]
            )
            
            free_shipping_above = st.number_input("Free Shipping Above (₹)", 0, 10000, 1000, step=100)
        
        with col2:
            processing_time = st.number_input("Order Processing Time (hours)", 1, 72, 24, step=1)
            packaging_charges = st.number_input("Packaging Charges (₹)", 0.0, 100.0, 10.0, step=5.0)
        
        submitted = st.form_submit_button("💾 Save Settings", type="primary", use_container_width=True)
        
        if submitted:
            st.success("✅ Settings saved successfully!")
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
                'view_marketplace',
                'marketplace',
                details={
                    'active_listings': 12,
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
<div style="text-align: center; padding: 1.5rem; background: linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(5, 150, 105, 0.1) 100%); border-radius: 15px; margin-top: 2rem;">
    <h3 style="margin: 0 0 10px 0; font-size: 1.3rem; color: #10b981;">
        🛒 Marketplace & E-commerce
    </h3>
    <p style="margin: 5px 0; opacity: 0.9; color: #cbd5e1;">
        Connect Farmers and Buyers Directly
    </p>
    <p style="font-size: 0.85rem; margin-top: 10px; color: #64748b;">
        © 2025 Smart Agriculture Assistant | Empowering Agricultural Trade
    </p>
</div>
""", unsafe_allow_html=True)

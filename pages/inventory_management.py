import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta

st.set_page_config(
    page_title="Inventory Management",
    page_icon="📦",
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
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        color: #f0fdf4 !important;
        font-weight: 600 !important;
        background-color: rgba(34, 197, 94, 0.1) !important;
        border: 2px solid rgba(34, 197, 94, 0.3) !important;
        border-radius: 8px !important;
        padding: 12px 20px !important;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: rgba(34, 197, 94, 0.3) !important;
        border: 2px solid #22c55e !important;
        color: #86efac !important;
    }
    
    .metric-card {
        background: linear-gradient(135deg, rgba(34, 197, 94, 0.15) 0%, rgba(6, 182, 212, 0.15) 100%);
        padding: 20px;
        border-radius: 12px;
        border: 2px solid rgba(34, 197, 94, 0.3);
    }
    
    .inventory-item {
        background: rgba(30, 41, 59, 0.6);
        padding: 15px;
        border-radius: 10px;
        border-left: 4px solid #22c55e;
        margin-bottom: 10px;
    }
    
    .status-in {
        color: #10b981;
        font-weight: 600;
    }
    
    .status-low {
        color: #f59e0b;
        font-weight: 600;
    }
    
    .status-out {
        color: #ef4444;
        font-weight: 600;
    }
    
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div > select {
        background: rgba(30, 41, 59, 0.8) !important;
        color: #f0fdf4 !important;
        border: 2px solid rgba(34, 197, 94, 0.3) !important;
        border-radius: 8px !important;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 20px rgba(34, 197, 94, 0.4) !important;
    }
</style>
""", unsafe_allow_html=True)

def show_inventory():
    st.markdown("""
    <div style="background: linear-gradient(135deg, rgba(34, 197, 94, 0.15) 0%, rgba(6, 182, 212, 0.15) 100%); 
                padding: 30px; border-radius: 15px; border: 2px solid rgba(34, 197, 94, 0.3); margin-bottom: 20px;">
        <h1 style="color: #f0fdf4; margin: 0;">📦 Inventory Management</h1>
        <p style="color: #cbd5e1; margin: 5px 0 0 0;">Track & Manage All Farm Resources</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <div style="color: #cbd5e1; font-size: 0.9rem;">📦 Total Items</div>
            <div style="font-size: 2rem; color: #22c55e; font-weight: 700; margin-top: 10px;">156</div>
            <div style="color: #86efac; font-size: 0.8rem; margin-top: 5px;">+12 this month</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="metric-card">
            <div style="color: #cbd5e1; font-size: 0.9rem;">💰 Inventory Value</div>
            <div style="font-size: 2rem; color: #06b6d4; font-weight: 700; margin-top: 10px;">₹4,52,300</div>
            <div style="color: #86efac; font-size: 0.8rem; margin-top: 5px;">+₹28,400</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="metric-card">
            <div style="color: #cbd5e1; font-size: 0.9rem;">⚠️ Low Stock Alerts</div>
            <div style="font-size: 2rem; color: #f59e0b; font-weight: 700; margin-top: 10px;">8</div>
            <div style="color: #fbbf24; font-size: 0.8rem; margin-top: 5px;">Review needed</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div class="metric-card">
            <div style="color: #cbd5e1; font-size: 0.9rem;">📈 Turnover Rate</div>
            <div style="font-size: 2rem; color: #10b981; font-weight: 700; margin-top: 10px;">6.2x/yr</div>
            <div style="color: #86efac; font-size: 0.8rem; margin-top: 5px;">Good</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.divider()
    
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📋 All Inventory",
        "➕ Add/Update",
        "📊 Analytics",
        "⚠️ Alerts",
        "⚙️ Settings"
    ])
    
    with tab1:
        show_all_inventory()
    with tab2:
        show_add_update()
    with tab3:
        show_analytics()
    with tab4:
        show_alerts()
    with tab5:
        show_settings()

def show_all_inventory():
    st.markdown("### 📋 Complete Inventory")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.text_input("🔍 Search", placeholder="Search items...")
    with col2:
        st.selectbox("Category", ["All", "Seeds", "Harvest", "Equipment", "Packaging", "Chemicals"])
    with col3:
        st.selectbox("Stock Status", ["All", "In Stock", "Low Stock", "Out of Stock"])
    with col4:
        st.selectbox("Sort by", ["Name", "Quantity", "Value", "Last Updated"])
    
    st.divider()
    
    categories_data = [
        {
            "name": "🌾 Seeds & Inputs",
            "items": [
                {"name": "Wheat Seeds (HD-2967)", "qty": "450 kg", "price": "₹45/kg", "value": "₹20,250", "loc": "Storage A", "status": "In Stock", "min": "200 kg"},
                {"name": "Rice Seeds (Pusa-1121)", "qty": "280 kg", "price": "₹85/kg", "value": "₹23,800", "loc": "Storage A", "status": "In Stock", "min": "150 kg"},
                {"name": "Corn Seeds (Hybrid-3522)", "qty": "85 kg", "price": "₹150/kg", "value": "₹12,750", "loc": "Storage A", "status": "Low Stock", "min": "100 kg"},
                {"name": "Tomato Seeds (F1)", "qty": "12 kg", "price": "₹1,200/kg", "value": "₹14,400", "loc": "Cold Storage", "status": "Low Stock", "min": "15 kg"},
            ]
        },
        {
            "name": "🌽 Harvest Products",
            "items": [
                {"name": "Organic Wheat", "qty": "1,245 kg", "price": "₹45/kg", "value": "₹56,025", "loc": "Warehouse 1", "status": "In Stock", "min": "500 kg"},
                {"name": "Fresh Tomatoes", "qty": "385 kg", "price": "₹30/kg", "value": "₹11,550", "loc": "Cold Storage", "status": "In Stock", "min": "200 kg"},
                {"name": "Basmati Rice", "qty": "820 kg", "price": "₹85/kg", "value": "₹69,700", "loc": "Warehouse 1", "status": "In Stock", "min": "400 kg"},
                {"name": "Fresh Milk", "qty": "120 L", "price": "₹60/L", "value": "₹7,200", "loc": "Dairy Unit", "status": "In Stock", "min": "50 L"},
            ]
        },
        {
            "name": "🔧 Equipment & Tools",
            "items": [
                {"name": "Irrigation Pipes", "qty": "145 m", "price": "₹120/m", "value": "₹17,400", "loc": "Storage Shed", "status": "In Stock", "min": "50 m"},
                {"name": "Spray Pumps", "qty": "3 units", "price": "₹3,500", "value": "₹10,500", "loc": "Equipment Room", "status": "In Stock", "min": "2 units"},
                {"name": "Harvesting Baskets", "qty": "8 units", "price": "₹450", "value": "₹3,600", "loc": "Storage Shed", "status": "Low Stock", "min": "10 units"},
                {"name": "Protective Gloves", "qty": "25 pairs", "price": "₹150/pair", "value": "₹3,750", "loc": "Equipment Room", "status": "In Stock", "min": "15 pairs"},
            ]
        }
    ]
    
    for category in categories_data:
        with st.expander(f"{category['name']} ({len(category['items'])} items)", expanded=False):
            for item in category['items']:
                status_class = "status-in" if item['status'] == "In Stock" else "status-low"
                status_icon = "🟢" if item['status'] == "In Stock" else "🟡"
                
                col1, col2, col3, col4, col5, col6 = st.columns([2, 1.2, 1, 1.2, 1, 0.8])
                
                with col1:
                    st.markdown(f"**{status_icon} {item['name']}**")
                    st.caption(f"📍 {item['loc']}")
                
                with col2:
                    st.markdown(f"<div style='color: #86efac;'><strong>{item['qty']}</strong></div>", unsafe_allow_html=True)
                    st.caption(f"Min: {item['min']}")
                
                with col3:
                    st.markdown(f"<div style='color: #f0fdf4;'>{item['price']}</div>", unsafe_allow_html=True)
                
                with col4:
                    st.markdown(f"<div style='color: #22c55e; font-weight: 600;'>{item['value']}</div>", unsafe_allow_html=True)
                
                with col5:
                    if item['status'] == "Low Stock":
                        st.warning("⚠️ Low")
                    else:
                        st.success("✓ OK")
                
                with col6:
                    if st.button("✏️", key=f"edit_{item['name']}", help="Edit"):
                        st.info("Edit mode")

def show_add_update():
    st.markdown("### ➕ Add or Update Inventory")
    
    operation = st.radio("Select Operation", ["Add New Item", "Update Item", "Stock Movement"], horizontal=True)
    st.divider()
    
    if operation == "Add New Item":
        st.markdown("#### Add New Inventory Item")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.text_input("Item Name *", placeholder="e.g., Wheat Seeds HD-2967")
            st.selectbox("Category *", ["Seeds & Inputs", "Harvest", "Equipment", "Packaging", "Chemicals"])
            st.number_input("Initial Quantity *", min_value=0.0, value=100.0)
            st.selectbox("Unit *", ["kg", "liters", "pieces", "meters", "tons"])
            st.number_input("Unit Price (₹) *", min_value=0.0, value=50.0)
        
        with col2:
            st.text_input("Storage Location *", placeholder="e.g., Warehouse 1")
            st.number_input("Minimum Stock Level *", min_value=0.0, value=50.0)
            st.number_input("Maximum Stock Level", min_value=0.0, value=500.0)
            st.number_input("Reorder Point", min_value=0.0, value=75.0)
            st.text_input("Supplier Name", placeholder="Optional")
        
        st.text_input("Batch/Lot Number", placeholder="Optional")
        
        col1, col2 = st.columns(2)
        with col1:
            st.date_input("Purchase Date")
        with col2:
            st.date_input("Expiry Date")
        
        st.text_area("Additional Notes", placeholder="Any special instructions...")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("💾 Add Item", type="primary", use_container_width=True):
                st.success("✅ Item added successfully!")
        with col2:
            if st.button("🔄 Reset", use_container_width=True):
                st.rerun()
    
    elif operation == "Update Item":
        st.markdown("#### Update Existing Item")
        
        item = st.selectbox("Select Item", ["Wheat Seeds", "Rice Seeds", "Corn Seeds", "Organic Wheat", "Fresh Tomatoes"])
        
        st.info(f"Updating: {item}")
        
        col1, col2 = st.columns(2)
        
        with col1:
            current = st.number_input("Current Quantity", value=450.0, disabled=True)
            adjustment = st.number_input("Adjustment (+/-)", value=0.0, step=10.0)
            st.metric("New Quantity", f"{current + adjustment}")
        
        with col2:
            st.selectbox("Adjustment Type", ["Purchase", "Sales", "Damage", "Transfer", "Correction"])
            st.text_area("Reason for Adjustment *", placeholder="Explain why...")
        
        if st.button("💾 Update Inventory", type="primary", use_container_width=True):
            st.success(f"✅ {item} updated successfully!")
    
    else:
        st.markdown("#### Stock Movements")
        
        movements = pd.DataFrame({
            'Date': ['Oct 26, 10:30 AM', 'Oct 26, 09:15 AM', 'Oct 25, 4:45 PM'],
            'Item': ['Wheat Seeds', 'Organic Wheat', 'Urea Fertilizer'],
            'Type': ['📥 Purchase', '📤 Sales', '📥 Purchase'],
            'Qty': ['+50 kg', '-120 kg', '+200 kg'],
            'By': ['Admin', 'Auto', 'Manager'],
            'Reason': ['New stock', 'Order #234', 'Stock replenish']
        })
        
        st.dataframe(movements, use_container_width=True, hide_index=True)

def show_analytics():
    st.markdown("### 📊 Inventory Analytics")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Total Value</div>
        <div style="font-size: 1.8rem; color: #22c55e; font-weight: 700;">₹4,52,300</div></div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Avg Hold Time</div>
        <div style="font-size: 1.8rem; color: #06b6d4; font-weight: 700;">45 days</div></div>""", unsafe_allow_html=True)
    with col3:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Stock Accuracy</div>
        <div style="font-size: 1.8rem; color: #10b981; font-weight: 700;">98.5%</div></div>""", unsafe_allow_html=True)
    with col4:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Deadstock</div>
        <div style="font-size: 1.8rem; color: #f59e0b; font-weight: 700;">₹8,450</div></div>""", unsafe_allow_html=True)
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("##### Value by Category")
        fig = go.Figure(data=[go.Pie(
            labels=['Seeds', 'Harvest', 'Equipment', 'Packaging', 'Chemicals'],
            values=[71200, 144475, 35250, 48600, 60680],
            hole=0.4,
            marker=dict(colors=['#22c55e', '#06b6d4', '#f59e0b', '#ef4444', '#8b5cf6'])
        )])
        fig.update_layout(height=400, showlegend=True)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("##### Turnover Trend")
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=['May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct'],
            y=[5.2, 5.8, 6.1, 6.5, 6.3, 6.2],
            mode='lines+markers',
            line=dict(color='#22c55e', width=3),
            fill='tozeroy'
        ))
        fig.update_layout(height=400, xaxis_title="Month", yaxis_title="Turnover Rate")
        st.plotly_chart(fig, use_container_width=True)

def show_alerts():
    st.markdown("### ⚠️ Inventory Alerts")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Low Stock</div>
        <div style="font-size: 1.8rem; color: #f59e0b; font-weight: 700;">8</div></div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Out of Stock</div>
        <div style="font-size: 1.8rem; color: #ef4444; font-weight: 700;">2</div></div>""", unsafe_allow_html=True)
    with col3:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Expiring Soon</div>
        <div style="font-size: 1.8rem; color: #f59e0b; font-weight: 700;">3</div></div>""", unsafe_allow_html=True)
    with col4:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">Overstocked</div>
        <div style="font-size: 1.8rem; color: #10b981; font-weight: 700;">1</div></div>""", unsafe_allow_html=True)
    
    st.divider()
    
    st.markdown("#### 🔴 Critical Alerts")
    
    critical_items = [
        {"item": "Corn Seeds", "issue": "Low Stock", "current": "85 kg", "required": "100 kg", "action": "Reorder 150 kg"},
        {"item": "Tomato Seeds", "issue": "Low Stock", "current": "12 kg", "required": "15 kg", "action": "Reorder 25 kg"}
    ]
    
    for alert in critical_items:
        with st.expander(f"🔴 {alert['item']} - {alert['issue']}", expanded=True):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown(f"**Current:** {alert['current']}")
            with col2:
                st.markdown(f"**Required:** {alert['required']}")
            with col3:
                if st.button("📝 Create PO", key=f"po_{alert['item']}"):
                    st.success("Purchase order created!")

def show_settings():
    st.markdown("### ⚙️ Settings")
    
    st.markdown("#### General Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.checkbox("Enable Auto-Reorder", value=False)
        st.checkbox("Low Stock Alerts", value=True)
        st.checkbox("Expiry Alerts", value=True)
        st.number_input("Alert Days Before Expiry", 1, 90, 30)
    
    with col2:
        st.selectbox("Default Unit", ["kg", "liters", "pieces", "meters"])
        st.selectbox("Valuation Method", ["FIFO", "LIFO", "Weighted Average"])
        st.selectbox("Stock Check Frequency", ["Daily", "Weekly", "Monthly"])
    
    st.divider()
    
    st.markdown("#### Notification Settings")
    
    col1, col2 = st.columns(2)
    with col1:
        st.checkbox("Low Stock Notifications", value=True)
        st.checkbox("Expiry Notifications", value=True)
    with col2:
        st.text_input("Notification Email", value="inventory@farm.com")
        st.text_input("SMS Number", placeholder="+91 98765 43210")
    
    if st.button("💾 Save Settings", type="primary", use_container_width=True):
        st.success("✅ Settings saved!")

if __name__ == "__main__":
    show_inventory()

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime

st.set_page_config(page_title="Interactive Farm Map", page_icon="🗺️", layout="wide", initial_sidebar_state="expanded")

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
    
    .field-card {
        background: rgba(30, 41, 59, 0.6);
        padding: 1rem;
        border-radius: 10px;
        border: 2px solid rgba(34, 197, 94, 0.3);
        margin: 0.5rem 0;
    }
    
    .status-growing { border-left: 4px solid #10b981; }
    .status-harvested { border-left: 4px solid #3b82f6; }
    .status-preparing { border-left: 4px solid #f59e0b; }
    .status-fallow { border-left: 4px solid #9ca3af; }
    
    .stTabs [data-baseweb="tab"] {
        color: #f0fdf4 !important;
        font-weight: 600 !important;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%) !important;
        color: white !important;
        font-weight: 600 !important;
    }
</style>
""", unsafe_allow_html=True)

if 'farm_fields' not in st.session_state:
    st.session_state.farm_fields = [
        {
            'id': 1,
            'name': 'Field A - North',
            'crop': 'Rice',
            'area': 5.5,
            'status': 'Growing',
            'planted_date': '2024-06-15',
            'harvest_date': '2024-11-20',
            'soil_health': 85,
            'irrigation': 'Drip',
            'coords': [(10, 10), (30, 10), (30, 30), (10, 30)]
        },
        {
            'id': 2,
            'name': 'Field B - East',
            'crop': 'Wheat',
            'area': 8.2,
            'status': 'Harvested',
            'planted_date': '2024-01-10',
            'harvest_date': '2024-05-15',
            'soil_health': 78,
            'irrigation': 'Sprinkler',
            'coords': [(40, 10), (70, 10), (70, 40), (40, 40)]
        },
        {
            'id': 3,
            'name': 'Field C - South',
            'crop': 'Cotton',
            'area': 6.8,
            'status': 'Preparing',
            'planted_date': None,
            'harvest_date': None,
            'soil_health': 72,
            'irrigation': 'Flood',
            'coords': [(10, 50), (30, 50), (30, 80), (10, 80)]
        }
    ]

if 'sensors' not in st.session_state:
    st.session_state.sensors = [
        {'id': 1, 'name': 'Sensor-A1', 'field_id': 1, 'type': 'Soil Moisture', 'value': 65, 'x': 20, 'y': 20},
        {'id': 2, 'name': 'Sensor-A2', 'field_id': 1, 'type': 'Temperature', 'value': 28, 'x': 25, 'y': 25},
        {'id': 3, 'name': 'Sensor-B1', 'field_id': 2, 'type': 'Soil Moisture', 'value': 45, 'x': 55, 'y': 25},
        {'id': 4, 'name': 'Sensor-C1', 'field_id': 3, 'type': 'pH Level', 'value': 6.5, 'x': 20, 'y': 65}
    ]

st.markdown("""
<div style="background: linear-gradient(135deg, rgba(34, 197, 94, 0.15) 0%, rgba(6, 182, 212, 0.15) 100%); 
            padding: 30px; border-radius: 15px; border: 2px solid rgba(34, 197, 94, 0.3); margin-bottom: 20px;">
    <h1 style="color: #f0fdf4; margin: 0;">🗺️ Interactive Farm Map</h1>
    <p style="color: #cbd5e1; margin: 5px 0 0 0;">Visualize and manage your farm fields, crops, and sensors</p>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs(["🗺️ Farm Map", "📊 Field Analytics", "🌾 Field Management", "📍 Sensors"])

with tab1:
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("🗺️ Farm Layout")
        
        fig = go.Figure()
        
        status_colors = {
            'Growing': '#10b981',
            'Harvested': '#3b82f6',
            'Preparing': '#f59e0b',
            'Fallow': '#9ca3af'
        }
        
        for field in st.session_state.farm_fields:
            coords = field['coords'] + [field['coords'][0]]
            x_coords = [c[0] for c in coords]
            y_coords = [c[1] for c in coords]
            
            hover_text = f"{field['name']}<br>Crop: {field['crop']}<br>Area: {field['area']} ha<br>Status: {field['status']}"
            
            fig.add_trace(go.Scatter(
                x=x_coords,
                y=y_coords,
                fill='toself',
                fillcolor=status_colors[field['status']],
                line=dict(color='white', width=2),
                name=field['name'],
                text=hover_text,
                hoverinfo='text',
                opacity=0.7
            ))
            
            center_x = np.mean(x_coords)
            center_y = np.mean(y_coords)
            label_text = f"{field['name']}<br>{field['crop']}"
            
            fig.add_annotation(
                x=center_x,
                y=center_y,
                text=label_text,
                showarrow=False,
                font=dict(size=10, color='white'),
                bgcolor='rgba(0,0,0,0.5)',
                borderpad=4
            )
        
        sensor_x = [s['x'] for s in st.session_state.sensors]
        sensor_y = [s['y'] for s in st.session_state.sensors]
        sensor_names = [s['name'] for s in st.session_state.sensors]
        sensor_types = [s['type'] for s in st.session_state.sensors]
        
        fig.add_trace(go.Scatter(
            x=sensor_x,
            y=sensor_y,
            mode='markers',
            marker=dict(size=15, color='red', symbol='circle', line=dict(color='white', width=2)),
            name='Sensors',
            text=[f"{name}<br>{type_}" for name, type_ in zip(sensor_names, sensor_types)],
            hoverinfo='text'
        ))
        
        fig.update_layout(
            showlegend=True,
            hovermode='closest',
            plot_bgcolor='#f0f0f0',
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            height=500,
            margin=dict(l=0, r=0, t=30, b=0)
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("### 🎨 Status Legend")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown("🟢 **Growing** - Active crops")
        with col2:
            st.markdown("🔵 **Harvested** - Recently harvested")
        with col3:
            st.markdown("🟡 **Preparing** - Soil preparation")
        with col4:
            st.markdown("⚪ **Fallow** - Resting period")
    
    with col2:
        st.subheader("📊 Farm Overview")
        
        total_area = sum(f['area'] for f in st.session_state.farm_fields)
        active_fields = sum(1 for f in st.session_state.farm_fields if f['status'] == 'Growing')
        
        st.metric("Total Farm Area", f"{total_area:.1f} ha")
        st.metric("Active Fields", f"{active_fields}/{len(st.session_state.farm_fields)}")
        st.metric("Total Sensors", len(st.session_state.sensors))
        
        st.markdown("---")
        
        st.markdown("### 🌾 Fields")
        for field in st.session_state.farm_fields:
            status_class = f"status-{field['status'].lower()}"
            st.markdown(f"""
            <div class="field-card {status_class}">
                <strong>{field['name']}</strong><br>
                🌱 {field['crop']} | 📏 {field['area']} ha<br>
                📊 Status: {field['status']}
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        if st.button("➕ Add New Field", use_container_width=True):
            st.info("Navigate to Field Management tab")
        
        if st.button("📍 Add Sensor", use_container_width=True):
            st.info("Navigate to Sensors tab")

with tab2:
    st.subheader("📊 Field Analytics")
    
    field_names = [f['name'] for f in st.session_state.farm_fields]
    selected_field_name = st.selectbox("Select Field", field_names)
    
    selected_field = next((f for f in st.session_state.farm_fields if f['name'] == selected_field_name), None)
    
    if selected_field:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Crop", selected_field['crop'])
        with col2:
            st.metric("Area", f"{selected_field['area']} ha")
        with col3:
            st.metric("Soil Health", f"{selected_field['soil_health']}%")
        with col4:
            st.metric("Status", selected_field['status'])
        
        st.divider()
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📅 Crop Timeline")
            if selected_field['planted_date']:
                st.info(f"🌱 Planted: {selected_field['planted_date']}")
                st.info(f"🌾 Expected Harvest: {selected_field['harvest_date']}")
                
                if selected_field['harvest_date']:
                    planted = datetime.strptime(selected_field['planted_date'], '%Y-%m-%d')
                    harvest = datetime.strptime(selected_field['harvest_date'], '%Y-%m-%d')
                    total_days = (harvest - planted).days
                    days_passed = (datetime.now() - planted).days
                    progress = min(days_passed / total_days, 1.0) if total_days > 0 else 0
                    
                    st.progress(progress)
                    st.caption(f"{days_passed} days passed / {total_days} total days")
            else:
                st.warning("No planting date set")
        
        with col2:
            st.markdown("### 🌡️ Environmental Data")
            
            field_sensors = [s for s in st.session_state.sensors if s['field_id'] == selected_field['id']]
            
            if field_sensors:
                for sensor in field_sensors:
                    st.metric(sensor['type'], f"{sensor['value']}")
            else:
                st.info("No sensors installed")
        
        st.divider()
        st.markdown("### 📈 Soil Health Trend")
        
        dates = pd.date_range(start='2024-01-01', periods=10, freq='M')
        soil_health = [70, 72, 75, 78, 80, 82, 85, 83, 85, 85]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=dates,
            y=soil_health,
            mode='lines+markers',
            name='Soil Health',
            line=dict(color='#10b981', width=3),
            fill='tozeroy'
        ))
        fig.update_layout(
            xaxis_title="Month",
            yaxis_title="Soil Health (%)",
            height=300,
            yaxis_range=[0, 100],
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0.1)'
        )
        st.plotly_chart(fig, use_container_width=True)
        
        st.divider()
        st.markdown("### 🌾 Yield Estimation")
        
        col1, col2, col3 = st.columns(3)
        
        base_yield = {'Rice': 4.5, 'Wheat': 3.2, 'Cotton': 2.1, 'Corn': 5.8}
        estimated_yield = base_yield.get(selected_field['crop'], 3.0) * selected_field['area'] * (selected_field['soil_health'] / 100)
        
        with col1:
            st.metric("Estimated Yield", f"{estimated_yield:.2f} tons")
        with col2:
            st.metric("Per Hectare", f"{estimated_yield/selected_field['area']:.2f} tons/ha")
        with col3:
            revenue = estimated_yield * 2000
            st.metric("Est. Revenue", f"₹{revenue:,.0f}")

with tab3:
    st.subheader("🌾 Field Management")
    
    tab_add, tab_edit, tab_delete = st.tabs(["➕ Add Field", "✏️ Edit Field", "🗑️ Delete Field"])
    
    with tab_add:
        st.markdown("### ➕ Add New Field")
        
        with st.form("add_field_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                field_name = st.text_input("Field Name *", placeholder="e.g., Field D")
                crop = st.selectbox("Crop *", ["Rice", "Wheat", "Cotton", "Corn", "Sugarcane"])
                area = st.number_input("Area (hectares) *", min_value=0.1, max_value=100.0, value=5.0, step=0.1)
                status = st.selectbox("Status", ["Growing", "Harvested", "Preparing", "Fallow"])
            
            with col2:
                soil_health = st.slider("Soil Health (%)", 0, 100, 75)
                irrigation = st.selectbox("Irrigation Type", ["Drip", "Sprinkler", "Flood", "Rain-fed"])
                planted_date = st.date_input("Planted Date")
                harvest_date = st.date_input("Expected Harvest Date")
            
            submitted = st.form_submit_button("➕ Add Field", use_container_width=True, type="primary")
            
            if submitted:
                if field_name and crop:
                    new_field = {
                        'id': len(st.session_state.farm_fields) + 1,
                        'name': field_name,
                        'crop': crop,
                        'area': area,
                        'status': status,
                        'planted_date': str(planted_date),
                        'harvest_date': str(harvest_date),
                        'soil_health': soil_health,
                        'irrigation': irrigation,
                        'coords': [(40, 50), (60, 50), (60, 70), (40, 70)]
                    }
                    st.session_state.farm_fields.append(new_field)
                    st.success(f"✅ Field '{field_name}' added!")
                    st.balloons()
                else:
                    st.error("❌ Please fill all required fields")
    
    with tab_edit:
        st.markdown("### ✏️ Edit Field")
        
        edit_field_name = st.selectbox("Select Field", [f['name'] for f in st.session_state.farm_fields], key="edit_select")
        edit_field = next((f for f in st.session_state.farm_fields if f['name'] == edit_field_name), None)
        
        if edit_field:
            with st.form("edit_field_form"):
                col1, col2 = st.columns(2)
                
                with col1:
                    new_crop = st.selectbox("Crop", ["Rice", "Wheat", "Cotton", "Corn", "Sugarcane"],
                                          index=["Rice", "Wheat", "Cotton", "Corn", "Sugarcane"].index(edit_field['crop']))
                    new_area = st.number_input("Area (ha)", value=edit_field['area'], step=0.1)
                    new_status = st.selectbox("Status", ["Growing", "Harvested", "Preparing", "Fallow"],
                                            index=["Growing", "Harvested", "Preparing", "Fallow"].index(edit_field['status']))
                
                with col2:
                    new_soil_health = st.slider("Soil Health (%)", 0, 100, edit_field['soil_health'])
                    new_irrigation = st.selectbox("Irrigation", ["Drip", "Sprinkler", "Flood", "Rain-fed"],
                                                index=["Drip", "Sprinkler", "Flood", "Rain-fed"].index(edit_field['irrigation']))
                
                update = st.form_submit_button("💾 Update Field", use_container_width=True, type="primary")
                
                if update:
                    edit_field['crop'] = new_crop
                    edit_field['area'] = new_area
                    edit_field['status'] = new_status
                    edit_field['soil_health'] = new_soil_health
                    edit_field['irrigation'] = new_irrigation
                    st.success(f"✅ Updated!")
    
    with tab_delete:
        st.markdown("### 🗑️ Delete Field")
        st.warning("⚠️ This action cannot be undone!")
        
        delete_field_name = st.selectbox("Select Field", [f['name'] for f in st.session_state.farm_fields], key="delete_select")
        
        if st.button("🗑️ Delete Field", type="secondary"):
            st.session_state.farm_fields = [f for f in st.session_state.farm_fields if f['name'] != delete_field_name]
            st.success(f"✅ Deleted!")
            st.rerun()

with tab4:
    st.subheader("📍 Sensor Management")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### 📡 Active Sensors")
        
        for sensor in st.session_state.sensors:
            field = next((f for f in st.session_state.farm_fields if f['id'] == sensor['field_id']), None)
            field_name = field['name'] if field else 'Unknown'
            
            st.markdown(f"""
            <div class="field-card">
                <strong>{sensor['name']}</strong><br>
                📍 Field: {field_name}<br>
                🔬 Type: {sensor['type']}<br>
                📊 Value: {sensor['value']}
            </div>
            """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("### ➕ Add New Sensor")
        
        with st.form("add_sensor_form"):
            sensor_name = st.text_input("Sensor Name", placeholder="e.g., Sensor-D1")
            sensor_field = st.selectbox("Field", [f['name'] for f in st.session_state.farm_fields])
            sensor_type = st.selectbox("Type", ["Soil Moisture", "Temperature", "Humidity", "pH Level", "NPK"])
            
            col_x, col_y = st.columns(2)
            with col_x:
                sensor_x = st.number_input("X Position", value=50, step=5)
            with col_y:
                sensor_y = st.number_input("Y Position", value=50, step=5)
            
            add_sensor = st.form_submit_button("📍 Add Sensor", use_container_width=True, type="primary")
            
            if add_sensor and sensor_name:
                field = next((f for f in st.session_state.farm_fields if f['name'] == sensor_field), None)
                if field:
                    new_sensor = {
                        'id': len(st.session_state.sensors) + 1,
                        'name': sensor_name,
                        'field_id': field['id'],
                        'type': sensor_type,
                        'value': 0,
                        'x': sensor_x,
                        'y': sensor_y
                    }
                    st.session_state.sensors.append(new_sensor)
                    st.success(f"✅ Sensor added!")
                    st.rerun()

with st.sidebar:
    st.markdown("### 🗺️ Farm Stats")
    
    total_area = sum(f['area'] for f in st.session_state.farm_fields)
    st.metric("Total Area", f"{total_area:.1f} ha")
    st.metric("Total Fields", len(st.session_state.farm_fields))
    st.metric("Active Sensors", len(st.session_state.sensors))
    
    st.divider()
    
    st.markdown("### 📊 Field Status")
    status_count = {}
    for field in st.session_state.farm_fields:
        status = field['status']
        status_count[status] = status_count.get(status, 0) + 1
    
    for status, count in status_count.items():
        st.write(f"**{status}:** {count}")
    
    st.divider()
    
    st.markdown("### 🌾 Crops Grown")
    crops = {}
    for field in st.session_state.farm_fields:
        crop = field['crop']
        crops[crop] = crops.get(crop, 0) + field['area']
    
    for crop, area in crops.items():
        st.write(f"**{crop}:** {area:.1f} ha")

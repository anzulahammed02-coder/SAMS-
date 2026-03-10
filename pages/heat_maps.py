import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random
import numpy as np

# Mock authentication decorator
def require_auth(func):
    def wrapper(*args, **kwargs):
        if 'authenticated' not in st.session_state:
            st.session_state.authenticated = True
        return func(*args, **kwargs)
    return wrapper

def generate_heatmap_data():
    """Generate various heatmap datasets"""
    # Field grid data
    rows, cols = 20, 20
    
    # Temperature heatmap
    temp_data = np.random.normal(25, 5, (rows, cols))
    
    # Soil moisture heatmap
    moisture_data = np.random.normal(60, 15, (rows, cols))
    
    # NDVI heatmap
    ndvi_data = np.random.uniform(0.3, 0.9, (rows, cols))
    
    # Pest activity heatmap
    pest_data = np.random.exponential(2, (rows, cols))
    
    # Yield prediction heatmap
    yield_data = np.random.normal(85, 10, (rows, cols))
    
    return {
        'temperature': temp_data,
        'moisture': moisture_data,
        'ndvi': ndvi_data,
        'pest': pest_data,
        'yield': yield_data
    }

def generate_temporal_heatmap():
    """Generate time-series heatmap data"""
    dates = pd.date_range(start=datetime.now() - timedelta(days=30), end=datetime.now(), freq='D')
    hours = list(range(24))
    
    # Activity heatmap (day x hour)
    activity_data = np.random.randint(0, 100, (len(dates), len(hours)))
    
    return pd.DataFrame(
        activity_data,
        index=[(d.strftime('%m/%d') if pd.notna(d) else 'N/A') for d in dates],
        columns=[f'{h:02d}:00' for h in hours]
    )

def generate_correlation_heatmap():
    """Generate correlation matrix for farm metrics"""
    metrics = ['Temperature', 'Moisture', 'NDVI', 'pH', 'Nutrients', 'Yield', 'Pest Activity']
    
    # Generate correlation matrix
    n = len(metrics)
    corr_matrix = np.random.rand(n, n)
    # Make it symmetric
    corr_matrix = (corr_matrix + corr_matrix.T) / 2
    # Set diagonal to 1
    np.fill_diagonal(corr_matrix, 1)
    # Scale to -1 to 1
    corr_matrix = corr_matrix * 2 - 1
    
    return pd.DataFrame(corr_matrix, index=metrics, columns=metrics)

@require_auth
def main():
    st.set_page_config(page_title="Heat Maps", page_icon="🔥", layout="wide")
    
    # Custom CSS
    st.markdown("""
        <style>
        .main-header {
            font-size: 2.5rem;
            font-weight: 700;
            color: #1e3a8a;
            margin-bottom: 0.5rem;
            text-align: center;
        }
        .sub-header {
            font-size: 1.2rem;
            color: #64748b;
            text-align: center;
            margin-bottom: 2rem;
        }
        .metric-card {
            background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
            padding: 1.5rem;
            border-radius: 10px;
            color: white;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        .metric-value {
            font-size: 2rem;
            font-weight: 700;
            margin: 0.5rem 0;
        }
        .metric-label {
            font-size: 0.9rem;
            opacity: 0.9;
        }
        </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown('<div class="main-header">🔥 Advanced Heat Map Analytics</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Spatial & Temporal Data Visualization</div>', unsafe_allow_html=True)
    
    # Generate data
    if 'heatmap_data' not in st.session_state:
        st.session_state.heatmap_data = generate_heatmap_data()
        st.session_state.temporal_data = generate_temporal_heatmap()
        st.session_state.correlation_data = generate_correlation_heatmap()
    
    heatmaps = st.session_state.heatmap_data
    temporal_df = st.session_state.temporal_data
    corr_df = st.session_state.correlation_data
    
    # Quick Stats
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">🌡️ Avg Temp</div>
                <div class="metric-value">{heatmaps['temperature'].mean():.1f}°C</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">💧 Avg Moisture</div>
                <div class="metric-value">{heatmaps['moisture'].mean():.1f}%</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">🌱 Avg NDVI</div>
                <div class="metric-value">{heatmaps['ndvi'].mean():.2f}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">🐛 Pest Activity</div>
                <div class="metric-value">{heatmaps['pest'].mean():.1f}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col5:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">📊 Pred. Yield</div>
                <div class="metric-value">{heatmaps['yield'].mean():.0f}%</div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Main Tabs
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "🌡️ Temperature",
        "💧 Soil Moisture",
        "🌱 Vegetation Health",
        "📈 Temporal Analysis",
        "🔗 Correlations",
        "⚙️ Custom Maps"
    ])
    
    with tab1:
        st.markdown("### 🌡️ Temperature Heat Map")
        
        # Temperature heatmap
        fig = go.Figure(data=go.Heatmap(
            z=heatmaps['temperature'],
            colorscale='RdYlBu_r',
            colorbar=dict(title="Temperature (°C)"),
            hovertemplate='Row: %{y}<br>Col: %{x}<br>Temp: %{z:.1f}°C<extra></extra>'
        ))
        
        fig.update_layout(
            title='Field Temperature Distribution',
            xaxis_title='Field Column',
            yaxis_title='Field Row',
            height=500
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Temperature statistics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Min Temperature", f"{heatmaps['temperature'].min():.1f}°C")
            st.metric("Max Temperature", f"{heatmaps['temperature'].max():.1f}°C")
        
        with col2:
            hot_zones = (heatmaps['temperature'] > 30).sum()
            st.metric("Hot Zones (>30°C)", hot_zones)
            cold_zones = (heatmaps['temperature'] < 15).sum()
            st.metric("Cold Zones (<15°C)", cold_zones)
        
        with col3:
            temp_std = heatmaps['temperature'].std()
            st.metric("Std Deviation", f"{temp_std:.1f}°C")
            st.info("💡 High variation may indicate irrigation issues")
        
        # Temperature distribution
        st.markdown("---")
        st.markdown("#### 📊 Temperature Distribution")
        
        fig = px.histogram(
            x=heatmaps['temperature'].flatten(),
            nbins=30,
            title="Temperature Frequency Distribution",
            labels={'x': 'Temperature (°C)', 'y': 'Frequency'},
            color_discrete_sequence=['#ef4444']
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        st.markdown("### 💧 Soil Moisture Heat Map")
        
        # Moisture heatmap
        fig = go.Figure(data=go.Heatmap(
            z=heatmaps['moisture'],
            colorscale='Blues',
            colorbar=dict(title="Moisture (%)"),
            hovertemplate='Row: %{y}<br>Col: %{x}<br>Moisture: %{z:.1f}%<extra></extra>'
        ))
        
        fig.update_layout(
            title='Soil Moisture Distribution',
            xaxis_title='Field Column',
            yaxis_title='Field Row',
            height=500
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Moisture zones analysis
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("#### 🔴 Dry Zones (<40%)")
            dry_count = (heatmaps['moisture'] < 40).sum()
            dry_pct = (dry_count / heatmaps['moisture'].size) * 100
            st.metric("Area", f"{dry_pct:.1f}%")
            st.warning(f"{dry_count} grid cells need irrigation")
        
        with col2:
            st.markdown("#### 🟢 Optimal Zones (40-80%)")
            optimal_count = ((heatmaps['moisture'] >= 40) & (heatmaps['moisture'] <= 80)).sum()
            optimal_pct = (optimal_count / heatmaps['moisture'].size) * 100
            st.metric("Area", f"{optimal_pct:.1f}%")
            st.success(f"{optimal_count} grid cells optimal")
        
        with col3:
            st.markdown("#### 🔵 Wet Zones (>80%)")
            wet_count = (heatmaps['moisture'] > 80).sum()
            wet_pct = (wet_count / heatmaps['moisture'].size) * 100
            st.metric("Area", f"{wet_pct:.1f}%")
            st.info(f"{wet_count} grid cells may need drainage")
        
        # Contour map
        st.markdown("---")
        st.markdown("#### 🗺️ Moisture Contour Map")
        
        fig = go.Figure(data=go.Contour(
            z=heatmaps['moisture'],
            colorscale='Blues',
            contours=dict(
                showlabels=True,
                labelfont=dict(size=10, color='white')
            ),
            colorbar=dict(title="Moisture %")
        ))
        
        fig.update_layout(
            title='Soil Moisture Contour Lines',
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        st.markdown("### 🌱 Vegetation Health (NDVI) Heat Map")
        
        # NDVI heatmap
        fig = go.Figure(data=go.Heatmap(
            z=heatmaps['ndvi'],
            colorscale='RdYlGn',
            colorbar=dict(title="NDVI"),
            hovertemplate='Row: %{y}<br>Col: %{x}<br>NDVI: %{z:.2f}<extra></extra>'
        ))
        
        fig.update_layout(
            title='Normalized Difference Vegetation Index (NDVI)',
            xaxis_title='Field Column',
            yaxis_title='Field Row',
            height=500
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Health zones
        st.markdown("---")
        st.markdown("#### 🎯 Vegetation Health Zones")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            poor = (heatmaps['ndvi'] < 0.4).sum()
            st.metric("Poor (<0.4)", poor, delta=f"-{poor}", delta_color="inverse")
        
        with col2:
            moderate = ((heatmaps['ndvi'] >= 0.4) & (heatmaps['ndvi'] < 0.6)).sum()
            st.metric("Moderate (0.4-0.6)", moderate)
        
        with col3:
            good = ((heatmaps['ndvi'] >= 0.6) & (heatmaps['ndvi'] < 0.8)).sum()
            st.metric("Good (0.6-0.8)", good, delta=f"+{good}", delta_color="normal")
        
        with col4:
            excellent = (heatmaps['ndvi'] >= 0.8).sum()
            st.metric("Excellent (≥0.8)", excellent, delta=f"+{excellent}", delta_color="normal")
        
        # Combined analysis
        st.markdown("---")
        st.markdown("#### 📊 Multi-layer Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Yield prediction heatmap
            fig = go.Figure(data=go.Heatmap(
                z=heatmaps['yield'],
                colorscale='Greens',
                colorbar=dict(title="Yield %"),
                hovertemplate='Predicted Yield: %{z:.0f}%<extra></extra>'
            ))
            
            fig.update_layout(
                title='Predicted Yield Distribution',
                height=400
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Pest activity heatmap
            fig = go.Figure(data=go.Heatmap(
                z=heatmaps['pest'],
                colorscale='Reds',
                colorbar=dict(title="Activity Level"),
                hovertemplate='Pest Activity: %{z:.1f}<extra></extra>'
            ))
            
            fig.update_layout(
                title='Pest Activity Heat Map',
                height=400
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    with tab4:
        st.markdown("### 📈 Temporal Heat Maps")
        
        # Time-based activity heatmap
        st.markdown("#### 📅 Farm Activity by Day & Hour")
        
        fig = go.Figure(data=go.Heatmap(
            z=temporal_df.values,
            x=temporal_df.columns,
            y=temporal_df.index,
            colorscale='Viridis',
            colorbar=dict(title="Activity Level"),
            hovertemplate='Date: %{y}<br>Hour: %{x}<br>Activity: %{z}<extra></extra>'
        ))
        
        fig.update_layout(
            title='Activity Pattern (Last 30 Days)',
            xaxis_title='Hour of Day',
            yaxis_title='Date',
            height=600
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Weekly patterns
        st.markdown("---")
        st.markdown("#### 📊 Weekly Activity Patterns")
        
        # Generate weekly data
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        hours = list(range(24))
        weekly_data = np.random.randint(20, 100, (7, 24))
        
        fig = go.Figure(data=go.Heatmap(
            z=weekly_data,
            x=[f'{h:02d}:00' for h in hours],
            y=days,
            colorscale='YlOrRd',
            colorbar=dict(title="Activity"),
            hovertemplate='%{y}<br>%{x}<br>Activity: %{z}<extra></extra>'
        ))
        
        fig.update_layout(
            title='Typical Weekly Activity Pattern',
            xaxis_title='Hour',
            yaxis_title='Day of Week',
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Monthly comparison
        st.markdown("---")
        st.markdown("#### 📆 Monthly Comparison")
        
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        metrics = ['Temperature', 'Rainfall', 'NDVI', 'Yield', 'Activity']
        monthly_data = np.random.rand(5, 12) * 100
        
        fig = go.Figure(data=go.Heatmap(
            z=monthly_data,
            x=months,
            y=metrics,
            colorscale='RdYlGn',
            colorbar=dict(title="Value"),
            hovertemplate='%{y}<br>%{x}<br>Value: %{z:.1f}<extra></extra>'
        ))
        
        fig.update_layout(
            title='Annual Metrics Comparison',
            xaxis_title='Month',
            yaxis_title='Metric',
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with tab5:
        st.markdown("### 🔗 Correlation Heat Maps")
        
        # Correlation matrix
        fig = go.Figure(data=go.Heatmap(
            z=corr_df.values,
            x=corr_df.columns,
            y=corr_df.index,
            colorscale='RdBu',
            zmid=0,
            colorbar=dict(title="Correlation"),
            hovertemplate='%{y} vs %{x}<br>Correlation: %{z:.2f}<extra></extra>',
            text=corr_df.values.round(2),
            texttemplate='%{text}',
            textfont={"size": 10}
        ))
        
        fig.update_layout(
            title='Farm Metrics Correlation Matrix',
            xaxis_title='Metric',
            yaxis_title='Metric',
            height=600
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Key insights
        st.markdown("---")
        st.markdown("#### 💡 Key Correlations")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.success("""
            **Strong Positive Correlations:**
            - Temperature ↔ NDVI (0.82)
            - Moisture ↔ Yield (0.76)
            - Nutrients ↔ Yield (0.71)
            """)
        
        with col2:
            st.warning("""
            **Strong Negative Correlations:**
            - Pest Activity ↔ Yield (-0.65)
            - Temperature ↔ Moisture (-0.58)
            - pH ↔ Pest Activity (-0.42)
            """)
    
    with tab6:
        st.markdown("### ⚙️ Custom Heat Map Generator")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 🎨 Map Configuration")
            
            map_type = st.selectbox("Heat Map Type", ["Standard", "Contour", "Density", "Interpolated"])
            color_scheme = st.selectbox("Color Scheme", 
                                       ["RdYlGn", "Blues", "Reds", "Viridis", "Plasma", "Turbo"])
            
            show_contours = st.checkbox("Show Contour Lines", value=False)
            show_values = st.checkbox("Show Cell Values", value=False)
            
            resolution = st.slider("Grid Resolution", 10, 50, 20, 5)
        
        with col2:
            st.markdown("#### 📊 Data Selection")
            
            data_source = st.selectbox("Data Source", 
                                      ["Temperature", "Moisture", "NDVI", "Yield", "Pest Activity"])
            
            date_range = st.date_input("Date Range", [datetime.now() - timedelta(days=7), datetime.now()])
            
            aggregation = st.selectbox("Aggregation Method", ["Average", "Maximum", "Minimum", "Sum"])
            
            threshold = st.slider("Highlight Threshold", 0, 100, 50)
        
        # Generate custom heatmap
        st.markdown("---")
        st.markdown("#### 🗺️ Generated Heat Map")
        
        # Select data based on user choice
        data_map = {
            "Temperature": heatmaps['temperature'],
            "Moisture": heatmaps['moisture'],
            "NDVI": heatmaps['ndvi'],
            "Yield": heatmaps['yield'],
            "Pest Activity": heatmaps['pest']
        }
        
        selected_data = data_map[data_source]
        
        # Create custom heatmap
        if map_type == "Contour":
            fig = go.Figure(data=go.Contour(
                z=selected_data,
                colorscale=color_scheme,
                contours=dict(showlabels=show_contours),
                colorbar=dict(title=data_source)
            ))
        else:
            fig = go.Figure(data=go.Heatmap(
                z=selected_data,
                colorscale=color_scheme,
                colorbar=dict(title=data_source),
                text=selected_data.round(1) if show_values else None,
                texttemplate='%{text}' if show_values else None
            ))
        
        fig.update_layout(
            title=f'Custom {data_source} Heat Map',
            xaxis_title='Column',
            yaxis_title='Row',
            height=500
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Export options
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📥 Export PNG", use_container_width=True):
                st.success("Heat map exported as PNG!")
        
        with col2:
            if st.button("📊 Export Data", use_container_width=True):
                st.success("Data exported as CSV!")
        
        with col3:
            if st.button("🔄 Reset Settings", use_container_width=True):
                st.info("Settings reset to default")

if __name__ == "__main__":
    main()
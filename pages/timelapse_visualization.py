import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random
import numpy as np

st.set_page_config(
    page_title="Time-lapse Visualization",
    page_icon="⏱️",
    layout="wide"
)

# Premium CSS for dark mode compatibility
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1B5E20 !important;
        margin-bottom: 0.5rem;
        text-align: center;
        background: linear-gradient(135deg, #E8F5E9 0%, #F1F8E9 100%);
        padding: 2rem;
        border-radius: 15px;
        border: 2px solid #A5D6A7;
    }
    
    .sub-header {
        font-size: 1.2rem;
        color: #2E7D32 !important;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: 500;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%);
        padding: 1.5rem;
        border-radius: 12px;
        color: #ffffff !important;
        box-shadow: 0 6px 15px rgba(0,0,0,0.15);
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 25px rgba(0,0,0,0.2);
    }
    
    .metric-card * {
        color: #ffffff !important;
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        margin: 0.5rem 0;
    }
    
    .metric-label {
        font-size: 0.9rem;
        opacity: 0.95;
        font-weight: 600;
    }
    
    .timeline-marker {
        background: linear-gradient(135deg, #f8f9fa 0%, #e8e8e8 100%);
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 4px solid #8b5cf6;
        margin-bottom: 1rem;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        transition: all 0.3s ease;
    }
    
    .timeline-marker:hover {
        transform: translateX(5px);
        box-shadow: 0 6px 15px rgba(0,0,0,0.15);
    }
    
    .section-header {
        color: #1B5E20 !important;
        border-bottom: 3px solid #66BB6A;
        padding-bottom: 0.75rem;
        margin: 1.5rem 0;
        font-weight: 700;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: linear-gradient(135deg, #E8F5E9 0%, #F1F8E9 100%) !important;
        color: #2E7D32 !important;
        font-weight: 600 !important;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #2E7D32 0%, #66BB6A 100%) !important;
        color: #ffffff !important;
    }
    </style>
""", unsafe_allow_html=True)

def generate_timelapse_data():
    """Generate time-series data for time-lapse"""
    dates = pd.date_range(start=datetime.now() - timedelta(days=90), end=datetime.now(), freq='D')
    
    timelapse_data = []
    for date in dates:
        for field_id in range(1, 11):
            timelapse_data.append({
                'date': date,
                'field_id': f'Field-{field_id}',
                'ndvi': round(random.uniform(0.3, 0.9), 2),
                'growth_stage': random.choice(['Seedling', 'Vegetative', 'Flowering', 'Ripening']),
                'height': round(random.uniform(10, 150), 1),
                'temperature': round(random.uniform(15, 35), 1),
                'moisture': random.randint(30, 90),
                'health_score': random.randint(60, 100)
            })
    
    return pd.DataFrame(timelapse_data)

def generate_growth_timeline():
    """Generate crop growth timeline data"""
    stages = ['Planting', 'Germination', 'Seedling', 'Vegetative', 'Flowering', 'Fruiting', 'Ripening', 'Harvest']
    days = [0, 7, 14, 30, 50, 70, 85, 100]
    
    timeline = []
    for stage, day in zip(stages, days):
        timeline.append({
            'stage': stage,
            'day': day,
            'date': datetime.now() - timedelta(days=100-day),
            'height': day * 1.2,
            'biomass': day * 0.8,
            'completion': (day / 100) * 100
        })
    
    return pd.DataFrame(timeline)

# Main App
st.markdown('<div class="main-header">⏱️ Time-lapse Visualization</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Track Growth & Changes Over Time</div>', unsafe_allow_html=True)

# Generate data
if 'timelapse_data' not in st.session_state:
    st.session_state.timelapse_data = generate_timelapse_data()
    st.session_state.growth_timeline = generate_growth_timeline()

timelapse_df = st.session_state.timelapse_data
timeline_df = st.session_state.growth_timeline

# Quick Stats
st.markdown('<div class="section-header">📊 Overview Statistics</div>', unsafe_allow_html=True)

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    total_days = (timelapse_df['date'].max() - timelapse_df['date'].min()).days
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">📅 Time Span</div>
            <div class="metric-value">{total_days} days</div>
        </div>
    """, unsafe_allow_html=True)

with col2:
    total_frames = len(timelapse_df['date'].unique())
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">🎬 Total Frames</div>
            <div class="metric-value">{total_frames}</div>
        </div>
    """, unsafe_allow_html=True)

with col3:
    fields = timelapse_df['field_id'].nunique()
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">🌾 Fields Tracked</div>
            <div class="metric-value">{fields}</div>
        </div>
    """, unsafe_allow_html=True)

with col4:
    avg_growth = timelapse_df.groupby('field_id')['height'].last().mean() - timelapse_df.groupby('field_id')['height'].first().mean()
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">📈 Avg Growth</div>
            <div class="metric-value">{avg_growth:.0f} cm</div>
        </div>
    """, unsafe_allow_html=True)

with col5:
    current_stage = timeline_df.iloc[-1]['stage']
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">🌱 Current Stage</div>
            <div class="metric-value" style="font-size: 1.2rem;">{current_stage}</div>
        </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Main Tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🎬 Time-lapse Player",
    "📈 Growth Animation",
    "🌡️ Environmental Changes",
    "📊 Comparison View",
    "⚙️ Settings"
])

with tab1:
    st.markdown('<div class="section-header">🎬 Interactive Time-lapse Player</div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        selected_field = st.selectbox("Select Field", timelapse_df['field_id'].unique())
    
    with col2:
        playback_speed = st.selectbox("Speed", ['0.5x', '1x', '2x', '5x'], index=1)
    
    with col3:
        date_range = st.selectbox("Range", ['Last 7 Days', 'Last 30 Days', 'Last 90 Days', 'All Time'])
    
    field_data = timelapse_df[timelapse_df['field_id'] == selected_field].sort_values('date')
    
    st.markdown("#### 📊 NDVI Time-lapse")
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=field_data['date'],
        y=field_data['ndvi'],
        mode='lines+markers',
        name='NDVI',
        line=dict(color='#4CAF50', width=3),
        marker=dict(
            size=8,
            color=field_data['health_score'],
            colorscale='RdYlGn',
            showscale=True,
            colorbar=dict(title='Health Score')
        ),
        hovertemplate='<b>Date:</b> %{x}<br><b>NDVI:</b> %{y:.2f}<extra></extra>'
    ))
    
    fig.update_layout(
        title=f'{selected_field} - NDVI Over Time',
        xaxis_title='Date',
        yaxis_title='NDVI Value',
        height=500,
        paper_bgcolor='white',
        plot_bgcolor='rgba(240,240,240,0.3)',
        hovermode='x unified'
    )
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    st.markdown("#### ⏰ Timeline Navigator")
    
    date_index = st.slider(
        "Select Date",
        min_value=0,
        max_value=len(field_data) - 1,
        value=len(field_data) - 1
    )
    
    selected_date_data = field_data.iloc[date_index]
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Date", selected_date_data['date'].strftime('%Y-%m-%d'))
    with col2:
        st.metric("NDVI", f"{selected_date_data['ndvi']:.2f}")
    with col3:
        st.metric("Height", f"{selected_date_data['height']:.1f} cm")
    with col4:
        st.metric("Health", f"{selected_date_data['health_score']}%")

with tab2:
    st.markdown('<div class="section-header">📈 Crop Growth Animation</div>', unsafe_allow_html=True)
    
    st.markdown("#### 🌱 Growth Stages Timeline")
    
    for idx, stage in timeline_df.iterrows():
        completion_color = "#10b981" if stage['completion'] == 100 else "#3b82f6"
        
        st.markdown(f"""
            <div class="timeline-marker">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <div style="font-weight: 700; color: #1B5E20; margin-bottom: 0.25rem;">
                            {stage['stage']}
                        </div>
                        <div style="color: #666; font-size: 0.85rem;">
                            Day {int(stage['day'])} - {stage['date'].strftime('%B %d, %Y')}
                        </div>
                    </div>
                    <div style="text-align: right;">
                        <div style="font-weight: 600; color: {completion_color}; font-size: 1.1rem;">
                            {stage['completion']:.0f}%
                        </div>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("#### 📊 Height Growth Over Time")
    
    fig = px.line(
        timeline_df,
        x='day',
        y='height',
        title='Crop Height Growth Over Time',
        labels={'day': 'Days from Planting', 'height': 'Height (cm)'},
        markers=True
    )
    
    fig.update_traces(line=dict(width=3, color='#10b981'))
    fig.update_layout(height=400, paper_bgcolor='white', plot_bgcolor='rgba(240,240,240,0.3)')
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    st.markdown("#### 📈 Multi-Metric Growth")
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=timeline_df['day'],
        y=timeline_df['height'],
        mode='lines+markers',
        name='Height (cm)',
        line=dict(color='#10b981', width=3),
        marker=dict(size=8)
    ))
    
    fig.add_trace(go.Scatter(
        x=timeline_df['day'],
        y=timeline_df['biomass'] * 2,
        mode='lines+markers',
        name='Biomass (scaled)',
        line=dict(color='#3b82f6', width=3),
        marker=dict(size=8),
        yaxis='y2'
    ))
    
    fig.update_layout(
        title='Growth Metrics Over Time',
        xaxis_title='Days from Planting',
        yaxis=dict(title='Height (cm)'),
        yaxis2=dict(title='Biomass (scaled)', overlaying='y', side='right'),
        height=400,
        hovermode='x unified',
        paper_bgcolor='white',
        plot_bgcolor='rgba(240,240,240,0.3)'
    )
    
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    st.markdown('<div class="section-header">🌡️ Environmental Changes Time-lapse</div>', unsafe_allow_html=True)
    
    st.markdown("#### 🌡️ Temperature Variation")
    
    temp_data = timelapse_df.groupby('date')['temperature'].mean().reset_index()
    
    fig = px.area(
        temp_data,
        x='date',
        y='temperature',
        title='Daily Average Temperature',
        labels={'temperature': 'Temperature (°C)', 'date': 'Date'}
    )
    
    fig.update_traces(fillcolor='rgba(239, 68, 68, 0.3)', line=dict(color='#ef4444', width=2))
    fig.update_layout(height=350, paper_bgcolor='white', plot_bgcolor='rgba(240,240,240,0.3)')
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("#### 💧 Soil Moisture Levels")
    
    moisture_data = timelapse_df.groupby('date')['moisture'].mean().reset_index()
    
    fig = px.area(
        moisture_data,
        x='date',
        y='moisture',
        title='Daily Average Soil Moisture',
        labels={'moisture': 'Moisture (%)', 'date': 'Date'}
    )
    
    fig.update_traces(fillcolor='rgba(59, 130, 246, 0.3)', line=dict(color='#3b82f6', width=2))
    fig.update_layout(height=350, paper_bgcolor='white', plot_bgcolor='rgba(240,240,240,0.3)')
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    st.markdown("#### 🌍 Environmental Overview")
    
    env_df = timelapse_df.groupby('date').agg({
        'temperature': 'mean',
        'moisture': 'mean',
        'health_score': 'mean'
    }).reset_index()
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=env_df['date'],
        y=env_df['temperature'],
        mode='lines',
        name='Temperature',
        line=dict(color='#ef4444', width=2),
        yaxis='y'
    ))
    
    fig.add_trace(go.Scatter(
        x=env_df['date'],
        y=env_df['moisture'],
        mode='lines',
        name='Moisture',
        line=dict(color='#3b82f6', width=2),
        yaxis='y2'
    ))
    
    fig.update_layout(
        title='Temperature vs Moisture Over Time',
        xaxis=dict(title='Date'),
        yaxis=dict(title='Temperature (°C)'),
        yaxis2=dict(title='Moisture (%)', overlaying='y', side='right'),
        height=400,
        hovermode='x unified',
        paper_bgcolor='white',
        plot_bgcolor='rgba(240,240,240,0.3)'
    )
    
    st.plotly_chart(fig, use_container_width=True)

with tab4:
    st.markdown('<div class="section-header">📊 Multi-Field Comparison View</div>', unsafe_allow_html=True)
    
    compare_fields = st.multiselect(
        "Select Fields to Compare",
        timelapse_df['field_id'].unique(),
        default=list(timelapse_df['field_id'].unique())[:3]
    )
    
    if len(compare_fields) > 0:
        compare_data = timelapse_df[timelapse_df['field_id'].isin(compare_fields)]
        
        st.markdown("#### 🌱 NDVI Comparison")
        
        fig = px.line(
            compare_data,
            x='date',
            y='ndvi',
            color='field_id',
            title='NDVI Comparison Across Fields',
            labels={'ndvi': 'NDVI Value', 'date': 'Date'}
        )
        
        fig.update_layout(height=400, paper_bgcolor='white', plot_bgcolor='rgba(240,240,240,0.3)')
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("#### 💚 Health Score Comparison")
        
        fig = px.line(
            compare_data,
            x='date',
            y='health_score',
            color='field_id',
            title='Health Score Trends',
            labels={'health_score': 'Health Score (%)', 'date': 'Date'}
        )
        
        fig.update_layout(height=400, paper_bgcolor='white', plot_bgcolor='rgba(240,240,240,0.3)')
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        st.markdown("#### 📊 Latest Metrics Comparison")
        
        latest_data = compare_data.groupby('field_id').last().reset_index()
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.bar(
                latest_data,
                x='field_id',
                y='ndvi',
                title='Current NDVI by Field',
                color='ndvi',
                color_continuous_scale='RdYlGn'
            )
            fig.update_layout(paper_bgcolor='white', plot_bgcolor='rgba(240,240,240,0.3)')
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.bar(
                latest_data,
                x='field_id',
                y='health_score',
                title='Current Health Score by Field',
                color='health_score',
                color_continuous_scale='Greens'
            )
            fig.update_layout(paper_bgcolor='white', plot_bgcolor='rgba(240,240,240,0.3)')
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Select at least one field to view comparisons")

with tab5:
    st.markdown('<div class="section-header">⚙️ Time-lapse Settings</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 🎬 Playback Settings")
        
        fps = st.slider("Frames Per Second", 1, 60, 24)
        resolution = st.selectbox("Resolution", ['720p', '1080p', '4K'])
        format_type = st.selectbox("Export Format", ['MP4', 'GIF', 'AVI', 'WebM'])
        
        include_audio = st.checkbox("Include Audio", value=False)
        add_watermark = st.checkbox("Add Watermark", value=True)
    
    with col2:
        st.markdown("#### 📊 Data Settings")
        
        metrics_to_show = st.multiselect(
            "Metrics to Display",
            ['NDVI', 'Height', 'Temperature', 'Moisture', 'Health Score'],
            default=['NDVI', 'Height']
        )
        
        show_date_stamp = st.checkbox("Show Date Stamp", value=True)
        show_grid = st.checkbox("Show Grid", value=False)
        smooth_transitions = st.checkbox("Smooth Transitions", value=True)
    
    st.markdown("---")
    st.markdown("#### 🎨 Visual Settings")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        color_scheme = st.selectbox("Color Scheme", 
                                   ['Default', 'Viridis', 'Plasma', 'Inferno', 'Magma'])
    
    with col2:
        annotation_style = st.selectbox("Annotations", 
                                       ['Minimal', 'Standard', 'Detailed', 'None'])
    
    with col3:
        transition_effect = st.selectbox("Transitions", 
                                        ['Fade', 'Slide', 'None'])
    
    st.markdown("---")
    
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        if st.button("🎬 Generate Time-lapse", use_container_width=True, type="primary"):
            st.success("Time-lapse generation started!")
            st.info(f"Creating {resolution} video at {fps} FPS...")
    
    with col2:
        if st.button("📥 Export Data", use_container_width=True):
            st.success("Data exported successfully!")
    
    with col3:
        if st.button("🔄 Reset Settings", use_container_width=True):
            st.info("Settings reset to default")

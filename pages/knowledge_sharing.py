import streamlit as st
import pandas as pd
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors

st.set_page_config(
    page_title="Knowledge Sharing",
    page_icon="📚",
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
    
    .content-box {
        background: rgba(30, 41, 59, 0.6);
        padding: 20px;
        border-radius: 12px;
        border-left: 4px solid #22c55e;
        color: #f0fdf4;
    }
</style>
""", unsafe_allow_html=True)

def generate_pdf(title, author, content_text, sections):
    """Generate PDF document"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
    elements = []
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#22c55e'),
        spaceAfter=12,
        alignment=1
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#86efac'),
        spaceAfter=10,
        spaceBefore=10
    )
    
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['BodyText'],
        fontSize=10,
        textColor=colors.black,
        spaceAfter=8,
        alignment=4
    )
    
    elements.append(Paragraph(title, title_style))
    elements.append(Paragraph(f"By {author}", styles['Normal']))
    elements.append(Spacer(1, 0.3*inch))
    
    elements.append(Paragraph(content_text, body_style))
    elements.append(Spacer(1, 0.2*inch))
    
    for section_title, section_content in sections:
        elements.append(Paragraph(section_title, heading_style))
        elements.append(Paragraph(section_content, body_style))
        elements.append(Spacer(1, 0.1*inch))
    
    doc.build(elements)
    buffer.seek(0)
    return buffer

def create_wheat_pdf():
    """Create Wheat Cultivation Guide PDF"""
    sections = [
        ("Introduction", "Organic wheat cultivation is an environmentally sustainable method that maintains soil health while producing nutritious grains. This guide covers essential practices for successful organic farming."),
        
        ("Soil Preparation", "Prepare soil 3-4 weeks before sowing. Add 5-10 tons of well-decomposed organic matter per hectare. Ensure proper drainage and pH between 6.0-7.5. Use green manuring crops to improve fertility."),
        
        ("Seed Selection", "Use certified organic seeds of recommended varieties like HD2967, PBW343, or WH1105. Seed rate: 100-125 kg/hectare for line sowing, 125-150 kg for broadcasting. Treat seeds with Trichoderma to prevent diseases."),
        
        ("Sowing Time & Method", "Optimal sowing: October to November in north India. Use line sowing at 20cm spacing for better yield. Depth: 4-5cm. Plant population: 30-40 lakhs plants per hectare."),
        
        ("Irrigation Management", "Provide 4-5 irrigations during crop duration. Critical periods: CRI (21-28 DAS), Boot stage (45-60 DAS), Milk stage (70-85 DAS), Dough stage (90-110 DAS). Water requirement: 450-600mm."),
        
        ("Pest & Disease Management", "Common pests: Armyworm, Termites. Use neem spray 5% for control. Diseases: Loose smut, Karnal bunt. Use resistant varieties and treat seeds with copper fungicide. Avoid monoculture."),
        
        ("Harvesting & Yield", "Harvest when grain becomes hard and moisture reduces to 12-14%. Yield: 40-50 quintals/hectare with proper management. Store in cool, dry place with moisture <12%."),
    ]
    
    content = "Organic wheat is not just a crop; it's a commitment to sustainable agriculture and soil health. This comprehensive guide provides practical knowledge for farmers."
    return generate_pdf("Complete Guide to Organic Wheat Cultivation", "Dr. Ramesh Verma", content, sections)

def create_irrigation_pdf():
    """Create Drip Irrigation Setup PDF"""
    sections = [
        ("What is Drip Irrigation", "Drip irrigation delivers water directly to plant root zone through pipes with drippers. Water efficiency: 90-95%. Suitable for all crops. Reduces labor and disease incidence."),
        
        ("Components Required", "Main components: Water source, Pump, Filter, Main line, Sub-main, Laterals, Drippers. Typical system: 1 acre requires 1-2 HP pump, 1000-1200 meters of pipes, 4000-5000 drippers."),
        
        ("System Design", "Calculate water requirement based on crop evapotranspiration. Design line spacing: 60-90cm for vegetables, 120-180cm for fruit trees. Dripper spacing: 30-45cm. Dripper discharge: 2-4 LPH."),
        
        ("Installation Steps", "1. Survey field and plan layout. 2. Lay main line. 3. Connect sub-main lines. 4. Install laterals at calculated spacing. 5. Fix drippers. 6. Install filters and regulators. 7. Test system."),
        
        ("Operation & Maintenance", "Run system in morning hours. Flush system weekly to remove sediment. Check drippers monthly for clogging. Repair leaks immediately. Winterize system if in cold region."),
        
        ("Cost & Benefits", "Installation cost: ₹40,000-60,000/acre. Benefits: 40-50% water saving, 20-30% fertilizer saving, 30% increase in yield, reduced weed growth, improved disease management."),
        
        ("Troubleshooting", "Clogging: Use filters and clean regularly. Uneven water: Check pressure gauges. Low flow: Inspect for leaks. High pressure: Add pressure relief valve. System not working: Check pump and power supply."),
    ]
    
    content = "Learn how to set up and maintain an efficient drip irrigation system for your farm. This step-by-step guide covers everything from planning to operation."
    return generate_pdf("Drip Irrigation Setup - Step by Step", "Ms. Anjali Rao", content, sections)

def create_pest_control_pdf():
    """Create Pest Control Guide PDF"""
    sections = [
        ("Introduction to IPM", "Integrated Pest Management (IPM) combines multiple strategies to control pests sustainably. Uses biological, cultural, and chemical methods when necessary. Reduces pesticide use by 70-80%."),
        
        ("Cultural Practices", "Crop rotation every 2-3 years. Use resistant varieties. Proper plant spacing for air circulation. Remove affected plant parts manually. Maintain field hygiene. Deep plowing to destroy soil pests."),
        
        ("Biological Control", "Use beneficial insects: Ladybug beetles, Lacewings, Parasitic wasps. Release 500-1000 insects per acre. Safe for environment and humans. Most effective in organic farming."),
        
        ("Natural Pest Control Methods", "Neem spray 5%: Mix 50ml neem oil per liter water. Spray 2-3 times at 15-day intervals. Garlic-chili spray: Steep 100g garlic + 50g chili in 1L water. Soap spray for soft-bodied insects."),
        
        ("Common Agricultural Pests", "Armyworm: Yellow striped caterpillar on leaves. Control: Hand-pick, use Bt spray. Aphids: Green/brown soft insects. Control: Neem spray, release ladybugs. Whitefly: Tiny white insects on leaf undersides."),
        
        ("Disease Prevention", "Use disease-free seeds and tools. Sterilize equipment between plots. Avoid overhead watering. Ensure proper spacing. Remove diseased plants immediately. Apply copper/sulfur dust preventively."),
        
        ("Chemical Control (Last Resort)", "Use approved organic pesticides. Follow label instructions strictly. Wear protective equipment. Spray during early morning or evening. Maintain 7-14 day pre-harvest interval."),
    ]
    
    content = "Natural pest control methods are effective, economical, and safe. Learn how to manage agricultural pests without harming the environment or consuming harmful chemicals."
    return generate_pdf("Natural Pest Control Methods That Work", "Dr. Priya Malhotra", content, sections)

st.markdown("""
<div style="background: linear-gradient(135deg, rgba(34, 197, 94, 0.15) 0%, rgba(6, 182, 212, 0.15) 100%); 
            padding: 30px; border-radius: 15px; border: 2px solid rgba(34, 197, 94, 0.3); margin-bottom: 20px;">
    <h1 style="color: #f0fdf4; margin: 0;">📚 Knowledge Sharing Platform</h1>
    <p style="color: #cbd5e1; margin: 5px 0 0 0;">Learn, Share & Grow Together</p>
</div>
""", unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">📖 Total Resources</div>
    <div style="font-size: 1.8rem; color: #86efac; font-weight: 700;">1,247</div>
    <div style="color: #f0fdf4; font-size: 0.8rem;">+89 this week</div></div>""", unsafe_allow_html=True)
with col2:
    st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">➕ Your Contributions</div>
    <div style="font-size: 1.8rem; color: #86efac; font-weight: 700;">12</div>
    <div style="color: #f0fdf4; font-size: 0.8rem;">5 this month</div></div>""", unsafe_allow_html=True)
with col3:
    st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">💾 Bookmarks</div>
    <div style="font-size: 1.8rem; color: #86efac; font-weight: 700;">34</div>
    <div style="color: #f0fdf4; font-size: 0.8rem;">Personal library</div></div>""", unsafe_allow_html=True)
with col4:
    st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">🏆 Learning Points</div>
    <div style="font-size: 1.8rem; color: #86efac; font-weight: 700;">580</div>
    <div style="color: #f0fdf4; font-size: 0.8rem;">Expert level</div></div>""", unsafe_allow_html=True)

st.divider()

tab1, tab2, tab3, tab4 = st.tabs(["📖 Browse Library", "➕ Share Knowledge", "💾 My Library", "📊 Analytics"])

with tab1:
    st.markdown("### 📖 Knowledge Library")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        content_type = st.selectbox("Type", ["All", "Articles", "Guides", "Videos", "Case Studies", "Research"])
    with col2:
        category = st.selectbox("Category", ["All", "Crop Management", "Pest Control", "Irrigation", "Soil Health", "Equipment"])
    with col3:
        sort_by = st.selectbox("Sort", ["Most Popular", "Latest", "Most Helpful", "Trending"])
    
    st.divider()
    
    st.markdown("#### ⭐ Featured Content")
    
    featured_items = [
        {
            "title": "Complete Guide to Organic Wheat Cultivation",
            "type": "📄 Guide",
            "author": "Dr. Ramesh Verma",
            "reads": "2.4K",
            "rating": "4.9 ⭐",
            "time": "45 min read",
            "description": "Learn everything about organic wheat farming from soil preparation to harvesting. Includes best practices, seed selection, irrigation, and pest management.",
            "pdf_func": create_wheat_pdf
        },
        {
            "title": "Drip Irrigation Setup - Step by Step",
            "type": "🎥 Video",
            "author": "Ms. Anjali Rao",
            "views": "5.6K",
            "rating": "4.8 ⭐",
            "duration": "18 min",
            "description": "Complete guide to setting up and maintaining drip irrigation systems. Covers design, installation, operation, and troubleshooting.",
            "pdf_func": create_irrigation_pdf
        },
        {
            "title": "Natural Pest Control Methods That Work",
            "type": "📄 Article",
            "author": "Dr. Priya Malhotra",
            "reads": "3.2K",
            "rating": "5.0 ⭐",
            "time": "20 min read",
            "description": "Discover effective natural pest control methods without using harmful chemicals. Learn about beneficial insects, organic sprays, and IPM techniques.",
            "pdf_func": create_pest_control_pdf
        }
    ]
    
    for idx, item in enumerate(featured_items):
        title_text = f"{item['type']} {item['title']} ({item['rating']})"
        with st.expander(title_text, expanded=False):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"**Author:** {item['author']}")
                if 'reads' in item:
                    st.caption(f"📖 {item['reads']} reads · ⏱️ {item['time']}")
                else:
                    st.caption(f"👁️ {item['views']} views · ⏱️ {item['duration']}")
                
                st.markdown(f"**{item['description']}**")
            
            st.divider()
            
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("📖 Read Full Content", key=f"read_{idx}"):
                    st.info("Content loaded - see below")
                    st.markdown(f"""
                    <div class="content-box">
                        <h3>{item['title']}</h3>
                        <p><strong>By {item['author']}</strong></p>
                        <p>{item['description']}</p>
                    </div>
                    """, unsafe_allow_html=True)
            
            with col2:
                pdf_buffer = item['pdf_func']()
                st.download_button(
                    label="📥 Download PDF",
                    data=pdf_buffer,
                    file_name=f"{item['title']}.pdf",
                    mime="application/pdf",
                    key=f"download_{idx}"
                )
            
            with col3:
                if st.button("🔖 Save", key=f"save_{idx}"):
                    st.success("✅ Saved to library!")

with tab2:
    st.markdown("### ➕ Share Your Knowledge")
    
    content_type = st.radio("Content Type", ["📄 Article", "📝 Guide", "💡 Tip", "📊 Case Study"], horizontal=True)
    
    title = st.text_input("Title *", placeholder="Give your content a catchy title")
    category = st.selectbox("Category *", ["Crop Management", "Pest Control", "Irrigation", "Soil Health", "Equipment", "Market", "General"])
    
    content = st.text_area("Content *", placeholder="Share your knowledge, experience, and insights...", height=300)
    
    col1, col2 = st.columns(2)
    with col1:
        tags = st.text_input("Tags", placeholder="e.g., wheat, organic, irrigation")
        language = st.selectbox("Language", ["English", "Hindi", "Punjabi", "Marathi"])
    with col2:
        difficulty = st.selectbox("Difficulty Level", ["Beginner", "Intermediate", "Advanced"])
        upload_images = st.file_uploader("Add Images", type=['jpg', 'png'], accept_multiple_files=True)
    
    st.divider()
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("📤 Publish", type="primary", use_container_width=True):
            st.success("✅ Knowledge shared successfully! +50 learning points earned!")
    with col2:
        if st.button("📋 Save Draft", use_container_width=True):
            st.info("Draft saved to your library")

with tab3:
    st.markdown("### 💾 Your Personal Library")
    
    my_content = st.radio("Show", ["Saved Items", "My Contributions", "Recently Viewed"], horizontal=True)
    
    if my_content == "Saved Items":
        st.markdown("#### 📖 Saved Articles & Guides")
        saved_df = pd.DataFrame({
            'Title': ['Organic Wheat Guide', 'Drip Irrigation Video', 'Pest Control Article', 'Soil Testing Methods'],
            'Type': ['Guide', 'Video', 'Article', 'Guide'],
            'Author': ['Dr. Ramesh', 'Ms. Anjali', 'Dr. Priya', 'Dr. Suresh'],
            'Saved On': ['Oct 25', 'Oct 23', 'Oct 20', 'Oct 18'],
            'Progress': ['100%', '60%', '100%', '45%']
        })
        st.dataframe(saved_df, use_container_width=True, hide_index=True)
    
    elif my_content == "My Contributions":
        st.markdown("#### ✍️ Your Shared Knowledge")
        contrib_df = pd.DataFrame({
            'Title': ['Water Management Tips', 'Fertilizer Selection Guide', 'Crop Rotation Strategy'],
            'Type': ['Tip', 'Guide', 'Article'],
            'Published': ['Oct 15', 'Oct 10', 'Oct 5'],
            'Views': [245, 512, 389],
            'Helpful': ['24 ❤️', '48 ❤️', '32 ❤️']
        })
        st.dataframe(contrib_df, use_container_width=True, hide_index=True)
    
    else:
        st.markdown("#### 👀 Recently Viewed")
        recent_df = pd.DataFrame({
            'Title': ['Drip Irrigation Video', 'Organic Farming Guide', 'Pest Identification'],
            'Type': ['Video', 'Guide', 'Article'],
            'Viewed': ['Today 2:30 PM', 'Yesterday 10:15 AM', '2 days ago'],
            'Duration': ['18 min', '45 min', '25 min']
        })
        st.dataframe(recent_df, use_container_width=True, hide_index=True)

with tab4:
    st.markdown("### 📊 Learning Analytics")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">⏱️ Total Reading Time</div>
        <div style="font-size: 1.5rem; color: #86efac; font-weight: 700;">24 hrs</div></div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">✅ Completed Resources</div>
        <div style="font-size: 1.5rem; color: #86efac; font-weight: 700;">45</div></div>""", unsafe_allow_html=True)
    with col3:
        st.markdown("""<div class="metric-card"><div style="color: #cbd5e1;">🔥 Learning Streak</div>
        <div style="font-size: 1.5rem; color: #86efac; font-weight: 700;">12 days</div></div>""", unsafe_allow_html=True)
    
    st.divider()
    
    st.markdown("#### 📈 Learning Progress")
    
    import plotly.graph_objects as go
    
    categories = ['Articles', 'Guides', 'Videos', 'Case Studies', 'Tips']
    completed = [12, 8, 5, 3, 17]
    
    fig = go.Figure()
    fig.add_trace(go.Bar(x=categories, y=completed, marker_color='#22c55e', text=completed, textposition='outside'))
    fig.update_layout(xaxis_title="Resource Type", yaxis_title="Completed", height=350,
                     paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0.1)')
    st.plotly_chart(fig, use_container_width=True)

with st.sidebar:
    st.markdown("### 📚 Knowledge Sharing")
    st.info("✅ Learn from experts\n✅ Share your knowledge\n✅ Download PDFs\n✅ Earn learning points")

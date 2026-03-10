"""
Theme Manager for Smart Agriculture Assistant
Dark mode and custom theme support
"""

import streamlit as st
import json
import os

class ThemeManager:
    """Manage application themes"""
    
    def __init__(self):
        self.themes = {
            'light': {
                'name': 'Light Mode',
                'primary_color': '#667eea',
                'background_color': '#ffffff',
                'secondary_background_color': '#f0f2f6',
                'text_color': '#262730',
                'font': 'sans-serif'
            },
            'dark': {
                'name': 'Dark Mode',
                'primary_color': '#667eea',
                'background_color': '#0e1117',
                'secondary_background_color': '#262730',
                'text_color': '#fafafa',
                'font': 'sans-serif'
            },
            'agriculture': {
                'name': 'Agriculture Theme',
                'primary_color': '#10b981',
                'background_color': '#f0fdf4',
                'secondary_background_color': '#dcfce7',
                'text_color': '#14532d',
                'font': 'sans-serif'
            },
            'sunset': {
                'name': 'Sunset Theme',
                'primary_color': '#f59e0b',
                'background_color': '#fffbeb',
                'secondary_background_color': '#fef3c7',
                'text_color': '#78350f',
                'font': 'sans-serif'
            }
        }
    
    def get_current_theme(self):
        """Get current active theme"""
        return st.session_state.get('theme', 'light')
    
    def set_theme(self, theme_name):
        """Set active theme"""
        if theme_name in self.themes:
            st.session_state.theme = theme_name
            return True
        return False
    
    def apply_theme(self, theme_name=None):
        """Apply theme CSS"""
        if theme_name is None:
            theme_name = self.get_current_theme()
        
        theme = self.themes.get(theme_name, self.themes['light'])
        
        # Generate CSS based on theme
        css = f"""
        <style>
            /* Main theme colors */
            :root {{
                --primary-color: {theme['primary_color']};
                --background-color: {theme['background_color']};
                --secondary-bg: {theme['secondary_background_color']};
                --text-color: {theme['text_color']};
            }}
            
            /* Apply to main elements */
            .main {{
                background-color: {theme['background_color']};
                color: {theme['text_color']};
            }}
            
            /* Sidebar styling */
            section[data-testid="stSidebar"] {{
                background-color: {theme['secondary_background_color']};
            }}
            
            section[data-testid="stSidebar"] .element-container {{
                color: {theme['text_color']};
            }}
            
            /* Card styling for dark mode */
            .stCard {{
                background-color: {theme['secondary_background_color']};
                color: {theme['text_color']};
            }}
            
            /* Metric styling */
            div[data-testid="stMetricValue"] {{
                color: {theme['text_color']};
            }}
            
            /* Button styling */
            .stButton button {{
                background-color: {theme['primary_color']};
                color: white;
            }}
            
            /* Input fields */
            input, textarea, select {{
                background-color: {theme['secondary_background_color']} !important;
                color: {theme['text_color']} !important;
            }}
            
            /* Headers */
            h1, h2, h3, h4, h5, h6 {{
                color: {theme['text_color']};
            }}
            
            /* Links */
            a {{
                color: {theme['primary_color']};
            }}
            
            /* Tables */
            .dataframe {{
                background-color: {theme['secondary_background_color']};
                color: {theme['text_color']};
            }}
            
            /* Expander */
            .streamlit-expanderHeader {{
                background-color: {theme['secondary_background_color']};
                color: {theme['text_color']};
            }}
            
            /* Code blocks */
            code {{
                background-color: {theme['secondary_background_color']};
                color: {theme['text_color']};
            }}
            
            /* Smooth transitions */
            * {{
                transition: background-color 0.3s ease, color 0.3s ease;
            }}
        </style>
        """
        
        st.markdown(css, unsafe_allow_html=True)
    
    def get_theme_preview(self, theme_name):
        """Get theme preview card"""
        theme = self.themes.get(theme_name, self.themes['light'])
        
        return f"""
        <div style='
            background: {theme['background_color']};
            padding: 1rem;
            border-radius: 10px;
            border: 2px solid {theme['primary_color']};
            text-align: center;
        '>
            <div style='
                color: {theme['text_color']};
                font-weight: bold;
                margin-bottom: 0.5rem;
            '>{theme['name']}</div>
            <div style='display: flex; justify-content: space-around; margin-top: 0.5rem;'>
                <div style='
                    width: 30px;
                    height: 30px;
                    border-radius: 50%;
                    background: {theme['primary_color']};
                '></div>
                <div style='
                    width: 30px;
                    height: 30px;
                    border-radius: 50%;
                    background: {theme['background_color']};
                    border: 2px solid {theme['text_color']};
                '></div>
                <div style='
                    width: 30px;
                    height: 30px;
                    border-radius: 50%;
                    background: {theme['secondary_background_color']};
                '></div>
            </div>
        </div>
        """


def show_theme_selector():
    """Display theme selector widget"""
    tm = ThemeManager()
    
    st.markdown("### 🎨 Theme Settings")
    
    current_theme = tm.get_current_theme()
    
    # Theme previews
    cols = st.columns(4)
    
    for idx, (theme_key, theme_data) in enumerate(tm.themes.items()):
        with cols[idx]:
            st.markdown(tm.get_theme_preview(theme_key), unsafe_allow_html=True)
            
            is_active = (theme_key == current_theme)
            button_label = "✓ Active" if is_active else "Apply"
            button_type = "primary" if is_active else "secondary"
            
            if st.button(button_label, key=f"theme_{theme_key}", 
                        use_container_width=True, type=button_type, 
                        disabled=is_active):
                tm.set_theme(theme_key)
                st.success(f"✅ {theme_data['name']} applied!")
                st.rerun()
    
    # Auto dark mode
    st.markdown("---")
    st.markdown("### 🌓 Auto Dark Mode")
    
    auto_dark = st.checkbox("Enable Auto Dark Mode (6 PM - 6 AM)", 
                            value=st.session_state.get('auto_dark_mode', False))
    
    if auto_dark != st.session_state.get('auto_dark_mode', False):
        st.session_state.auto_dark_mode = auto_dark
        if auto_dark:
            st.info("✅ Auto dark mode enabled")
        else:
            st.info("❌ Auto dark mode disabled")


def apply_auto_dark_mode():
    """Automatically switch to dark mode based on time"""
    if st.session_state.get('auto_dark_mode', False):
        from datetime import datetime
        current_hour = datetime.now().hour
        
        # Dark mode between 6 PM (18) and 6 AM (6)
        if 18 <= current_hour or current_hour < 6:
            if st.session_state.get('theme') != 'dark':
                st.session_state.theme = 'dark'
        else:
            if st.session_state.get('theme') == 'dark':
                st.session_state.theme = 'light'


def show_compact_theme_toggle():
    """Compact theme toggle for sidebar"""
    tm = ThemeManager()
    current_theme = tm.get_current_theme()
    
    if current_theme == 'dark':
        icon = "☀️"
        new_theme = 'light'
        label = "Light Mode"
    else:
        icon = "🌙"
        new_theme = 'dark'
        label = "Dark Mode"
    
    if st.button(f"{icon} {label}", use_container_width=True, key="theme_toggle"):
        tm.set_theme(new_theme)
        st.rerun()


# Initialize theme on app start
def init_theme():
    """Initialize theme system"""
    if 'theme' not in st.session_state:
        st.session_state.theme = 'light'
    
    if 'auto_dark_mode' not in st.session_state:
        st.session_state.auto_dark_mode = False
    
    # Apply auto dark mode if enabled
    apply_auto_dark_mode()
    
    # Apply current theme
    tm = ThemeManager()
    tm.apply_theme()

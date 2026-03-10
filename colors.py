# FILE: config/colors.py
# Theme color configuration

DARK_THEME = {
    'bg_primary': '#0f172a',
    'bg_secondary': '#1e293b',
    'bg_tertiary': '#0f4c3a',
    'text_primary': '#f0fdf4',
    'text_secondary': '#cbd5e1',
    'text_tertiary': '#94a3b8',
    'accent_primary': '#22c55e',
    'accent_secondary': '#06b6d4',
    'error': '#ef4444',
    'warning': '#f59e0b',
    'success': '#10b981',
    'info': '#3b82f6',
}

LIGHT_THEME = {
    'bg_primary': '#ffffff',
    'bg_secondary': '#f8fafc',
    'text_primary': '#0f172a',
    'text_secondary': '#475569',
    'accent_primary': '#16a34a',
}

def get_theme_css(theme='dark', language='en'):
    direction = 'rtl' if language == 'ar' else 'ltr'
    colors = DARK_THEME if theme == 'dark' else LIGHT_THEME
    
    css = f'''
    <style>
        :root {{
            --text-primary: {colors['text_primary']};
            --text-secondary: {colors.get('text_secondary', '#cbd5e1')};
            --bg-primary: {colors['bg_primary']};
            --bg-secondary: {colors['bg_secondary']};
            --accent: {colors['accent_primary']};
        }}
        
        html, body {{
            direction: {direction};
            text-align: {'right' if direction == 'rtl' else 'left'};
        }}
        
        [data-testid="stAppViewContainer"] {{
            direction: {direction};
            background: linear-gradient(135deg, {colors['bg_primary']} 0%, {colors['bg_secondary']} 100%);
            color: {colors['text_primary']};
        }}
        
        h1, h2, h3, h4, h5, h6 {{
            color: {colors['text_primary']} !important;
        }}
        
        p, span, div {{
            color: {colors['text_primary']};
        }}
        
        .stButton > button {{
            background: linear-gradient(135deg, {colors['accent_primary']}, #16a34a) !important;
            color: white !important;
            border: none !important;
            border-radius: 10px !important;
        }}
    </style>
    '''
    return css

# FILE: utils/i18n_enhanced.py
# Enhanced Internationalization Module with Arabic & RTL Support
# Replace your current i18n.py with this

import streamlit as st

class I18n:
    """Multi-language support system with RTL"""
    
    def __init__(self):
        self.translations = self.load_translations()
        self.current_language = self.get_user_language()
    
    def load_translations(self):
        """Load all language translations"""
        return {
            'en': {
                # ===== Common =====
                'app_name': 'Smart Agriculture Assistant',
                'welcome': 'Welcome',
                'login': 'Login',
                'logout': 'Logout',
                'register': 'Register',
                'username': 'Username',
                'password': 'Password',
                'email': 'Email',
                'submit': 'Submit',
                'cancel': 'Cancel',
                'save': 'Save',
                'delete': 'Delete',
                'edit': 'Edit',
                'search': 'Search',
                'filter': 'Filter',
                'export': 'Export',
                'import': 'Import',
                'back': 'Back',
                'next': 'Next',
                'previous': 'Previous',
                'loading': 'Loading...',
                'success': 'Success!',
                'error': 'Error',
                'warning': 'Warning',
                
                # ===== Navigation =====
                'home': 'Home',
                'dashboard': 'Dashboard',
                'profile': 'Profile',
                'settings': 'Settings',
                'help': 'Help',
                'logout_confirm': 'Are you sure you want to logout?',
                
                # ===== Features =====
                'weather': 'Weather Forecast',
                'crop_recommendation': 'Crop Recommendation',
                'disease_detection': 'Disease Detection',
                'yield_prediction': 'Yield Prediction',
                'market_prices': 'Market Prices',
                'irrigation': 'Irrigation Scheduler',
                'finance': 'Finance Tracker',
                'chat_assistant': 'AI Chat Assistant',
                'sensors': 'Sensor Monitoring',
                'reports': 'Reports',
                'analytics': 'Analytics',
                
                # ===== Weather =====
                'temperature': 'Temperature',
                'humidity': 'Humidity',
                'rainfall': 'Rainfall',
                'wind_speed': 'Wind Speed',
                'forecast': 'Forecast',
                'current_weather': 'Current Weather',
                
                # ===== Farming =====
                'crop': 'Crop',
                'soil': 'Soil',
                'water': 'Water',
                'fertilizer': 'Fertilizer',
                'pesticide': 'Pesticide',
                'harvest': 'Harvest',
                'planting': 'Planting',
                'farm_size': 'Farm Size',
                'location': 'Location',
                
                # ===== Messages =====
                'login_success': 'Login successful!',
                'login_failed': 'Invalid credentials',
                'register_success': 'Registration successful!',
                'update_success': 'Updated successfully!',
                'delete_success': 'Deleted successfully!',
                'error_occurred': 'An error occurred',
                'access_denied': 'Access Denied',
                'permission_required': 'Permission Required',
                
                # ===== Chat & Support =====
                'ask_question': 'Ask me anything about farming...',
                'quick_questions': 'Quick Questions',
                'send_message': 'Send Message',
                'clear_chat': 'Clear Chat',
                
                # ===== Reports =====
                'generate_report': 'Generate Report',
                'download_report': 'Download Report',
                'report_title': 'Report Title',
                'report_period': 'Report Period',
                
                # ===== Admin =====
                'admin_panel': 'Admin Panel',
                'user_management': 'User Management',
                'system_settings': 'System Settings',
                'activity_logs': 'Activity Logs',
                'total_users': 'Total Users',
                'active_users': 'Active Users',
                'user_role': 'User Role',
                'farmer': 'Farmer',
                'admin': 'Admin',
                'moderator': 'Moderator',
                'viewer': 'Viewer',
            },
            
            'ar': {  # Arabic - Complete translations
                # ===== Common =====
                'app_name': 'مساعد الزراعة الذكية',
                'welcome': 'مرحبا',
                'login': 'تسجيل الدخول',
                'logout': 'تسجيل الخروج',
                'register': 'التسجيل',
                'username': 'اسم المستخدم',
                'password': 'كلمة المرور',
                'email': 'البريد الإلكتروني',
                'submit': 'إرسال',
                'cancel': 'إلغاء',
                'save': 'حفظ',
                'delete': 'حذف',
                'edit': 'تعديل',
                'search': 'بحث',
                'filter': 'تصفية',
                'export': 'تصدير',
                'import': 'استيراد',
                'back': 'رجوع',
                'next': 'التالي',
                'previous': 'السابق',
                'loading': 'جاري التحميل...',
                'success': 'نجاح!',
                'error': 'خطأ',
                'warning': 'تحذير',
                
                # ===== Navigation =====
                'home': 'الصفحة الرئيسية',
                'dashboard': 'لوحة التحكم',
                'profile': 'الملف الشخصي',
                'settings': 'الإعدادات',
                'help': 'المساعدة',
                'logout_confirm': 'هل أنت متأكد من رغبتك في تسجيل الخروج؟',
                
                # ===== Features =====
                'weather': 'توقعات الطقس',
                'crop_recommendation': 'توصيات المحاصيل',
                'disease_detection': 'الكشف عن الأمراض',
                'yield_prediction': 'التنبؤ بالمحصول',
                'market_prices': 'أسعار السوق',
                'irrigation': 'جدول الري',
                'finance': 'متتبع المالية',
                'chat_assistant': 'مساعد الدردشة الذكي',
                'sensors': 'مراقبة المستشعرات',
                'reports': 'التقارير',
                'analytics': 'التحليلات',
                
                # ===== Weather =====
                'temperature': 'درجة الحرارة',
                'humidity': 'الرطوبة',
                'rainfall': 'الأمطار',
                'wind_speed': 'سرعة الريح',
                'forecast': 'التنبؤ',
                'current_weather': 'الطقس الحالي',
                
                # ===== Farming =====
                'crop': 'المحصول',
                'soil': 'التربة',
                'water': 'الماء',
                'fertilizer': 'السماد',
                'pesticide': 'المبيدات',
                'harvest': 'الحصاد',
                'planting': 'الزراعة',
                'farm_size': 'حجم المزرعة',
                'location': 'الموقع',
                
                # ===== Messages =====
                'login_success': 'تم تسجيل الدخول بنجاح!',
                'login_failed': 'بيانات اعتماد غير صحيحة',
                'register_success': 'تم التسجيل بنجاح!',
                'update_success': 'تم التحديث بنجاح!',
                'delete_success': 'تم الحذف بنجاح!',
                'error_occurred': 'حدث خطأ',
                'access_denied': 'تم رفض الوصول',
                'permission_required': 'مطلوب إذن',
                
                # ===== Chat & Support =====
                'ask_question': 'اسأل عن أي شيء يتعلق بالزراعة...',
                'quick_questions': 'أسئلة سريعة',
                'send_message': 'إرسال الرسالة',
                'clear_chat': 'مسح الدردشة',
                
                # ===== Reports =====
                'generate_report': 'إنشاء تقرير',
                'download_report': 'تحميل التقرير',
                'report_title': 'عنوان التقرير',
                'report_period': 'فترة التقرير',
                
                # ===== Admin =====
                'admin_panel': 'لوحة المسؤول',
                'user_management': 'إدارة المستخدمين',
                'system_settings': 'إعدادات النظام',
                'activity_logs': 'سجلات النشاط',
                'total_users': 'إجمالي المستخدمين',
                'active_users': 'المستخدمون النشطون',
                'user_role': 'دور المستخدم',
                'farmer': 'مزارع',
                'admin': 'مسؤول',
                'moderator': 'مشرف',
                'viewer': 'المشاهد',
            },
            
            'hi': {  # Hindi
                'app_name': 'स्मार्ट कृषि सहायक',
                'welcome': 'स्वागत है',
                'login': 'लॉगिन करें',
                'logout': 'लॉगआउट',
                'register': 'पंजीकरण करें',
                'username': 'उपयोगकर्ता नाम',
                'password': 'पासवर्ड',
                'email': 'ईमेल',
                'home': 'होम',
                'dashboard': 'डैशबोर्ड',
                'weather': 'मौसम पूर्वानुमान',
                'crop_recommendation': 'फसल सिफारिश',
                'disease_detection': 'रोग पहचान',
                'chat_assistant': 'एआई चैट सहायक',
                'success': 'सफलता!',
                'error': 'त्रुटि',
                'loading': 'लोड हो रहा है...',
            },
            
            'ta': {  # Tamil
                'app_name': 'ஸ்மார்ட் விவசாய உதவியாளர்',
                'welcome': 'வரவேற்கிறோம்',
                'login': 'உள்நுழைய',
                'logout': 'வெளியேறு',
                'register': 'பதிவு செய்ய',
                'username': 'பயனர் பெயர்',
                'password': 'கடவுச்சொல்',
                'email': 'மின்னஞ்சல்',
                'home': 'முகப்பு',
                'dashboard': 'டாஷ்போர்டு',
                'weather': 'வானிலை முன்னறிவிப்பு',
                'crop_recommendation': 'பயிர் பரிந்துரை',
                'disease_detection': 'நோய் கண்டறிதல்',
                'chat_assistant': 'AI அரட்டை உதவியாளர்',
                'success': 'வெற்றி!',
                'error': 'பிழை',
            },
            
            'te': {  # Telugu
                'app_name': 'స్మార్ట్ వ్యవసాయ సహాయకుడు',
                'welcome': 'స్వాగతం',
                'login': 'లాగిన్',
                'logout': 'లాగ్అవుట్',
                'register': 'రిజిస్టర్',
                'username': 'వినియోగదారు పేరు',
                'password': 'పాస్‌వర్డ్',
                'email': 'ఇమెయిల్',
                'home': 'హోమ్',
                'dashboard': 'డాష్‌బోర్డ్',
                'weather': 'వాతావరణ అంచనా',
                'crop_recommendation': 'పంట సిఫార్సు',
                'disease_detection': 'వ్యాధి గుర్తింపు',
                'chat_assistant': 'AI చాట్ సహాయకుడు',
                'success': 'సఫలమైనది!',
                'error': 'లోపం',
            },
            
            'ml': {  # Malayalam
                'app_name': 'സ്മാർട്ട് അഗ്രികൾച്ചർ അസിസ്റ്റന്റ്',
                'welcome': 'സ്വാഗതം',
                'login': 'ലോഗിൻ',
                'logout': 'ലോഗൗട്ട്',
                'register': 'രജിസ്റ്റർ',
                'username': 'ഉപയോക്തൃനാമം',
                'password': 'പാസ്‌വേഡ്',
                'email': 'ഇമെയിൽ',
                'home': 'ഹോം',
                'dashboard': 'ഡാഷ്‌ബോർഡ്',
                'weather': 'കാലാവസ്ഥ പ്രവചനം',
                'crop_recommendation': 'വിള ശുപാർശ',
                'disease_detection': 'രോഗനിർണയം',
                'chat_assistant': 'AI ചാറ്റ് അസിസ്റ്റന്റ്',
                'success': 'വിജയം!',
                'error': 'പിശക്',
            }
        }
    
    def get_user_language(self):
        """Get current user's language preference"""
        if 'user_data' in st.session_state and st.session_state.user_data:
            return st.session_state.user_data.get('preferences', {}).get('language', 'en')
        return st.session_state.get('language', 'en')
    
    def t(self, key, lang=None):
        """Translate a key to current or specified language"""
        if lang is None:
            lang = self.current_language
        
        translation = self.translations.get(lang, {}).get(key, None)
        
        # Fallback to English if not found
        if translation is None:
            translation = self.translations['en'].get(key, key)
        
        return translation
    
    def set_language(self, lang):
        """Set current language"""
        if lang in self.translations:
            self.current_language = lang
            st.session_state.language = lang
            return True
        return False
    
    def get_available_languages(self):
        """Get list of available languages"""
        return {
            'en': '🇬🇧 English',
            'ar': '🇸🇦 العربية (Arabic)',
            'hi': '🇮🇳 हिंदी (Hindi)',
            'ta': '🇮🇳 தமிழ் (Tamil)',
            'te': '🇮🇳 తెలుగు (Telugu)',
            'ml': '🇮🇳 മലയാളം (Malayalam)'
        }
    
    def get_text_direction(self, language=None):
        """Get text direction (ltr or rtl)"""
        if language is None:
            language = self.current_language
        return 'rtl' if language == 'ar' else 'ltr'
    
    def get_rtl_css(self):
        """Get CSS adjustments for RTL languages"""
        if self.current_language == 'ar':
            return """
            <style>
                html, body, [data-testid="stAppViewContainer"] {
                    direction: rtl;
                    text-align: right;
                }
                [data-testid="stSidebar"] {
                    margin-left: auto;
                    margin-right: 0;
                }
                .stButton, .stTextInput, .stTextArea {
                    direction: rtl;
                }
            </style>
            """
        return ""


# Global translator instance
_i18n = None

def get_translator():
    """Get or create translator instance"""
    global _i18n
    if _i18n is None:
        _i18n = I18n()
    return _i18n

def t(key, lang=None):
    """Quick translation function"""
    return get_translator().t(key, lang)

def show_language_selector():
    """Display language selector widget"""
    i18n = get_translator()
    languages = i18n.get_available_languages()
    
    current_lang = i18n.current_language
    lang_names = list(languages.values())
    lang_codes = list(languages.keys())
    
    try:
        current_index = lang_codes.index(current_lang)
    except ValueError:
        current_index = 0
    
    selected = st.selectbox(
        "🌍 " + i18n.t('app_name'),
        lang_names,
        index=current_index,
        key="language_selector"
    )
    
    selected_code = lang_codes[lang_names.index(selected)]
    
    if selected_code != current_lang:
        i18n.set_language(selected_code)
        st.rerun()
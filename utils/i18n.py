# FILE: utils/i18n.py
# COMPLETE CORE TRANSLATION SYSTEM WITH PAGE LOADING

import streamlit as st

class Translator:
    """Core translation system with modular page support"""
    
    def __init__(self):
        self.current_language = 'en'
        self.translations = {}
        self.load_core_translations()
    
    def load_core_translations(self):
        """Load only common/core translations"""
        self.translations = {
            'en': {
                # Common
                'app_name': 'Smart Agriculture Assistant',
                'welcome': 'Welcome',
                'home': 'Home',
                'login': 'Login',
                'logout': 'Logout',
                'register': 'Register',
                'submit': 'Submit',
                'cancel': 'Cancel',
                'save': 'Save',
                'back': 'Back',
                'please_login': 'Please login to access all features',
                'login_success': '✅ Login successful!',
                'logout_success': '✅ Logged out!',
                'error': '❌ Error',
                'success': '✅ Success',
            },
            'ar': {
                'app_name': 'مساعد الزراعة الذكية',
                'welcome': 'مرحبا',
                'home': 'الصفحة الرئيسية',
                'login': 'تسجيل الدخول',
                'logout': 'تسجيل الخروج',
                'register': 'التسجيل',
                'submit': 'إرسال',
                'cancel': 'إلغاء',
                'save': 'حفظ',
                'back': 'رجوع',
                'please_login': 'الرجاء تسجيل الدخول',
                'login_success': '✅ تم تسجيل الدخول!',
                'logout_success': '✅ تم تسجيل الخروج!',
                'error': '❌ خطأ',
                'success': '✅ نجاح',
            },
            'hi': {
                'app_name': 'स्मार्ट कृषि सहायक',
                'welcome': 'स्वागत है',
                'home': 'होम',
                'login': 'लॉगिन करें',
                'logout': 'लॉगआउट',
                'register': 'पंजीकरण करें',
                'submit': 'जमा करें',
                'cancel': 'रद्द करें',
                'save': 'सहेजें',
                'back': 'पीछे',
                'please_login': 'कृपया लॉगिन करें',
                'login_success': '✅ लॉगिन सफल!',
                'logout_success': '✅ लॉगआउट हुआ!',
                'error': '❌ त्रुटि',
                'success': '✅ सफलता',
            },
            'ta': {
                'app_name': 'ஸ்மார்ட் விவசாய உதவியாளர்',
                'welcome': 'வரவேற்கிறோம்',
                'home': 'முகப்பு',
                'login': 'உள்நுழைய',
                'logout': 'வெளியேறு',
                'register': 'பதிவு செய்ய',
                'submit': 'சமர்ப்பிக்கவும்',
                'cancel': 'ரத்து செய்',
                'save': 'சேமி',
                'back': 'பின்',
                'please_login': 'உள்நுழையவும்',
                'login_success': '✅ உள்நுழைவு வெற்றி!',
                'logout_success': '✅ வெளியேறினோம்!',
                'error': '❌ பிழை',
                'success': '✅ வெற்றி',
            },
            'ml': {
                'app_name': 'സ്മാർട്ട് അഗ്രികൾച്ചർ അസിസ്റ്റന്റ്',
                'welcome': 'സ്വാഗതം',
                'home': 'ഹോം',
                'login': 'ലോഗിൻ',
                'logout': 'ലോഗൗട്ട്',
                'register': 'രജിസ്റ്റർ',
                'submit': 'സമർപ്പിക്കുക',
                'cancel': 'റദ്ദാക്കുക',
                'save': 'സേവ് ചെയ്യുക',
                'back': 'തിരികെ',
                'please_login': 'ലോഗിൻ ചെയ്യുക',
                'login_success': '✅ ലോഗിൻ വിജയകരം!',
                'logout_success': '✅ ലോഗൗട്ട് ചെയ്തു!',
                'error': '❌ പിശക്',
                'success': '✅ വിജയം',
            }
        }
    
    def load_page_translations(self, page_name):
        """Load translations for specific page"""
        try:
            module_name = f"translations.{page_name}"
            module = __import__(module_name, fromlist=['TRANSLATIONS'])
            page_translations = module.TRANSLATIONS
            
            # Merge page translations with core
            for lang in page_translations:
                if lang in self.translations:
                    self.translations[lang].update(page_translations[lang])
                else:
                    self.translations[lang] = page_translations[lang]
        except ImportError as e:
            print(f"Warning: Could not load translations for '{page_name}': {e}")
            pass  # Page translations not found, use core only
        except Exception as e:
            print(f"Error loading translations for '{page_name}': {e}")
            pass
    
    def t(self, key):
        """Get translation for key"""
        if key in self.translations.get(self.current_language, {}):
            return self.translations[self.current_language][key]
        elif key in self.translations.get('en', {}):
            return self.translations['en'][key]
        else:
            return key
    
    def set_language(self, lang):
        """Set current language"""
        if lang in ['en', 'ar', 'hi', 'ta', 'ml']:
            self.current_language = lang
            st.session_state.language = lang
    
    def get_available_languages(self):
        """Get list of available languages"""
        return {
            'en': '🇬🇧 English',
            'ar': '🇸🇦 العربية',
            'hi': '🇮🇳 हिंदी',
            'ta': '🇮🇳 தமிழ்',
            'ml': '🇮🇳 മലയാളം',
        }


_translator = None

def get_translator():
    """Get or create translator"""
    global _translator
    if _translator is None:
        _translator = Translator()
        if 'language' in st.session_state:
            _translator.set_language(st.session_state.language)
    return _translator

def t(key):
    """Quick translation function"""
    return get_translator().t(key)

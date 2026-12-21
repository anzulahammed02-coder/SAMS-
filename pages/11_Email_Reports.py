import streamlit as st
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import pandas as pd
from datetime import datetime, timedelta
import plotly.graph_objects as go
import json
import os

st.set_page_config(page_title="Email Reports", page_icon="📧", layout="wide")

# --- audit C5: authentication required for this page ---
from utils.auth_guard import require_login
require_login()

st.title("📧 Automated Email Reports")
st.markdown("Configure and send automated reports to your email")

# Initialize session state variables
if 'email_settings' not in st.session_state:
    st.session_state.email_settings = {
        'sender_email': '',
        'sender_password': os.environ.get('SAMS_REPORT_SMTP_PASSWORD', ''),
        'recipient_email': '',
        'smtp_server': 'smtp.gmail.com',
        'smtp_port': 587
    }

if 'report_schedule' not in st.session_state:
    st.session_state.report_schedule = {
        'frequency': 'Weekly',
        'day': 'Monday',
        'time': '09:00'
    }

if 'email_history' not in st.session_state:
    st.session_state.email_history = []

# Data file (audit H3).  The SMTP password is NEVER written to disk: it lives only in this
# user's session memory (optionally seeded from the SAMS_REPORT_SMTP_PASSWORD environment
# variable).  Settings are stored per user, in the project data folder.
from utils.config import data_root
EMAIL_DATA_FILE = str(data_root() / "email_reports_data.json")
_USER_KEY = str(st.session_state.get('user_id'))

def _read_store():
    if not os.path.exists(EMAIL_DATA_FILE):
        return {'version': 2, 'users': {}}
    try:
        with open(EMAIL_DATA_FILE, 'r') as f:
            data = json.load(f)
    except (ValueError, OSError):
        return {'version': 2, 'users': {}}
    if data.get('version') != 2:
        # Legacy single-user file: keep its non-secret content aside, drop the stored password.
        legacy = data.get('settings', {})
        legacy.pop('sender_password', None)
        data = {'version': 2, 'users': {}, 'legacy': {'settings': legacy,
                'schedule': data.get('schedule', {}), 'history': data.get('history', [])}}
        _write_store(data)   # scrub the old file immediately
    return data

def _write_store(data):
    with open(EMAIL_DATA_FILE, 'w') as f:
        json.dump(data, f)

def load_email_data():
    entry = _read_store().get('users', {}).get(_USER_KEY)
    if entry:
        saved = dict(entry.get('settings', {}))
        saved['sender_password'] = st.session_state.email_settings.get('sender_password', '')
        st.session_state.email_settings = {**st.session_state.email_settings, **saved}
        st.session_state.report_schedule = entry.get('schedule', st.session_state.report_schedule)
        st.session_state.email_history = entry.get('history', [])

def save_email_data():
    data = _read_store()
    settings = dict(st.session_state.email_settings)
    settings.pop('sender_password', None)          # never persisted
    data.setdefault('users', {})[_USER_KEY] = {
        'settings': settings,
        'schedule': st.session_state.report_schedule,
        'history': st.session_state.email_history,
    }
    _write_store(data)

load_email_data()

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["⚙️ Email Settings", "📅 Schedule", "📤 Send Report", "📜 History"])

with tab1:
    st.subheader("⚙️ Email Configuration")
    
    st.info("💡 **Tip:** For Gmail, use an App Password instead of your regular password. Enable 2FA and generate an app password in your Google Account settings.")
    
    # Use unique keys for form inputs
    with st.form("email_settings_form"):
        sender_email = st.text_input(
            "Sender Email",
            value=st.session_state.email_settings['sender_email'],
            placeholder="your.email@gmail.com"
        )
        
        sender_password = st.text_input(
            "Email Password / App Password",
            type="password",
            placeholder=("Saved for this session - leave empty to keep it"
                         if st.session_state.email_settings['sender_password'] else "Enter your email password"),
            help="Kept in memory for this browser session only; never written to disk."
        )
        
        recipient_email = st.text_input(
            "Recipient Email",
            value=st.session_state.email_settings['recipient_email'],
            placeholder="recipient@example.com"
        )
        
        col1, col2 = st.columns(2)
        with col1:
            smtp_server = st.text_input(
                "SMTP Server",
                value=st.session_state.email_settings['smtp_server']
            )
        with col2:
            smtp_port = st.number_input(
                "SMTP Port",
                value=st.session_state.email_settings['smtp_port'],
                min_value=1,
                max_value=65535
            )
        
        submitted = st.form_submit_button("💾 Save Settings", width="stretch")
        
        if submitted:
            st.session_state.email_settings = {
                'sender_email': sender_email,
                'sender_password': sender_password or st.session_state.email_settings['sender_password'],
                'recipient_email': recipient_email,
                'smtp_server': smtp_server,
                'smtp_port': smtp_port
            }
            save_email_data()
            st.success("✅ Email settings saved successfully!")
    
    # Test email connection
    st.markdown("---")
    st.subheader("🧪 Test Email Connection")
    
    if st.button("📧 Send Test Email", type="primary"):
        if not st.session_state.email_settings['sender_email'] or not st.session_state.email_settings['sender_password']:
            st.error("❌ Please configure email settings first!")
        else:
            try:
                with st.spinner("Sending test email..."):
                    msg = MIMEMultipart()
                    msg['From'] = st.session_state.email_settings['sender_email']
                    msg['To'] = st.session_state.email_settings['recipient_email']
                    msg['Subject'] = "Test Email - Smart Agriculture Assistant"
                    
                    body = """
                    <html>
                    <body>
                        <h2>🌾 Smart Agriculture Assistant</h2>
                        <p>This is a test email from your Smart Agriculture Assistant.</p>
                        <p>Email configuration is working correctly!</p>
                        <p><strong>Date:</strong> {}</p>
                    </body>
                    </html>
                    """.format(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                    
                    msg.attach(MIMEText(body, 'html'))
                    
                    server = smtplib.SMTP(
                        st.session_state.email_settings['smtp_server'],
                        st.session_state.email_settings['smtp_port']
                    )
                    server.starttls()
                    server.login(
                        st.session_state.email_settings['sender_email'],
                        st.session_state.email_settings['sender_password']
                    )
                    server.send_message(msg)
                    server.quit()
                    
                    st.success("✅ Test email sent successfully! Check your inbox.")
                    st.balloons()
            except Exception as e:
                st.error(f"❌ Failed to send email: {str(e)}")
                st.info("💡 Common issues:\n- Wrong email/password\n- Less secure app access disabled\n- Need to use App Password for Gmail\n- Incorrect SMTP settings")

with tab2:
    st.subheader("📅 Report Schedule")
    
    st.info("📌 Configure when automated reports should be sent")
    
    with st.form("schedule_form"):
        frequency = st.selectbox(
            "Report Frequency",
            ["Daily", "Weekly", "Monthly"],
            index=["Daily", "Weekly", "Monthly"].index(st.session_state.report_schedule['frequency'])
        )
        
        col1, col2 = st.columns(2)
        
        with col1:
            if frequency == "Weekly":
                day = st.selectbox(
                    "Day of Week",
                    ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
                    index=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"].index(
                        st.session_state.report_schedule['day']
                    )
                )
            elif frequency == "Monthly":
                day = st.selectbox(
                    "Day of Month",
                    [str(i) for i in range(1, 29)]
                )
            else:
                day = "Daily"
        
        with col2:
            report_time = st.time_input(
                "Time",
                value=datetime.strptime(st.session_state.report_schedule['time'], '%H:%M').time()
            )
        
        report_types = st.multiselect(
            "Report Types to Include",
            ["Sensor Data", "Weather Forecast", "Financial Summary", "Task Status", "Analytics"],
            default=["Sensor Data", "Financial Summary"]
        )
        
        submitted_schedule = st.form_submit_button("💾 Save Schedule", width="stretch")
        
        if submitted_schedule:
            st.session_state.report_schedule = {
                'frequency': frequency,
                'day': day,
                'time': (report_time.strftime('%H:%M') if pd.notna(report_time) else 'N/A'),
                'report_types': report_types
            }
            save_email_data()
            st.success("✅ Report schedule saved successfully!")
    
    # Display current schedule
    st.markdown("---")
    st.subheader("📋 Current Schedule")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Frequency", st.session_state.report_schedule['frequency'])
    with col2:
        st.metric("Day", st.session_state.report_schedule['day'])
    with col3:
        st.metric("Time", st.session_state.report_schedule['time'])

with tab3:
    st.subheader("📤 Send Report Now")
    
    st.markdown("Generate and send a report immediately")
    
    with st.form("send_report_form"):
        report_title = st.text_input(
            "Report Title",
            value=f"Farm Report - {datetime.now().strftime('%Y-%m-%d')}"
        )
        
        report_content_types = st.multiselect(
            "Include in Report",
            ["Sensor Summary", "Weather Conditions", "Financial Overview", "Task Status", "Recent Alerts"],
            default=["Sensor Summary", "Financial Overview"]
        )
        
        include_charts = st.checkbox("Include Charts and Graphs", value=True)
        
        additional_notes = st.text_area(
            "Additional Notes",
            placeholder="Add any additional information to include in the report..."
        )
        
        send_now = st.form_submit_button("📧 Generate & Send Report", width="stretch", type="primary")
        
        if send_now:
            if not st.session_state.email_settings['sender_email']:
                st.error("❌ Please configure email settings first!")
            else:
                try:
                    with st.spinner("Generating and sending report..."):
                        # Generate report content
                        report_html = f"""
                        <html>
                        <head>
                            <style>
                                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                                h1 {{ color: #667eea; }}
                                h2 {{ color: #764ba2; border-bottom: 2px solid #667eea; padding-bottom: 10px; }}
                                .metric {{ background: #f7fafc; padding: 15px; margin: 10px 0; border-radius: 8px; }}
                                .metric-label {{ font-size: 14px; color: #718096; }}
                                .metric-value {{ font-size: 24px; font-weight: bold; color: #2d3748; }}
                                table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
                                th {{ background: #667eea; color: white; padding: 12px; text-align: left; }}
                                td {{ padding: 10px; border-bottom: 1px solid #e2e8f0; }}
                            </style>
                        </head>
                        <body>
                            <h1>🌾 {report_title}</h1>
                            <p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                            <hr>
                        """
                        
                        if "Sensor Summary" in report_content_types:
                            report_html += """
                            <h2>📊 Sensor Summary</h2>
                            <div class="metric">
                                <div class="metric-label">Temperature</div>
                                <div class="metric-value">28.5°C</div>
                            </div>
                            <div class="metric">
                                <div class="metric-label">Soil Moisture</div>
                                <div class="metric-value">65%</div>
                            </div>
                            <div class="metric">
                                <div class="metric-label">Humidity</div>
                                <div class="metric-value">72%</div>
                            </div>
                            """
                        
                        if "Financial Overview" in report_content_types:
                            report_html += """
                            <h2>💰 Financial Overview</h2>
                            <table>
                                <tr><th>Category</th><th>Amount</th></tr>
                                <tr><td>Total Income</td><td>₹50,000</td></tr>
                                <tr><td>Total Expenses</td><td>₹32,000</td></tr>
                                <tr><td>Net Profit</td><td>₹18,000</td></tr>
                            </table>
                            """
                        
                        if "Weather Conditions" in report_content_types:
                            report_html += """
                            <h2>🌤️ Weather Conditions</h2>
                            <p><strong>Current:</strong> Partly Cloudy, 28°C</p>
                            <p><strong>Forecast:</strong> Light rain expected tomorrow</p>
                            """
                        
                        if additional_notes:
                            report_html += f"""
                            <h2>📝 Additional Notes</h2>
                            <p>{additional_notes}</p>
                            """
                        
                        report_html += """
                            <hr>
                            <p style="color: #718096; font-size: 12px;">
                                This report was generated automatically by Smart Agriculture Assistant
                            </p>
                        </body>
                        </html>
                        """
                        
                        # Send email
                        msg = MIMEMultipart()
                        msg['From'] = st.session_state.email_settings['sender_email']
                        msg['To'] = st.session_state.email_settings['recipient_email']
                        msg['Subject'] = report_title
                        
                        msg.attach(MIMEText(report_html, 'html'))
                        
                        server = smtplib.SMTP(
                            st.session_state.email_settings['smtp_server'],
                            st.session_state.email_settings['smtp_port']
                        )
                        server.starttls()
                        server.login(
                            st.session_state.email_settings['sender_email'],
                            st.session_state.email_settings['sender_password']
                        )
                        server.send_message(msg)
                        server.quit()
                        
                        # Add to history
                        st.session_state.email_history.append({
                            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                            'title': report_title,
                            'recipient': st.session_state.email_settings['recipient_email'],
                            'status': 'Sent'
                        })
                        save_email_data()
                        
                        st.success("✅ Report sent successfully!")
                        st.balloons()
                        
                except Exception as e:
                    st.error(f"❌ Failed to send report: {str(e)}")

with tab4:
    st.subheader("📜 Email History")
    
    if st.session_state.email_history:
        df_history = pd.DataFrame(st.session_state.email_history)
        st.dataframe(df_history, width="stretch", hide_index=True)
        
        if st.button("🗑️ Clear History"):
            st.session_state.email_history = []
            save_email_data()
            st.success("✅ History cleared!")
            st.rerun()
    else:
        st.info("📝 No email history yet. Send your first report to see it here!")

# Sidebar
with st.sidebar:
    st.markdown("### 📧 Email Report Status")
    
    if st.session_state.email_settings['sender_email']:
        st.success("✅ Email Configured")
        st.info(f"📧 {st.session_state.email_settings['sender_email']}")
    else:
        st.warning("⚠️ Email Not Configured")
    
    st.markdown("---")
    st.markdown("### 📅 Next Scheduled Report")
    
    if st.session_state.report_schedule:
        st.info(f"⏰ {st.session_state.report_schedule['frequency']}")
        st.info(f"📅 {st.session_state.report_schedule['day']}")
        st.info(f"🕐 {st.session_state.report_schedule['time']}")
    
    st.markdown("---")
    st.markdown("### 📊 Statistics")
    
    total_sent = len(st.session_state.email_history)
    st.metric("Total Reports Sent", total_sent)
    
    if st.button("🏠 Back to Home"):
        st.switch_page("Home.py")

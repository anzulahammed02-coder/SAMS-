"""
Alert System for Smart Agriculture
Handles email and SMS notifications for critical events
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import os

class EmailAlertSystem:
    """Send email alerts for critical farm conditions"""
    
    def __init__(self, smtp_server="smtp.gmail.com", port=587, sender_email=None, password=None):
        """
        Initialize Email Alert System
        
        Args:
            smtp_server (str): SMTP server address
            port (int): SMTP port
            sender_email (str): Sender email address
            password (str): Email password or app password
        """
        self.smtp_server = smtp_server
        self.port = port
        self.sender_email = sender_email or os.getenv('ALERT_EMAIL')
        self.password = password or os.getenv('ALERT_PASSWORD')
        
    def send_alert(self, recipient, subject, message, alert_type="INFO"):
        """
        Send email alert
        
        Args:
            recipient (str): Recipient email
            subject (str): Email subject
            message (str): Email message (can be HTML)
            alert_type (str): Type of alert (INFO, WARNING, CRITICAL)
            
        Returns:
            bool: True if sent successfully
        """
        if not self.sender_email or not self.password:
            print("⚠️ Email credentials not configured. Set ALERT_EMAIL and ALERT_PASSWORD environment variables.")
            return False
        
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = self.sender_email
            msg['To'] = recipient
            msg['Subject'] = f"[{alert_type}] {subject}"
            
            # Create HTML message
            html_content = f"""
            <html>
              <head>
                <style>
                  body {{ font-family: Arial, sans-serif; }}
                  .header {{ background-color: {'#f44336' if alert_type == 'CRITICAL' else '#ff9800' if alert_type == 'WARNING' else '#4caf50'}; 
                            color: white; padding: 20px; text-align: center; }}
                  .content {{ padding: 20px; }}
                  .footer {{ background-color: #f5f5f5; padding: 10px; text-align: center; font-size: 12px; }}
                </style>
              </head>
              <body>
                <div class="header">
                  <h2>{subject}</h2>
                  <p>Alert Level: {alert_type}</p>
                </div>
                <div class="content">
                  {message}
                  <p><strong>Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                </div>
                <div class="footer">
                  <p>Smart Agriculture Assistant - Automated Alert System</p>
                </div>
              </body>
            </html>
            """
            
            msg.attach(MIMEText(html_content, 'html'))
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.port) as server:
                server.starttls()
                server.login(self.sender_email, self.password)
                server.send_message(msg)
            
            print(f"✅ Alert sent successfully to {recipient}")
            return True
            
        except Exception as e:
            print(f"❌ Error sending email: {e}")
            return False
    
    def send_low_moisture_alert(self, recipient, moisture_level):
        """Send alert for low soil moisture"""
        subject = "Low Soil Moisture Alert"
        message = f"""
        <h3>⚠️ Soil Moisture Below Threshold</h3>
        <p>Current soil moisture level: <strong>{moisture_level:.1f}%</strong></p>
        <p>Recommended action: <strong>Immediate irrigation required</strong></p>
        <p>Expected water requirement: ~50-75 liters</p>
        """
        return self.send_alert(recipient, subject, message, "WARNING")
    
    def send_high_temperature_alert(self, recipient, temperature):
        """Send alert for high temperature"""
        subject = "High Temperature Alert"
        message = f"""
        <h3>🌡️ Temperature Exceeds Safe Limit</h3>
        <p>Current temperature: <strong>{temperature:.1f}°C</strong></p>
        <p>Recommended actions:</p>
        <ul>
            <li>Increase irrigation frequency</li>
            <li>Provide shade for sensitive crops</li>
            <li>Monitor for heat stress symptoms</li>
        </ul>
        """
        return self.send_alert(recipient, subject, message, "CRITICAL")
    
    def send_daily_summary(self, recipient, summary_data):
        """Send daily farm summary"""
        subject = "Daily Farm Summary"
        message = f"""
        <h3>📊 Daily Report</h3>
        <table style="border-collapse: collapse; width: 100%;">
            <tr style="background-color: #f5f5f5;">
                <th style="border: 1px solid #ddd; padding: 8px;">Metric</th>
                <th style="border: 1px solid #ddd; padding: 8px;">Value</th>
            </tr>
            <tr>
                <td style="border: 1px solid #ddd; padding: 8px;">Avg Temperature</td>
                <td style="border: 1px solid #ddd; padding: 8px;">{summary_data.get('avg_temp', 'N/A')}°C</td>
            </tr>
            <tr>
                <td style="border: 1px solid #ddd; padding: 8px;">Avg Soil Moisture</td>
                <td style="border: 1px solid #ddd; padding: 8px;">{summary_data.get('avg_moisture', 'N/A')}%</td>
            </tr>
            <tr>
                <td style="border: 1px solid #ddd; padding: 8px;">Irrigation Events</td>
                <td style="border: 1px solid #ddd; padding: 8px;">{summary_data.get('irrigations', 'N/A')}</td>
            </tr>
            <tr>
                <td style="border: 1px solid #ddd; padding: 8px;">Water Used</td>
                <td style="border: 1px solid #ddd; padding: 8px;">{summary_data.get('water_used', 'N/A')} L</td>
            </tr>
        </table>
        """
        return self.send_alert(recipient, subject, message, "INFO")


class SMSAlertSystem:
    """Send SMS alerts using Twilio (requires Twilio account)"""
    
    def __init__(self, account_sid=None, auth_token=None, from_number=None):
        """
        Initialize SMS Alert System
        
        Note: Requires Twilio account and credits
        Get credentials from: https://www.twilio.com
        """
        self.account_sid = account_sid or os.getenv('TWILIO_ACCOUNT_SID')
        self.auth_token = auth_token or os.getenv('TWILIO_AUTH_TOKEN')
        self.from_number = from_number or os.getenv('TWILIO_FROM_NUMBER')
        
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize Twilio client if credentials available"""
        if self.account_sid and self.auth_token:
            try:
                from twilio.rest import Client
                self.client = Client(self.account_sid, self.auth_token)
                print("✅ SMS service initialized")
            except ImportError:
                print("⚠️ Twilio not installed. Run: pip install twilio")
            except Exception as e:
                print(f"⚠️ SMS initialization failed: {e}")
        else:
            print("⚠️ Twilio credentials not configured")
    
    def send_sms(self, to_number, message):
        """
        Send SMS alert
        
        Args:
            to_number (str): Recipient phone number (with country code)
            message (str): SMS message (max 160 characters)
            
        Returns:
            bool: True if sent successfully
        """
        if not self.client:
            print("❌ SMS service not available. Configure Twilio credentials.")
            return False
        
        try:
            message = self.client.messages.create(
                body=message[:160],  # Limit to 160 characters
                from_=self.from_number,
                to=to_number
            )
            print(f"✅ SMS sent successfully. SID: {message.sid}")
            return True
            
        except Exception as e:
            print(f"❌ Error sending SMS: {e}")
            return False
    
    def send_critical_alert(self, to_number, alert_message):
        """Send critical SMS alert"""
        message = f"🚨 ALERT: {alert_message}"
        return self.send_sms(to_number, message)


# Example usage and testing
if __name__ == "__main__":
    print("📧 Testing Alert System...")
    
    # Test Email System
    print("\n1. Email Alert System:")
    email_system = EmailAlertSystem()
    
    # Note: Configure environment variables or pass credentials to test
    print("   Configure ALERT_EMAIL and ALERT_PASSWORD to test email alerts")
    
    # Test SMS System
    print("\n2. SMS Alert System:")
    sms_system = SMSAlertSystem()
    
    print("   Configure Twilio credentials to test SMS alerts")
    
    print("\n✅ Alert system module loaded successfully!")
    print("\nTo use:")
    print("1. Set environment variables or pass credentials")
    print("2. Import: from utils.alert_system import EmailAlertSystem, SMSAlertSystem")
    print("3. Use send_alert() methods as needed")

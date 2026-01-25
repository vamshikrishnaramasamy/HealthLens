import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# Email Configuration
SMTP_SERVER = os.environ.get('SMTP_SERVER', 'smtp.gmail.com')
SMTP_PORT = int(os.environ.get('SMTP_PORT', 587))
SMTP_EMAIL = os.environ.get('SMTP_EMAIL', '')
SMTP_PASSWORD = os.environ.get('SMTP_PASSWORD', '')
EMAIL_ENABLED = bool(SMTP_EMAIL and SMTP_PASSWORD)

def send_email(to_email, subject, html_body):
    """Send an email using SMTP"""
    if not EMAIL_ENABLED:
        print(f"Email not configured - would send to {to_email}: {subject}")
        return False
    
    try:
        msg = MIMEMultipart()
        msg['From'] = SMTP_EMAIL
        msg['To'] = to_email
        msg['Subject'] = subject
        
        msg.attach(MIMEText(html_body, 'html'))
        
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SMTP_EMAIL, SMTP_PASSWORD)
        server.send_message(msg)
        server.quit()
        
        print(f"[OK] Email sent to {to_email}")
        return True
        
    except Exception as e:
        print(f"[X] Failed to send email to {to_email}: {e}")
        return False

def send_confirmation_email(to_email, name, confirmation_url):
    """Send family member confirmation email"""
    subject = "MediTrack Family Invitation"
    
    html_body = f"""
    <html>
    <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
        <div style="background: linear-gradient(135deg, #8B5CF6, #EC4899); padding: 30px; text-align: center; border-radius: 10px 10px 0 0;">
            <h1 style="color: white; margin: 0;">MediTrack Family Invitation</h1>
        </div>
        
        <div style="padding: 30px; background: #f9f9f9;">
            <h2 style="color: #333;">Hello {name}!</h2>
            
            <p style="font-size: 16px; line-height: 1.6; color: #555;">
                You've been invited to join a family medication management group on MediTrack. 
                This will allow your family member to help you manage your medications and receive 
                important health reminders.
            </p>
            
            <div style="text-align: center; margin: 30px 0;">
                <a href="{confirmation_url}" 
                   style="background: #8B5CF6; color: white; padding: 15px 30px; text-decoration: none; 
                          border-radius: 25px; font-weight: bold; display: inline-block;">
                    Accept Invitation
                </a>
            </div>
            
            <div style="background: #e3f2fd; padding: 20px; border-radius: 10px; margin: 20px 0;">
                <h3 style="color: #1976d2; margin-top: 0;">What this means:</h3>
                <ul style="color: #555; line-height: 1.6;">
                    <li>Your family member can add medications to your profile</li>
                    <li>You'll receive medication reminders</li>
                    <li>Your family will be notified if you miss a dose</li>
                    <li>All data is encrypted and secure</li>
                </ul>
            </div>
            
            <p style="font-size: 14px; color: #777; margin-top: 30px;">
                If you didn't expect this invitation, you can safely ignore this email.
            </p>
        </div>
        
        <div style="background: #333; color: white; padding: 20px; text-align: center; border-radius: 0 0 10px 10px;">
            <p style="margin: 0; font-size: 14px;">MediTrack - AI-Powered Medication Management</p>
        </div>
    </body>
    </html>
    """
    
    return send_email(to_email, subject, html_body)

def send_missed_dose_email(to_email, patient_name, medication_name, dosage):
    """Send missed dose notification email"""
    subject = f"MediTrack Alert: {patient_name} Missed Medication"
    
    html_body = f"""
    <html>
    <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
        <div style="background: #dc2626; padding: 20px; text-align: center; border-radius: 10px 10px 0 0;">
            <h1 style="color: white; margin: 0;">⚠️ Medication Alert</h1>
        </div>
        
        <div style="padding: 30px; background: #f9f9f9;">
            <h2 style="color: #dc2626;">Missed Medication Dose</h2>
            
            <p style="font-size: 16px; line-height: 1.6; color: #555;">
                <strong>{patient_name}</strong> has missed their scheduled dose of:
            </p>
            
            <div style="background: #fee2e2; border-left: 4px solid #dc2626; padding: 20px; margin: 20px 0;">
                <ul style="margin: 0; color: #555; font-size: 16px;">
                    <li><strong>Medication:</strong> {medication_name}</li>
                    <li><strong>Dosage:</strong> {dosage}</li>
                    <li><strong>Time:</strong> {datetime.now().strftime('%I:%M %p on %B %d, %Y')}</li>
                </ul>
            </div>
            
            <p style="font-size: 16px; line-height: 1.6; color: #555;">
                Please check on them to ensure they are okay and help them take their medication if needed.
            </p>
            
            <div style="background: #e0f2fe; padding: 15px; border-radius: 10px; margin: 20px 0;">
                <p style="margin: 0; color: #0277bd; font-size: 14px;">
                    💡 <strong>Tip:</strong> Consider setting up additional reminders or 
                    speaking with their healthcare provider about medication management strategies.
                </p>
            </div>
        </div>
        
        <div style="background: #333; color: white; padding: 15px; text-align: center; border-radius: 0 0 10px 10px;">
            <p style="margin: 0; font-size: 12px;">
                This alert was sent automatically by MediTrack when a medication dose was not confirmed within 1 hour of the scheduled time.
            </p>
        </div>
    </body>
    </html>
    """
    
    return send_email(to_email, subject, html_body)

def send_caregiver_invitation(to_email, inviter_name, confirmation_url):
    """Send caregiver invitation email"""
    subject = f"MediTrack Caregiver Invitation from {inviter_name}"
    
    html_body = f"""
    <html>
    <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
        <div style="background: linear-gradient(135deg, #059669, #0891b2); padding: 30px; text-align: center; border-radius: 10px 10px 0 0;">
            <h1 style="color: white; margin: 0;">MediTrack Caregiver Invitation</h1>
        </div>
        
        <div style="padding: 30px; background: #f9f9f9;">
            <h2 style="color: #333;">You've been invited as a caregiver!</h2>
            
            <p style="font-size: 16px; line-height: 1.6; color: #555;">
                <strong>{inviter_name}</strong> has invited you to be their caregiver on MediTrack. 
                This will allow you to help them manage their medications and health information.
            </p>
            
            <div style="text-align: center; margin: 30px 0;">
                <a href="{confirmation_url}" 
                   style="background: #059669; color: white; padding: 15px 30px; text-decoration: none; 
                          border-radius: 25px; font-weight: bold; display: inline-block;">
                    Accept Caregiver Role
                </a>
            </div>
            
            <div style="background: #f0fdf4; padding: 20px; border-radius: 10px; margin: 20px 0;">
                <h3 style="color: #059669; margin-top: 0;">As a caregiver, you can:</h3>
                <ul style="color: #555; line-height: 1.6;">
                    <li>View their medication schedule and history</li>
                    <li>Receive alerts for missed doses</li>
                    <li>Help manage their medication reminders</li>
                    <li>Access their health summary (with permission)</li>
                </ul>
            </div>
            
            <p style="font-size: 14px; color: #777; margin-top: 30px;">
                All health information is kept secure and private. You can revoke access at any time.
            </p>
        </div>
        
        <div style="background: #333; color: white; padding: 20px; text-align: center; border-radius: 0 0 10px 10px;">
            <p style="margin: 0; font-size: 14px;">MediTrack - Caring for your loved ones</p>
        </div>
    </body>
    </html>
    """
    
    return send_email(to_email, subject, html_body)
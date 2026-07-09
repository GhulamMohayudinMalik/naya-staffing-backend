import smtplib
from email.message import EmailMessage
import random
import string
from app.core.config import settings

def generate_otp(length: int = 6) -> str:
    """Generate a random OTP code"""
    return ''.join(random.choices(string.digits, k=length))

def send_email_async(to_email: str, subject: str, content: str):
    """
    Sends an email using standard smtplib.
    Note: Can be refactored to use a background task or true async library (aiosmtplib)
    if high throughput is needed.
    """
    if not settings.SMTP_HOST or not settings.SMTP_USER or not settings.SMTP_PASSWORD:
        print(f"SMTP NOT CONFIGURED. Would have sent: {subject} to {to_email}")
        return False
        
    msg = EmailMessage()
    msg.set_content(content)
    msg['Subject'] = subject
    msg['From'] = settings.SMTP_FROM_EMAIL
    msg['To'] = to_email

    try:
        server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT)
        server.starttls()
        server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

def send_otp_email(to_email: str, otp_code: str):
    subject = "Your NAYA Staffing Verification Code"
    content = f"""
    Hello,

    Thank you for registering with NAYA Staffing.
    Your verification code is: {otp_code}

    This code will expire in 10 minutes.

    Best regards,
    The NAYA Staffing Team
    """
    return send_email_async(to_email, subject, content)

def send_job_alert_email(to_email: str, job_title: str, job_id: int):
    subject = f"New Job Alert: {job_title}"
    content = f"""
    Hello,

    A new job matching your profile title "{job_title}" has just been posted and approved!
    Log in to NAYA Staffing to view and apply quickly before it fills up.

    Best regards,
    The NAYA Staffing Team
    """
    return send_email_async(to_email, subject, content)

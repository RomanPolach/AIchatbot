import os
import smtplib
from email.mime.text import MIMEText
import logging

# Configure logging
logger = logging.getLogger(__name__)

def send_email(to: str, subject: str, body: str) -> str:
    """Send an email using SMTP"""
    email_user = os.getenv('EMAIL_USER')
    email_pass = os.getenv('EMAIL_PASS')
    
    if not email_user or not email_pass:
        logger.warning("EMAIL_USER or EMAIL_PASS not set. Logging email instead.")
        logger.info(f"To: {to}\nSubject: {subject}\nBody: {body}")
        print(f"MOCK EMAIL to {to}: {body}") # Print to stdout for visibility in docker/console
        return "Email logged (configuration missing)"

    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = email_user
    msg['To'] = to

    try:
        # Using Seznam.cz SMTP server as per reference
        with smtplib.SMTP_SSL('smtp.seznam.cz', 465) as server:
            server.login(email_user, email_pass)
            server.send_message(msg)
        logger.info(f"Email sent successfully to {to}")
        return f"Email sent to {to}: {subject}"
    except Exception as e:
        logger.error(f"Failed to send email: {e}")
        # Fallback to logging if sending fails
        logger.info(f"To: {to}\nSubject: {subject}\nBody: {body}")
        return f"Failed to send email: {e}"

def send_verification_email(to_email: str, token: str):
    """
    Sends a verification email to the user.
    """
    # In a real app, you would use the actual base URL from config
    # Ideally this should be configurable via env var too
    base_url = os.getenv("API_BASE_URL", "http://localhost:8000")
    verification_link = f"{base_url}/api/v1/verify?token={token}"
    
    subject = "Verify your account"
    
    email_content = f"""Hello,

Please verify your account by clicking the link below:
{verification_link}

If you did not register, please ignore this email.
"""
    
    logger.info(f"Attempting to send verification email to {to_email}")
    return send_email(to_email, subject, email_content)

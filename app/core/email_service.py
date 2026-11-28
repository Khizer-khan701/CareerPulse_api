import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.core.config import settings


def email_verification(to_email: str, token: str):
    verify_link = f"{settings.BASE_URL}/auth/verify-email?token={token}"
    message = MIMEMultipart("alternative")
    message["Subject"] = "Verify Your Email Address"
    message["From"] = settings.SMTP_USER
    message["To"] = to_email

    html_content = f"""
    <html>
      <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
        <h2>Welcome! Please Verify Your Email</h2>
        <p>Thank you for registering. Click the button below to activate your account:</p>
        <p style="margin: 25px 0;">
          <a href="{verify_link}"
             style="background-color: #2563eb; color: #ffffff; padding: 12px 24px;
                    text-decoration: none; border-radius: 6px; font-weight: bold;">
            Verify Email Address
          </a>
        </p>
        <p>Or copy and paste this link into your browser:</p>
        <p style="color: #555; font-size: 13px;">{verify_link}</p>
        <p style="color: #888; font-size: 12px;">This link will expire in 30 minutes.</p>
      </body>
    </html>
    """
    html_part = MIMEText(html_content, "html")
    message.attach(html_part)

    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
        server.starttls()
        server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        server.sendmail(settings.SMTP_USER, to_email, message.as_string())
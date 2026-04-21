# src/email_sender.py
# Compose HTML email + dispatch with attachments
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import os

# Email configuration - UPDATE THESE WITH YOUR DETAILS
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "arihantpawar8@gmail.com"
SENDER_PASSWORD = "ewjfbbwqoczqaonm"  # Use app password for Gmail (spaces removed)
RECIPIENT_EMAILS = ["arihantpawar8@gmail.com"]

def create_html_body(kpis: dict) -> str:
    """Create HTML email body with KPIs."""
    html = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; }}
            .header {{ background-color: #1B3A6B; color: white; padding: 20px; text-align: center; }}
            .kpi {{ background-color: #f0f0f0; padding: 10px; margin: 10px 0; border-radius: 5px; }}
            .metric {{ font-weight: bold; color: #EA580C; }}
            .value {{ font-size: 18px; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Weekly Sales Report - {kpis['week_label']}</h1>
        </div>

        <h2>Key Performance Indicators</h2>

        <div class="kpi">
            <span class="metric">Total Sales:</span> <span class="value">${kpis['total_sales']:,.2f}</span>
        </div>

        <div class="kpi">
            <span class="metric">Total Profit:</span> <span class="value">${kpis['total_profit']:,.2f}</span>
        </div>

        <div class="kpi">
            <span class="metric">Profit Margin:</span> <span class="value">{kpis['profit_margin']:.1f}%</span>
        </div>

        <div class="kpi">
            <span class="metric">Total Orders:</span> <span class="value">{kpis['total_orders']:,}</span>
        </div>

        <p>Please find attached the detailed Excel report and PDF summary.</p>

        <p>Best regards,<br>Automated Reporting System</p>
    </body>
    </html>
    """
    return html

def send_email_with_attachments(subject: str, html_body: str, attachments: list, recipients: list = None):
    """Send HTML email with attachments."""
    if recipients is None:
        recipients = RECIPIENT_EMAILS

    # Create message
    msg = MIMEMultipart()
    msg['From'] = SENDER_EMAIL
    msg['To'] = ", ".join(recipients)
    msg['Subject'] = subject

    # Add HTML body
    msg.attach(MIMEText(html_body, 'html'))

    # Add attachments
    for attachment_path in attachments:
        if os.path.exists(attachment_path):
            filename = os.path.basename(attachment_path)

            with open(attachment_path, "rb") as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
                encoders.encode_base64(part)
                part.add_header('Content-Disposition', f"attachment; filename= {filename}")
                msg.attach(part)

    # Send email
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        text = msg.as_string()
        server.sendmail(SENDER_EMAIL, recipients, text)
        server.quit()
        print(f"Email sent successfully to {len(recipients)} recipients")
    except Exception as e:
        print(f"Failed to send email: {e}")

def send_weekly_report(kpis: dict, excel_path: str, pdf_path: str):
    """Send weekly report email with attachments."""
    subject = f"Weekly Sales Report - {kpis['week_label']}"
    html_body = create_html_body(kpis)
    attachments = [excel_path, pdf_path]

    send_email_with_attachments(subject, html_body, attachments)

if __name__ == '__main__':
    # For testing - update email config first
    print("Please update email configuration in email_sender.py before running.")
    print("Required: SMTP_SERVER, SENDER_EMAIL, SENDER_PASSWORD, RECIPIENT_EMAILS")
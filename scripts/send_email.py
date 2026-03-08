"""
send_email.py - Simple Email Sender (Silver Tier)

Send emails using existing Gmail authorization.

Usage:
    python scripts/send_email.py --to "test@example.com" --subject "Test" --body "Hello"
"""

import sys
import base64
from pathlib import Path
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import argparse

# Google API imports
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build


def send_email(to: str, subject: str, body: str, vault_path: str = 'AI_Employee_Vault'):
    """Send email using existing Gmail token."""
    
    # Paths
    token_path = Path('scripts/token.json')
    
    if not token_path.exists():
        print("[ERROR] Gmail token not found!")
        print("Please run: python scripts/authorize_gmail.py")
        return False
    
    try:
        # Load credentials
        creds = Credentials.from_authorized_user_file(str(token_path))
        
        # Build Gmail service
        service = build('gmail', 'v1', credentials=creds)
        
        # Create message
        message = MIMEMultipart()
        message['to'] = to
        message['subject'] = subject
        message.attach(MIMEText(body, 'plain'))
        
        # Encode
        raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
        
        # Send
        sent_message = service.users().messages().send(
            userId='me', body={'raw': raw}
        ).execute()
        
        print(f"[SUCCESS] Email sent!")
        print(f"  To: {to}")
        print(f"  Subject: {subject}")
        print(f"  Message ID: {sent_message['id']}")
        
        # Log action
        log_email_sent(to, subject, vault_path)
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Failed to send email: {e}")
        return False


def log_email_sent(to: str, subject: str, vault_path: str):
    """Log email sent action."""
    from datetime import datetime
    import json
    
    logs_dir = Path(vault_path) / 'Logs'
    logs_dir.mkdir(parents=True, exist_ok=True)
    
    # Create approval log
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'action_type': 'email_send',
        'target': to,
        'subject': subject,
        'status': 'sent',
        'approval_status': 'approved'
    }
    
    # Append to daily log
    log_file = logs_dir / f'{datetime.now().strftime("%Y-%m-%d")}.json'
    
    logs = []
    if log_file.exists():
        try:
            with open(log_file, 'r') as f:
                logs = json.load(f)
        except:
            logs = []
    
    logs.append(log_entry)
    
    with open(log_file, 'w') as f:
        json.dump(logs, f, indent=2)
    
    print(f"[LOG] Action logged to {log_file}")


def main():
    parser = argparse.ArgumentParser(description='Send email via Gmail API')
    parser.add_argument('--to', required=True, help='Recipient email')
    parser.add_argument('--subject', required=True, help='Email subject')
    parser.add_argument('--body', required=True, help='Email body')
    parser.add_argument('--vault', default='AI_Employee_Vault', help='Vault path')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("Email Sender - Silver Tier")
    print("=" * 60)
    
    success = send_email(args.to, args.subject, args.body, args.vault)
    
    print("=" * 60)
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()

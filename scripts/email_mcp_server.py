"""
email_mcp_server.py - Email MCP Server (Silver Tier Skill)

MCP server for sending emails via Gmail API.
Exposes tools: send_email, draft_email, list_emails, mark_read

Usage:
    python scripts/email_mcp_server.py
"""

import os
import sys
import json
import base64
from pathlib import Path
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication

# Google API imports
try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    from google.auth.transport import Request
    GOOGLE_AVAILABLE = True
except ImportError:
    GOOGLE_AVAILABLE = False
    print("ERROR: Google API client not installed.")
    print("Run: pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib")
    sys.exit(1)


class EmailMCPServer:
    """MCP Server for Gmail operations."""
    
    SCOPES = ['https://www.googleapis.com/auth/gmail.send', 
              'https://www.googleapis.com/auth/gmail.readonly',
              'https://www.googleapis.com/auth/gmail.compose']
    
    def __init__(self, credentials_path: str = None):
        """Initialize the Email MCP server."""
        if not GOOGLE_AVAILABLE:
            raise ImportError("Google API client not installed")

        # Paths
        if credentials_path:
            self.credentials_path = Path(credentials_path)
        else:
            self.credentials_path = Path(__file__).parent / 'credentials.json'
        
        # Use same token as Gmail Watcher
        self.token_path = Path(__file__).parent / 'token.json'
        self.service = None
        
        # Dry run mode
        self.dry_run = os.getenv('DRY_RUN', 'false').lower() == 'true'
        
        # Connect to Gmail
        self._connect()

    def _connect(self):
        """Establish connection to Gmail API."""
        try:
            creds = None
            
            if self.token_path.exists():
                creds = Credentials.from_authorized_user_file(str(self.token_path), self.SCOPES)
            
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    if not self.credentials_path.exists():
                        raise FileNotFoundError(f"Credentials not found: {self.credentials_path}")
                    
                    flow = InstalledAppFlow.from_client_secrets_file(
                        str(self.credentials_path), self.SCOPES
                    )
                    creds = flow.run_local_server(port=0)
                    
                    with open(self.token_path, 'w') as token:
                        token.write(creds.to_json())
            
            self.service = build('gmail', 'v1', credentials=creds)
            print("Email MCP Server: Connected to Gmail API")
            
        except Exception as e:
            print(f"Email MCP Server: Connection failed: {e}")
            raise
    
    def send_email(self, to: str, subject: str, body: str, 
                   cc: str = None, bcc: str = None, attachments: list = None) -> dict:
        """Send an email."""
        try:
            if self.dry_run:
                return {
                    'success': True,
                    'status': 'dry_run',
                    'message': f'Would send email to {to} with subject: {subject}'
                }
            
            # Create message
            message = MIMEMultipart()
            message['to'] = to
            message['subject'] = subject
            
            if cc:
                message['cc'] = cc
            
            message.attach(MIMEText(body, 'plain'))
            
            # Add attachments
            if attachments:
                for filepath in attachments:
                    with open(filepath, 'rb') as f:
                        part = MIMEApplication(f.read(), Name=Path(filepath).name)
                        part['Content-Disposition'] = f'attachment; filename="{Path(filepath).name}"'
                        message.attach(part)
            
            # Encode and send
            raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
            
            sent_message = self.service.users().messages().send(
                userId='me', body={'raw': raw}
            ).execute()
            
            return {
                'success': True,
                'message_id': sent_message['id'],
                'status': 'sent'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def draft_email(self, to: str, subject: str, body: str) -> dict:
        """Create a draft email."""
        try:
            # Create message
            message = MIMEMultipart()
            message['to'] = to
            message['subject'] = body
            
            message.attach(MIMEText(body, 'plain'))
            
            # Encode
            raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
            
            # Create draft
            draft = self.service.users().drafts().create(
                userId='me', body={'message': {'raw': raw}}
            ).execute()
            
            return {
                'success': True,
                'draft_id': draft['id'],
                'status': 'draft_created'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def list_emails(self, max_results: int = 10, query: str = '') -> dict:
        """List recent emails."""
        try:
            results = self.service.users().messages().list(
                userId='me', q=query, maxResults=max_results
            ).execute()
            
            messages = results.get('messages', [])
            
            email_list = []
            for msg in messages:
                detail = self.service.users().messages().get(
                    userId='me', id=msg['id'], format='metadata',
                    metadataHeaders=['From', 'Subject', 'Date']
                ).execute()
                
                headers = {h['name']: h['value'] for h in detail['payload']['headers']}
                
                email_list.append({
                    'id': msg['id'],
                    'from': headers.get('From', ''),
                    'subject': headers.get('Subject', ''),
                    'date': headers.get('Date', '')
                })
            
            return {
                'success': True,
                'emails': email_list
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def mark_read(self, message_id: str) -> dict:
        """Mark an email as read."""
        try:
            self.service.users().messages().modify(
                userId='me', id=message_id, body={'removeLabelIds': ['UNREAD']}
            ).execute()
            
            return {
                'success': True,
                'status': 'marked_read'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }


def handle_request(server: EmailMCPServer, request: dict) -> dict:
    """Handle an MCP request."""
    tool = request.get('tool')
    params = request.get('params', {})
    
    if tool == 'send_email':
        return server.send_email(
            to=params.get('to'),
            subject=params.get('subject'),
            body=params.get('body'),
            cc=params.get('cc'),
            bcc=params.get('bcc'),
            attachments=params.get('attachments')
        )
    
    elif tool == 'draft_email':
        return server.draft_email(
            to=params.get('to'),
            subject=params.get('subject'),
            body=params.get('body')
        )
    
    elif tool == 'list_emails':
        return server.list_emails(
            max_results=params.get('max_results', 10),
            query=params.get('query', '')
        )
    
    elif tool == 'mark_read':
        return server.mark_read(message_id=params.get('message_id'))
    
    else:
        return {
            'success': False,
            'error': f'Unknown tool: {tool}'
        }


def main():
    """Run the Email MCP Server (interactive mode)."""
    print("=" * 60)
    print("Email MCP Server - Silver Tier Skill")
    print("=" * 60)
    
    # Get credentials path from environment or default
    credentials_path = os.getenv('GMAIL_CREDENTIALS_PATH')
    
    try:
        server = EmailMCPServer(credentials_path)
        
        print(f"Dry Run Mode: {server.dry_run}")
        print("\nAvailable tools:")
        print("  - send_email")
        print("  - draft_email")
        print("  - list_emails")
        print("  - mark_read")
        print("\nUsage:")
        print('  python scripts/mcp_client.py call -t send_email -p \'{"to": "...", "subject": "...", "body": "..."}\'')
        print("\nServer ready. Press Ctrl+C to stop.")
        print("=" * 60)
        
        # Keep server running
        import time
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\nEmail MCP Server stopped.")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()

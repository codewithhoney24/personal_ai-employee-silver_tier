"""
gmail_watcher.py - Monitor Gmail for new messages (Silver Tier Skill)

This watcher monitors Gmail for unread messages and creates
action files in /Needs_Action for Qwen to process.

Requirements:
    pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib

Setup:
    1. Go to https://console.cloud.google.com/
    2. Create a new project
    3. Enable Gmail API
    4. Create OAuth 2.0 credentials (OAuth client ID > Other)
    5. Download credentials.json to scripts/ folder
    6. Run this script once to authorize
"""

import os
import sys
import time
import logging
from pathlib import Path
from datetime import datetime
import base64
from email import message_from_bytes

# Add parent directory to path for base_watcher import
sys.path.insert(0, str(Path(__file__).parent))

from base_watcher import BaseWatcher

# Google API imports
try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    from google.auth.transport.requests import Request
    GOOGLE_AVAILABLE = True
except ImportError:
    GOOGLE_AVAILABLE = False
    print("WARNING: Google API client not installed.")
    print("Run: pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib")


class GmailWatcher(BaseWatcher):
    """
    Watches Gmail for new unread messages.
    """
    
    SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
    
    def __init__(self, vault_path: str, credentials_path: str = None, check_interval: int = 120):
        """
        Initialize the Gmail watcher.
        
        Args:
            vault_path: Path to the Obsidian vault
            credentials_path: Path to credentials.json (default: scripts/credentials.json)
            check_interval: Seconds between checks (default: 120)
        """
        if not GOOGLE_AVAILABLE:
            raise ImportError(
                "Google API client not installed. Run: pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib"
            )
        
        super().__init__(vault_path, check_interval)
        
        # Set credentials path
        if credentials_path:
            self.credentials_path = Path(credentials_path)
        else:
            self.credentials_path = Path(__file__).parent / 'credentials.json'
        
        self.token_path = Path(__file__).parent / 'token.json'
        # Also check for token in vault folder (for backwards compatibility)
        self.vault_token_path = Path(vault_path) / '.gmail_token.pkl'
        self.service = None
        
        # Connect to Gmail
        self._connect()
        
    def _connect(self):
        """Establish connection to Gmail API."""
        try:
            creds = None
            
            # Load existing token
            if self.token_path.exists():
                creds = Credentials.from_authorized_user_file(str(self.token_path), self.SCOPES)
            
            # Refresh or get new credentials
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    if not self.credentials_path.exists():
                        self.logger.error(
                            f"Credentials file not found at {self.credentials_path}\n"
                            "Please download credentials.json from Google Cloud Console."
                        )
                        raise FileNotFoundError(f"Credentials not found: {self.credentials_path}")
                    
                    flow = InstalledAppFlow.from_client_secrets_file(
                        str(self.credentials_path), self.SCOPES
                    )
                    creds = flow.run_local_server(port=0)
                
                # Save credentials for next run
                with open(self.token_path, 'w') as token:
                    token.write(creds.to_json())
            
            self.service = build('gmail', 'v1', credentials=creds)
            self.logger.info('Connected to Gmail API successfully')
            
        except Exception as e:
            self.logger.error(f'Failed to connect to Gmail: {e}')
            raise
    
    def _decode_message(self, service, user_id, msg_id):
        """Decode a Gmail message."""
        try:
            message = service.users().messages().get(
                userId=user_id, id=msg_id, format='raw'
            ).execute()
            
            # Decode body
            msg_str = base64.urlsafe_b64decode(message['raw'].encode('ASCII'))
            mime_msg = message_from_bytes(msg_str)
            
            # Extract headers
            subject = ''
            from_addr = ''
            date = ''
            
            for header in ['Subject', 'From', 'Date']:
                value = mime_msg.get(header, '')
                if header == 'Subject':
                    subject = value
                elif header == 'From':
                    from_addr = value
                elif header == 'Date':
                    date = value
            
            # Get body
            body = ''
            if mime_msg.is_multipart():
                for part in mime_msg.walk():
                    ctype = part.get_content_type()
                    cdispo = str(part.get("Content-Disposition"))
                    
                    if ctype == "text/plain" and "attachment" not in cdispo:
                        try:
                            body = part.get_payload(decode=True).decode()
                            break
                        except:
                            pass
            else:
                try:
                    body = mime_msg.get_payload(decode=True).decode()
                except:
                    body = mime_msg.get_payload()
            
            # Truncate very long bodies
            if len(body) > 2000:
                body = body[:2000] + "... [truncated]"
            
            return {
                'id': msg_id,
                'subject': subject,
                'from': from_addr,
                'date': date,
                'body': body,
                'snippet': message.get('snippet', '')
            }
            
        except Exception as e:
            self.logger.error(f'Error decoding message: {e}')
            return None
    
    def check_for_updates(self) -> list:
        """
        Check Gmail for new unread messages.
        
        Returns:
            List of new messages
        """
        messages = []
        
        try:
            if self.service:
                results = self.service.users().messages().list(
                    userId='me',
                    q='is:unread',
                    maxResults=10
                ).execute()
                
                msgs = results.get('messages', [])
                
                for msg in msgs:
                    if msg['id'] not in self.processed_ids:
                        full_msg = self._decode_message(self.service, 'me', msg['id'])
                        if full_msg:
                            messages.append(full_msg)
                            self.processed_ids.add(msg['id'])
                            self.logger.info(f"New email from: {full_msg['from']}")
        
        except HttpError as error:
            self.logger.error(f'Gmail API error: {error}')
        except Exception as e:
            self.logger.error(f'Error checking Gmail: {e}')
        
        return messages
    
    def create_action_file(self, message: dict) -> Path:
        """
        Create a .md action file for the email.
        
        Args:
            message: Email message dict
            
        Returns:
            Path to created file
        """
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            # Sanitize subject for Windows filename (remove emojis and special chars)
            safe_subject = self._sanitize_filename(message['subject'])[:50]
            
            action_filename = f'EMAIL_{safe_subject}_{timestamp}.md'
            action_filepath = self.needs_action / action_filename
            
            content = f'''---
type: email
from: {message['from']}
subject: {message['subject']}
received: {datetime.now().isoformat()}
message_id: {message['id']}
priority: medium
status: pending
---

# Email Received

## Header Information
- **From**: {message['from']}
- **Subject**: {message['subject']}
- **Received**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **Message ID**: {message['id']}

## Email Content
{message['body']}

## Suggested Actions
- [ ] Read and understand the email
- [ ] Draft a response if needed
- [ ] Take any required action
- [ ] Mark email as read in Gmail
- [ ] Move to /Done when complete

## Response Draft
*Write your response here if needed*

---
*Created by GmailWatcher v1.0 (Silver Tier)*
'''
            
            action_filepath.write_text(content, encoding='utf-8')
            self.logger.info(f'Created action file: {action_filename}')
            
            return action_filepath
            
        except Exception as e:
            self.logger.error(f'Error creating action file: {e}')
            raise
    
    def _sanitize_filename(self, filename: str) -> str:
        """
        Sanitize filename for Windows compatibility.
        Removes emojis, special characters, and invalid chars.
        """
        import re
        
        # List of characters not allowed in Windows filenames
        invalid_chars = r'[<>:"/\\|？*]'
        
        # Remove invalid characters
        sanitized = re.sub(invalid_chars, '_', filename)
        
        # Remove emojis and non-ASCII characters
        # Keep only ASCII printable characters (space to tilde)
        sanitized = ''.join(char for char in sanitized if 32 <= ord(char) < 127)
        
        # Replace multiple spaces/underscores with single
        sanitized = re.sub(r'[\s_]+', '_', sanitized)
        
        # Remove leading/trailing spaces and dots
        sanitized = sanitized.strip(' _.')
        
        # Ensure not empty
        if not sanitized:
            sanitized = 'unnamed'
        
        return sanitized


def main():
    """Run the Gmail watcher."""
    # Get vault path from command line or use default
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    else:
        vault_path = 'AI_Employee_Vault'
    
    # Get credentials path from command line (optional)
    credentials_path = sys.argv[2] if len(sys.argv) > 2 else None
    
    try:
        watcher = GmailWatcher(vault_path, credentials_path)
        watcher.run()
    except FileNotFoundError as e:
        print(f"Error: {e}")
        print("\nTo set up Gmail Watcher:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Create a new project and enable Gmail API")
        print("3. Create OAuth 2.0 credentials (Application type: Other)")
        print("4. Download credentials.json to scripts/ folder")
        sys.exit(1)
    except Exception as e:
        print(f"Error starting Gmail Watcher: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()

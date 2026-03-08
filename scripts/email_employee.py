"""
email_employee.py - Complete Email Employee (All-in-One)

Complete email automation in ONE script:
1. Watches Gmail for new emails
2. Creates action files in Needs_Action/
3. Moves to In_Progress/
4. Creates draft responses in Pending_Approval/
5. Waits for HUMAN approval (Strict HITL)
6. Sends email when approved (move to Approved/)
7. Archives when rejected (move to Rejected/)
8. Logs everything

Usage:
    python scripts\email_employee.py AI_Employee_Vault 120

Features:
- Gmail API integration
- Strict Human-in-the-Loop approval
- Auto-draft responses
- Approval/Rejection workflow
- Complete audit logging
"""

import os
import sys
import time
import json
import base64
import logging
import shutil
from pathlib import Path
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

# Google API imports
try:
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    from google.auth.transport import Request
    GOOGLE_AVAILABLE = True
except ImportError:
    GOOGLE_AVAILABLE = False
    print("WARNING: Google API client not installed.")
    print("Run: pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib")


class EmailEmployee:
    """Complete Email Employee - Watches, Drafts, Sends with Approval."""

    def __init__(self, vault_path: str, check_interval: int = 120):
        """
        Initialize Email Employee.

        Args:
            vault_path: Path to Obsidian vault
            check_interval: Seconds between Gmail checks (default: 120)
        """
        self.vault_path = Path(vault_path)
        self.check_interval = check_interval

        # Define folders
        self.needs_action = self.vault_path / 'Needs_Action'
        self.in_progress = self.vault_path / 'In_Progress'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.rejected = self.vault_path / 'Rejected'
        self.done = self.vault_path / 'Done'
        self.logs = self.vault_path / 'Logs'

        # Ensure folders exist
        for folder in [self.needs_action, self.in_progress, self.pending_approval,
                       self.approved, self.rejected, self.done, self.logs]:
            folder.mkdir(parents=True, exist_ok=True)

        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger('EmailEmployee')

        # Gmail service
        self.service = None
        self.token_path = Path('scripts/token.json')
        self.credentials_path = Path('scripts/credentials.json')

        # Dry run mode
        self.dry_run = os.getenv('DRY_RUN', 'false').lower() == 'true'

        # Track processed emails
        self.processed_emails = set()
        self._load_processed_cache()

        # Connect to Gmail
        self._connect()

        print("=" * 70)
        print("Email Employee - Complete System (Silver Tier)")
        print("=" * 70)
        print(f"Vault: {self.vault_path.absolute()}")
        print(f"Check Interval: {check_interval} seconds")
        print(f"Dry Run: {self.dry_run}")
        print(f"Gmail Connected: {self.service is not None}")
        print("=" * 70)
        print()
        print("Workflow:")
        print("  Gmail → Needs_Action → In_Progress → Pending_Approval")
        print("                                    ↓")
        print("                    ┌───────────────┴───────────────┐")
        print("                    ↓                               ↓")
        print("              Approved/ → SEND ✅            Rejected/ → NO ❌")
        print("                    ↓                               ↓")
        print("                Done/                          Archived")
        print("=" * 70)
        print()

    def _connect(self):
        """Connect to Gmail API."""
        if not GOOGLE_AVAILABLE:
            self.logger.warning("Google API not available - running in limited mode")
            return

        try:
            creds = None

            if self.token_path.exists():
                creds = Credentials.from_authorized_user_file(str(self.token_path))

            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    if not self.credentials_path.exists():
                        self.logger.warning(f"Credentials not found: {self.credentials_path}")
                        self.logger.info("Run: authorize_gmail.bat")
                        return

                    self.logger.info("Authorization required. Run: authorize_gmail.bat")
                    return

            self.service = build('gmail', 'v1', credentials=creds)
            self.logger.info('Connected to Gmail API successfully')

        except Exception as e:
            self.logger.error(f'Failed to connect to Gmail: {e}')

    def _load_processed_cache(self):
        """Load processed email IDs from cache."""
        cache_file = self.vault_path / '.processed_emails.json'
        if cache_file.exists():
            try:
                with open(cache_file, 'r') as f:
                    self.processed_emails = set(json.load(f))
                self.logger.info(f'Loaded {len(self.processed_emails)} processed emails from cache')
            except:
                self.processed_emails = set()

    def _save_processed_cache(self):
        """Save processed email IDs to cache."""
        cache_file = self.vault_path / '.processed_emails.json'
        with open(cache_file, 'w') as f:
            json.dump(list(self.processed_emails), f, indent=2)

    def check_gmail(self):
        """Check Gmail for new unread emails."""
        if not self.service:
            return []

        try:
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread',
                maxResults=10
            ).execute()

            messages = results.get('messages', [])
            new_emails = []

            for msg in messages:
                if msg['id'] not in self.processed_emails:
                    full_msg = self._get_email_details(msg['id'])
                    if full_msg:
                        new_emails.append(full_msg)
                        self.processed_emails.add(msg['id'])
                        self.logger.info(f"New email from: {full_msg['from']}")

            return new_emails

        except Exception as e:
            self.logger.error(f'Error checking Gmail: {e}')
            return []

    def _get_email_details(self, msg_id: str) -> dict:
        """Get full email details."""
        try:
            message = self.service.users().messages().get(
                userId='me', id=msg_id, format='full'
            ).execute()

            # Extract headers
            headers = message['payload']['headers']
            subject = ''
            from_addr = ''
            date = ''

            for header in headers:
                if header['name'] == 'Subject':
                    subject = header['value']
                elif header['name'] == 'From':
                    from_addr = header['value']
                elif header['name'] == 'Date':
                    date = header['value']

            # Get body
            body = self._get_email_body(message['payload'])

            # Mark as read
            self.service.users().messages().modify(
                userId='me', id=msg_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()

            return {
                'id': msg_id,
                'subject': subject,
                'from': from_addr,
                'date': date,
                'body': body
            }

        except Exception as e:
            self.logger.error(f'Error getting email details: {e}')
            return None

    def _get_email_body(self, payload: dict) -> str:
        """Extract email body from payload."""
        body = ''

        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    if 'data' in part['body']:
                        body = base64.urlsafe_b64decode(part['body']['data']).decode()
                        break
        elif 'body' in payload and 'data' in payload['body']:
            body = base64.urlsafe_b64decode(payload['body']['data']).decode()

        # Truncate long bodies
        if len(body) > 2000:
            body = body[:2000] + '... [truncated]'

        return body

    def create_action_file(self, email: dict) -> Path:
        """Create action file in Needs_Action folder."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_subject = self._sanitize_filename(email['subject'])[:50]
        filename = f'EMAIL_{safe_subject}_{timestamp}.md'
        filepath = self.needs_action / filename

        content = f'''---
type: email
from: {email['from']}
subject: {email['subject']}
received: {datetime.now().isoformat()}
message_id: {email['id']}
priority: medium
status: pending
---

# Email Received

## Header Information
- **From**: {email['from']}
- **Subject**: {email['subject']}
- **Received**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **Message ID**: {email['id']}

## Email Content
{email['body']}

## Suggested Actions
- [ ] Read and understand the email
- [ ] Draft a response if needed
- [ ] Take any required action
- [ ] Mark email as read in Gmail
- [ ] Move to /Done when complete

## Response Draft
*Write your response here if needed*

---
*Created by Email Employee v1.0*
'''

        filepath.write_text(content, encoding='utf-8')
        self.logger.info(f'Created action file: {filename}')

        # Log action
        self._log_action('email_received', filename, email['from'], 'pending')

        return filepath

    def _sanitize_filename(self, filename: str) -> str:
        """Sanitize filename for Windows."""
        import re
        invalid_chars = r'[<>:"/\\|？*]'
        sanitized = re.sub(invalid_chars, '_', filename)
        sanitized = ''.join(char for char in sanitized if 32 <= ord(char) < 127)
        sanitized = re.sub(r'[\s_]+', '_', sanitized)
        sanitized = sanitized.strip(' _.')
        return sanitized or 'unnamed'

    def process_needs_action(self):
        """Process files in Needs_Action folder."""
        if not self.needs_action.exists():
            return

        for file_path in self.needs_action.glob('EMAIL_*.md'):
            if str(file_path) in self.processed_emails:
                continue

            try:
                # Move to In_Progress
                in_progress_path = self.in_progress / file_path.name
                shutil.move(str(file_path), str(in_progress_path))

                # Create draft response
                self._create_draft_response(in_progress_path)

                self.logger.info(f'Processed: {file_path.name}')
                self.processed_emails.add(str(file_path))

            except Exception as e:
                self.logger.error(f'Error processing {file_path.name}: {e}')

    def _create_draft_response(self, file_path: Path):
        """Create draft response in Pending_Approval."""
        try:
            content = file_path.read_text(encoding='utf-8')

            # Extract email data
            email_data = self._parse_frontmatter(content)
            from_addr = email_data.get('from', 'Unknown')
            subject = email_data.get('subject', 'Re: Your Email')

            # Find email body
            original_body = ''
            if '## Email Content' in content:
                start = content.find('## Email Content') + len('## Email Content')
                end = content.find('##', start)
                if end == -1:
                    end = len(content)
                original_body = content[start:end].strip()

            # Create draft
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            draft_filename = f'EMAIL_DRAFT_{file_path.name}'
            draft_path = self.pending_approval / draft_filename

            draft_content = f'''---
type: email_approval
action: send_email
to: {from_addr}
subject: Re: {subject}
created: {timestamp}
status: pending
approval_status: pending
priority: medium
---

# 📧 Email Response for Approval - STRICT HUMAN-IN-THE-LOOP

> ⚠️ **IMPORTANT**: This email will **NOT** be sent until you explicitly approve it.

## Email Details
- **To**: {from_addr}
- **Subject**: Re: {subject}
- **From**: {from_addr}
- **Created**: {timestamp}

---

## Original Email
```
{original_body}
```

---

## Draft Response (Editable)

```
Dear {from_addr.split('@')[0] if '@' in from_addr else 'there'},

Thank you for your email. We have received your message and will respond shortly.

Best regards,
AI Employee Team
```

---

## ✅ APPROVAL REQUIRED - Strict Human-in-the-Loop

### To APPROVE and Send Email:

**Option 1: Move to Approved Folder**
1. Move this file to **`AI_Employee_Vault/Approved/`** folder
2. Email will be sent automatically (checks every 10 seconds)
3. File will be moved to **`Done/`** after sending

**Option 2: Run Approve Command**
```bash
python scripts\\approve_email.py {draft_filename}
```

---

### To REJECT (Do NOT Send):

**Option 1: Move to Rejected Folder**
1. Move this file to **`AI_Employee_Vault/Rejected/`** folder
2. Email will **NOT** be sent
3. File will be archived

**Option 2: Run Reject Command**
```bash
python scripts\\reject_email.py {draft_filename}
```

---

## 📋 Workflow Status

```
Pending_Approval/ → You Review → Move to Approved/ → Email SENT ✅
                      ↓
                  Move to Rejected/ → Email NOT Sent ❌
```

---

### Created by: Email Employee v1.0
### Approval Deadline: {datetime.now().strftime('%Y-%m-%d')} 11:59 PM
'''

            draft_path.write_text(draft_content, encoding='utf-8')
            self.logger.info(f'Created draft: {draft_filename}')

            # Log action
            self._log_action('draft_created', draft_filename, from_addr, 'pending_approval')

        except Exception as e:
            self.logger.error(f'Error creating draft: {e}')

    def _parse_frontmatter(self, content: str) -> dict:
        """Parse YAML frontmatter."""
        data = {}
        lines = content.split('\n')
        in_frontmatter = False

        for line in lines:
            if line.strip() == '---':
                in_frontmatter = not in_frontmatter
                continue
            if in_frontmatter and ':' in line:
                key, value = line.split(':', 1)
                data[key.strip()] = value.strip()

        return data

    def process_approved(self):
        """Process approved emails and send."""
        if not self.approved.exists():
            return

        for file_path in self.approved.glob('EMAIL_DRAFT_*.md'):
            try:
                content = file_path.read_text(encoding='utf-8')

                # Check if approved
                if 'approval_status: approved' not in content and 'status: approved' not in content:
                    # Update status
                    content = content.replace('status: pending', 'status: approved')
                    content = content.replace('approval_status: pending', 'approval_status: approved')
                    file_path.write_text(content, encoding='utf-8')

                # Extract email data
                email_data = self._parse_frontmatter(content)
                to_addr = email_data.get('to', '')
                subject = email_data.get('subject', '')

                # Extract response body
                response_body = self._extract_response_body(content)

                # Send email
                if self.service and not self.dry_run:
                    success = self._send_email(to_addr, subject, response_body)
                else:
                    self.logger.info(f'[DRY RUN] Would send to {to_addr}')
                    success = True

                if success:
                    # Move to Done
                    done_path = self.done / file_path.name
                    shutil.move(str(file_path), str(done_path))

                    self.logger.info(f'Email sent to {to_addr}')
                    self._log_action('email_sent', file_path.name, to_addr, 'sent', 'approved')
                else:
                    self.logger.error(f'Failed to send to {to_addr}')

            except Exception as e:
                self.logger.error(f'Error processing approved {file_path.name}: {e}')

    def _extract_response_body(self, content: str) -> str:
        """Extract response body from draft."""
        if '## Draft Response' in content:
            start = content.find('## Draft Response') + len('## Draft Response')
            # Find code block
            code_start = content.find('```', start)
            if code_start != -1:
                code_start += 3
                code_end = content.find('```', code_start)
                if code_end != -1:
                    return content[code_start:code_end].strip()
        return "Thank you for your email."

    def _send_email(self, to: str, subject: str, body: str) -> bool:
        """Send email via Gmail API."""
        try:
            if not self.service:
                return False

            message = MIMEMultipart()
            message['to'] = to
            message['subject'] = subject
            message.attach(MIMEText(body, 'plain'))

            raw = base64.urlsafe_b64encode(message.as_bytes()).decode()

            sent_message = self.service.users().messages().send(
                userId='me', body={'raw': raw}
            ).execute()

            self.logger.info(f'Email sent: {sent_message["id"]}')
            return True

        except Exception as e:
            self.logger.error(f'Gmail API error: {e}')
            return False

    def process_rejected(self):
        """Archive rejected emails."""
        if not self.rejected.exists():
            return

        # Just log that it's in rejected (already moved by user)
        for file_path in self.rejected.glob('EMAIL_DRAFT_*.md'):
            if str(file_path) not in self.processed_emails:
                self._log_action('email_rejected', file_path.name, '', 'rejected', 'rejected')
                self.processed_emails.add(str(file_path))
                self.logger.info(f'Archived rejected: {file_path.name}')

    def _log_action(self, action_type: str, source: str, target: str,
                    status: str, approval_status: str = 'auto'):
        """Log action to daily log file."""
        try:
            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'action_type': action_type,
                'actor': 'email_employee',
                'source': source,
                'target': target,
                'approval_status': approval_status,
                'status': status
            }

            log_file = self.logs / f'{datetime.now().strftime("%Y-%m-%d")}.json'

            logs = []
            if log_file.exists():
                try:
                    with open(log_file, 'r', encoding='utf-8') as f:
                        logs = json.load(f)
                except:
                    logs = []

            logs.append(log_entry)

            with open(log_file, 'w', encoding='utf-8') as f:
                json.dump(logs, f, indent=2, ensure_ascii=False)

        except Exception as e:
            self.logger.error(f'Error logging: {e}')

    def run(self):
        """Main loop."""
        self.logger.info('Starting Email Employee...')
        self._save_processed_cache()

        try:
            while True:
                # 1. Check Gmail for new emails
                if self.service:
                    new_emails = self.check_gmail()
                    for email in new_emails:
                        self.create_action_file(email)

                # 2. Process Needs_Action
                self.process_needs_action()

                # 3. Process Approved (send emails)
                self.process_approved()

                # 4. Process Rejected (archive)
                self.process_rejected()

                # 5. Save cache
                self._save_processed_cache()

                # Wait
                time.sleep(self.check_interval)

        except KeyboardInterrupt:
            self.logger.info('Email Employee stopped by user')
            self._save_processed_cache()
        except Exception as e:
            self.logger.error(f'Email Employee error: {e}')
            self._save_processed_cache()


def main():
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    else:
        vault_path = 'AI_Employee_Vault'

    check_interval = int(sys.argv[2]) if len(sys.argv) > 2 else 120

    try:
        employee = EmailEmployee(vault_path, check_interval)
        employee.run()
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()

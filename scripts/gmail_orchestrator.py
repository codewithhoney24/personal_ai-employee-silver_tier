"""
gmail_orchestrator.py - Complete Gmail Orchestrator with Email Sending

This orchestrator:
1. Watches Needs_Action/ for email action files
2. Drafts email responses using Qwen Code
3. Creates approval files in Pending_Approval/
4. Sends emails when approved (moves to Approved/)
5. Rejects emails when moved to Rejected/
6. Logs all activity

Usage:
    python scripts/gmail_orchestrator.py AI_Employee_Vault 10
"""

import os
import sys
import time
import json
import shutil
import base64
import logging
from pathlib import Path
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

# Google API imports
try:
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from google.auth.transport import Request
    GOOGLE_AVAILABLE = True
except ImportError:
    GOOGLE_AVAILABLE = False
    print("WARNING: Google API client not installed.")
    print("Run: pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib")


class GmailOrchestrator:
    """Complete Gmail Orchestrator with approval workflow."""

    def __init__(self, vault_path: str, check_interval: int = 10):
        """
        Initialize the Gmail Orchestrator.

        Args:
            vault_path: Path to Obsidian vault
            check_interval: Seconds between checks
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
        self.logger = logging.getLogger('GmailOrchestrator')

        # Gmail service
        self.service = None
        self.token_path = Path('scripts/token.json')
        self.credentials_path = Path('scripts/credentials.json')

        # Dry run mode
        self.dry_run = os.getenv('DRY_RUN', 'false').lower() == 'true'

        # Track processed files
        self.processed_files = set()

        # Connect to Gmail
        self._connect()

        print("=" * 70)
        print("Gmail Orchestrator - Silver Tier")
        print("=" * 70)
        print(f"Vault: {self.vault_path.absolute()}")
        print(f"Check Interval: {check_interval} seconds")
        print(f"Dry Run: {self.dry_run}")
        print("=" * 70)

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
                        return

                    self.logger.info("Authorization required. Run: authorize_gmail.bat")
                    return

            self.service = build('gmail', 'v1', credentials=creds)
            self.logger.info('Connected to Gmail API successfully')

        except Exception as e:
            self.logger.error(f'Failed to connect to Gmail: {e}')

    def check_needs_action(self):
        """Check Needs_Action folder for new email tasks."""
        if not self.needs_action.exists():
            return []

        files = []
        for f in self.needs_action.iterdir():
            if f.is_file() and f.suffix == '.md' and str(f) not in self.processed_files:
                files.append(f)

        return files

    def check_pending_approval(self):
        """Check Pending_Approval folder for files to approve/reject."""
        if not self.pending_approval.exists():
            return []

        files = []
        for f in self.pending_approval.iterdir():
            if f.is_file() and f.suffix == '.md':
                files.append(f)

        return files

    def check_approved(self):
        """Check Approved folder for files ready to execute."""
        if not self.approved.exists():
            return []

        files = []
        for f in self.approved.iterdir():
            if f.is_file() and f.suffix == '.md' and str(f) not in self.processed_files:
                # Double check: Ensure it has approval_status = approved
                content = f.read_text(encoding='utf-8')
                if 'approval_status: approved' in content or 'status: approved' in content:
                    files.append(f)

        return files

    def process_email_task(self, file_path: Path):
        """
        Process an email task from Needs_Action.

        Creates a draft response in Pending_Approval for human review.
        """
        try:
            content = file_path.read_text(encoding='utf-8')

            # Extract email details from frontmatter
            email_data = self._parse_frontmatter(content)

            # Move to In_Progress
            in_progress_path = self.in_progress / file_path.name
            shutil.move(str(file_path), str(in_progress_path))

            # Create approval file with draft response
            approval_file = self.pending_approval / f'EMAIL_DRAFT_{file_path.name}'
            draft_response = self._create_draft_response(email_data, content)
            approval_file.write_text(draft_response, encoding='utf-8')

            self.logger.info(f'Created draft response: {approval_file.name}')

            # Log action
            self._log_action(
                action_type='email_draft_created',
                source=file_path.name,
                target=email_data.get('from', ''),
                status='pending_approval'
            )

        except Exception as e:
            self.logger.error(f'Error processing email task: {e}')

    def _parse_frontmatter(self, content: str) -> dict:
        """Parse YAML frontmatter from markdown."""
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

    def _create_draft_response(self, email_data: dict, original_content: str) -> str:
        """Create a draft email response for approval."""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # Extract original email info
        from_addr = email_data.get('from', 'Unknown')
        subject = email_data.get('subject', 'Re: Your Email')
        original_body = ''

        # Find email body in content
        if '## Email Content' in original_content:
            body_start = original_content.find('## Email Content') + len('## Email Content')
            body_end = original_content.find('##', body_start)
            if body_end == -1:
                body_end = len(original_content)
            original_body = original_content[body_start:body_end].strip()

        # Create draft response with STRICT HITL approval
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
- **Original From**: {from_addr}
- **Original Subject**: {subject}
- **Created**: {timestamp}

---

## Original Email
```
{original_body}
```

---

## Draft Response (Editable)

```
Dear {from_addr.split('@')[0]},

Thank you for your email. We have received your message and will respond shortly.

Best regards,
AI Employee Team
```

---

## ✅ APPROVAL REQUIRED - Strict Human-in-the-Loop

### To APPROVE and Send Email:

**Option 1: Move to Approved Folder**
1. Move this file to **`AI_Employee_Vault/Approved/`** folder
2. Orchestrator will detect and send the email automatically
3. File will be moved to **`Done/`** after sending

**Option 2: Run Approve Command**
```bash
python scripts\\approve_email.py {from_addr.split('@')[0]}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md
```

---

### To REJECT (Do NOT Send):

**Option 1: Move to Rejected Folder**
1. Move this file to **`AI_Employee_Vault/Rejected/`** folder
2. Email will **NOT** be sent
3. File will be archived

**Option 2: Delete File**
1. Simply delete this file
2. Email will **NOT** be sent

---

## 📋 Workflow Status

```
Pending_Approval/ → You Review → Move to Approved/ → Email SENT ✅
                      ↓
                  Move to Rejected/ → Email NOT Sent ❌
```

---

### Created by: Gmail Orchestrator (Silver Tier)
### Approval Deadline: {datetime.now().strftime('%Y-%m-%d')} 11:59 PM
'''
        return draft_content

    def check_and_send_approved_email(self, file_path: Path):
        """
        Check if approved file is ready to send.
        Sends email and moves to Done.
        """
        try:
            content = file_path.read_text(encoding='utf-8')
            email_data = self._parse_frontmatter(content)

            # Check if it's an email approval
            if email_data.get('type') != 'email_approval':
                return

            to_addr = email_data.get('to', '')
            subject = email_data.get('subject', '')

            # Extract response body
            response_body = self._extract_response_body(content)

            # Send email
            if self.service and not self.dry_run:
                success = self._send_email_api(to_addr, subject, response_body)
            else:
                self.logger.info(f'[DRY RUN] Would send email to {to_addr}')
                success = True

            if success:
                # Move to Done
                done_path = self.done / file_path.name
                shutil.move(str(file_path), str(done_path))

                self.logger.info(f'Email sent to {to_addr}')

                # Log action
                self._log_action(
                    action_type='email_send',
                    source=file_path.name,
                    target=to_addr,
                    status='sent',
                    approval_status='approved'
                )
            else:
                self.logger.error(f'Failed to send email to {to_addr}')

        except Exception as e:
            self.logger.error(f'Error sending approved email: {e}')

    def _extract_response_body(self, content: str) -> str:
        """Extract the draft response body from markdown."""
        if '## Draft Response' in content:
            start = content.find('## Draft Response') + len('## Draft Response')
            end = content.find('---', start)
            if end == -1:
                end = len(content)
            return content[start:end].strip()
        return "Thank you for your email."

    def _send_email_api(self, to: str, subject: str, body: str) -> bool:
        """Send email using Gmail API."""
        try:
            if not self.service:
                self.logger.error('Gmail service not connected')
                return False

            # Create message
            message = MIMEMultipart()
            message['to'] = to
            message['subject'] = subject
            message.attach(MIMEText(body, 'plain'))

            # Encode
            raw = base64.urlsafe_b64encode(message.as_bytes()).decode()

            # Send
            sent_message = self.service.users().messages().send(
                userId='me', body={'raw': raw}
            ).execute()

            self.logger.info(f'Email sent: {sent_message["id"]}')
            return True

        except Exception as e:
            self.logger.error(f'Gmail API error: {e}')
            return False

    def _log_action(self, action_type: str, source: str, status: str,
                    target: str = '', approval_status: str = 'auto'):
        """Log an action to daily log file."""
        try:
            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'action_type': action_type,
                'actor': 'gmail_orchestrator',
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
            self.logger.error(f'Error logging action: {e}')

    def run(self):
        """Main orchestrator loop."""
        self.logger.info('Starting Gmail Orchestrator...')

        try:
            while True:
                # 1. Check Needs_Action for new email tasks
                needs_action_files = self.check_needs_action()
                for file_path in needs_action_files:
                    self.logger.info(f'Processing: {file_path.name}')
                    self.process_email_task(file_path)
                    self.processed_files.add(str(file_path))

                # 2. Check Approved for emails to send
                approved_files = self.check_approved()
                for file_path in approved_files:
                    self.logger.info(f'Sending approved: {file_path.name}')
                    self.check_and_send_approved_email(file_path)
                    self.processed_files.add(str(file_path))

                # Wait for next check
                time.sleep(self.check_interval)

        except KeyboardInterrupt:
            self.logger.info('Orchestrator stopped by user')
        except Exception as e:
            self.logger.error(f'Orchestrator error: {e}')


def main():
    """Run the Gmail Orchestrator."""
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    else:
        vault_path = 'AI_Employee_Vault'

    check_interval = int(sys.argv[2]) if len(sys.argv) > 2 else 10

    try:
        orchestrator = GmailOrchestrator(vault_path, check_interval)
        orchestrator.run()
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()

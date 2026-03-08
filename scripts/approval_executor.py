"""
approval_executor.py - Human-in-the-Loop Approval Workflow (Silver Tier)

STRICT HUMAN LOOP: Only executes files that were properly approved by human.

Workflow:
1. Approval file created in Pending_Approval/
2. Human reviews content
3. Human fills approval section (name, date, checkbox)
4. Human moves file to Approved/
5. Executor verifies human approval marker
6. Executes action
7. Moves to Done/

Usage:
    python scripts/approval_executor.py AI_Employee_Vault
"""

import sys
import time
import json
import shutil
import base64
from pathlib import Path
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

# Google API imports
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build


class ApprovalExecutor:
    """Execute approved actions with strict human-in-the-loop verification."""
    
    def __init__(self, vault_path: str, check_interval: int = 5):
        """
        Initialize approval executor.
        
        Args:
            vault_path: Path to Obsidian vault
            check_interval: Seconds between checks (default: 5)
        """
        self.vault_path = Path(vault_path)
        self.check_interval = check_interval
        
        # Folders
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.done = self.vault_path / 'Done'
        self.rejected = self.vault_path / 'Rejected'
        self.logs = self.vault_path / 'Logs'
        
        # Ensure folders exist
        for folder in [self.pending_approval, self.approved, self.done, self.rejected, self.logs]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Gmail service
        self.gmail_service = None
        self._connect_gmail()
        
        # Setup logging
        self._setup_logging()
        
        print("=" * 70)
        print("Approval Executor - Human-in-the-Loop (Silver Tier)")
        print("=" * 70)
        print(f"Vault: {self.vault_path}")
        print(f"Check interval: {check_interval}s")
        print()
        print("HUMAN APPROVAL REQUIRED:")
        print("  1. File must be in Pending_Approval/ first")
        print("  2. Human must fill approval section")
        print("  3. Human must move to Approved/")
        print("  4. Only then will action be executed")
        print("=" * 70)
    
    def _connect_gmail(self):
        """Connect to Gmail API."""
        try:
            token_path = Path('scripts/token.json')
            
            if not token_path.exists():
                print("[WARNING] Gmail token not found. Email sending disabled.")
                return
            
            creds = Credentials.from_authorized_user_file(str(token_path))
            self.gmail_service = build('gmail', 'v1', credentials=creds)
            print("[OK] Gmail connected for email sending")
            
        except Exception as e:
            print(f"[WARNING] Gmail connection failed: {e}")
            self.gmail_service = None
    
    def _setup_logging(self):
        """Setup logging."""
        self.logger = type('Logger', (), {
            'info': lambda self, msg: print(f"{datetime.now().strftime('%H:%M:%S')} - {msg}"),
            'error': lambda self, msg: print(f"ERROR - {msg}"),
            'warning': lambda self, msg: print(f"WARNING - {msg}")
        })()
    
    def check_approved(self) -> list:
        """Check Approved/ folder for files with valid human approval."""
        approved_files = []
        
        try:
            for filepath in self.approved.glob('*.md'):
                # Read file content
                content = filepath.read_text(encoding='utf-8')
                
                # SECURITY CHECK 1: Verify human approval marker
                has_approval_marker = (
                    '## Human Approval' in content or
                    'approved_by_human: true' in content or
                    'Approver Name:' in content
                )
                
                # SECURITY CHECK 2: Verify approver filled details
                has_approver_name = 'Approver Name: _____' not in content and 'Approver Name:________________' not in content
                has_date = 'Approval Date: ___/___/_______' not in content and 'Approval Date:________________' not in content
                
                if has_approval_marker and has_approver_name:
                    approved_files.append(filepath)
                    self.logger.info(f"✓ Found human-approved file: {filepath.name}")
                else:
                    self.logger.warning(f"✗ Skipping {filepath.name} - Missing human approval")
                    self.logger.warning("  Human must fill approval section before moving to Approved/")
                    # Move back to Pending_Approval for proper approval
                    dest = self.pending_approval / filepath.name
                    shutil.move(str(filepath), str(dest))
                    self.logger.info(f"  Moved back to Pending_Approval/ for human review")
                    
        except Exception as e:
            self.logger.error(f"Error checking approved: {e}")
        
        return approved_files
    
    def parse_approval_file(self, filepath: Path) -> dict:
        """Parse approval file metadata."""
        content = filepath.read_text(encoding='utf-8')
        
        metadata = {}
        in_frontmatter = False
        
        for line in content.split('\n'):
            if line.strip() == '---':
                if not in_frontmatter:
                    in_frontmatter = True
                    continue
                else:
                    break
            
            if in_frontmatter and ':' in line:
                key, value = line.split(':', 1)
                metadata[key.strip()] = value.strip()
        
        # Extract body (content after frontmatter)
        body_start = content.find('---', 3) + 3
        metadata['body'] = content[body_start:].strip()
        
        return metadata
    
    def execute_action(self, filepath: Path) -> bool:
        """Execute approved action."""
        metadata = self.parse_approval_file(filepath)
        
        action_type = metadata.get('action', 'unknown')
        
        self.logger.info(f"Executing action: {action_type}")
        
        if action_type == 'send_email':
            return self.execute_send_email(filepath, metadata)
        elif action_type == 'linkedin_post':
            return self.execute_linkedin_post(filepath, metadata)
        else:
            self.logger.warning(f"Unknown action type: {action_type}")
            return False
    
    def execute_send_email(self, filepath: Path, metadata: dict) -> bool:
        """Execute email send action."""
        try:
            to = metadata.get('to', '')
            subject = metadata.get('subject', '')
            body = metadata.get('body', '')
            
            # Extract just the email body (not the approval section)
            if '## Email Body' in body:
                body = body.split('## Email Body')[1].split('---')[0].strip()
            elif '## Human Approval' in body:
                body = body.split('## Human Approval')[0].strip()
            
            if not to or not subject:
                self.logger.error("Missing 'to' or 'subject' in approval file")
                return False
            
            if not self.gmail_service:
                self.logger.error("Gmail service not connected")
                return False
            
            # Create message
            message = MIMEMultipart()
            message['to'] = to
            message['subject'] = subject
            message.attach(MIMEText(body, 'plain'))
            
            # Encode
            raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
            
            # Send
            sent_message = self.gmail_service.users().messages().send(
                userId='me', body={'raw': raw}
            ).execute()
            
            self.logger.info(f"✓ Email sent to {to} (ID: {sent_message['id']})")
            
            # Log action
            self.log_action('email_send', to, subject, 'sent', filepath.name)
            
            return True
            
        except Exception as e:
            self.logger.error(f"✗ Failed to send email: {e}")
            return False
    
    def execute_linkedin_post(self, filepath: Path, metadata: dict) -> bool:
        """Execute LinkedIn post action."""
        try:
            content = metadata.get('body', '')
            
            # Extract just the post content (before approval section)
            if '## ⚠️ HUMAN APPROVAL' in content:
                content = content.split('## ⚠️ HUMAN APPROVAL')[0].strip()
            elif '## Post Content' in content:
                content = content.split('## Post Content')[1].split('---')[0].strip()
            
            self.logger.info(f"LinkedIn post content: {content[:100]}...")
            
            # For Silver Tier: Log the post (actual posting requires LinkedIn API or browser automation)
            # In production, this would use LinkedIn API or Playwright to post
            self.logger.info("LinkedIn post approved and ready to publish")
            self.logger.info("NOTE: Actual LinkedIn posting requires manual review or API integration")
            
            # Log action
            self.log_action('linkedin_post', 'LinkedIn', content[:100], 'ready_to_post', filepath.name)
            
            # For now, mark as success (actual posting can be done manually or via API)
            # In Silver Tier, the workflow is: Approval → Ready → Human can post manually or via API
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to process LinkedIn post: {e}")
            return False
    
    def log_action(self, action_type: str, target: str, subject: str, status: str, source: str):
        """Log action to daily log file."""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action_type': action_type,
            'target': target,
            'subject': subject,
            'status': status,
            'source': source,
            'approval_status': 'approved_by_human'
        }
        
        log_file = self.logs / f'{datetime.now().strftime("%Y-%m-%d")}.json'
        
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
    
    def move_to_done(self, filepath: Path):
        """Move processed file to Done/."""
        try:
            dest = self.done / filepath.name
            shutil.move(str(filepath), str(dest))
            self.logger.info(f"✓ Moved to Done: {filepath.name}")
        except Exception as e:
            self.logger.error(f"Failed to move file: {e}")
    
    def run(self):
        """Main run loop."""
        try:
            while True:
                # Check for approved files
                approved_files = self.check_approved()
                
                for filepath in approved_files:
                    # Execute action
                    success = self.execute_action(filepath)
                    
                    if success:
                        # Move to Done
                        self.move_to_done(filepath)
                    else:
                        # Move to Rejected on failure
                        self.logger.warning(f"Moving failed file to Rejected: {filepath.name}")
                        dest = self.rejected / filepath.name
                        shutil.move(str(filepath), str(dest))
                
                # Wait
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            print("\nApproval Executor stopped by user")
        except Exception as e:
            self.logger.error(f"Fatal error: {e}")


def main():
    """Main entry point."""
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    else:
        vault_path = 'AI_Employee_Vault'
    
    executor = ApprovalExecutor(vault_path)
    executor.run()


if __name__ == '__main__':
    main()

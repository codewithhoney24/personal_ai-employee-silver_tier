"""
approval_workflow.py - HITL Approval Workflow (Silver Tier Skill)

Manages approval requests: creates, tracks, and executes approved actions.

Usage:
    # List pending approvals
    python scripts/approval_workflow.py list
    
    # Create approval request
    python scripts/approval_workflow.py create --type email --to test@example.com
    
    # Execute approved (called by orchestrator)
    python scripts/approval_workflow.py execute
"""

import sys
import json
import shutil
from pathlib import Path
from datetime import datetime, timedelta
import argparse


class ApprovalWorkflow:
    """Manage HITL approval workflow."""
    
    def __init__(self, vault_path: str):
        """Initialize approval workflow."""
        self.vault_path = Path(vault_path)
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.rejected = self.vault_path / 'Rejected'
        self.done = self.vault_path / 'Done'
        self.logs = self.vault_path / 'Logs'
        
        # Ensure folders exist
        for folder in [self.pending_approval, self.approved, self.rejected, self.logs]:
            folder.mkdir(parents=True, exist_ok=True)
    
    def list_pending(self) -> list:
        """List all pending approval requests."""
        pending = []
        
        for filepath in self.pending_approval.glob('*.md'):
            content = filepath.read_text(encoding='utf-8')
            
            # Extract metadata
            metadata = self._parse_frontmatter(content)
            
            pending.append({
                'filename': filepath.name,
                'path': str(filepath),
                'type': metadata.get('type', 'approval_request'),
                'action': metadata.get('action', 'unknown'),
                'created': metadata.get('created', ''),
                'expires': metadata.get('expires', ''),
                'status': metadata.get('status', 'pending')
            })
        
        return pending
    
    def _parse_frontmatter(self, content: str) -> dict:
        """Parse YAML frontmatter from markdown."""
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
        
        return metadata
    
    def create_approval(self, action_type: str, details: dict) -> Path:
        """Create a new approval request."""
        timestamp = datetime.now().isoformat()
        expires = (datetime.now() + timedelta(hours=24)).isoformat()
        
        filename = f"APPROVAL_{action_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        filepath = self.pending_approval / filename
        
        # Build content based on type
        if action_type == 'email':
            content = self._create_email_approval(details, timestamp, expires)
        elif action_type == 'payment':
            content = self._create_payment_approval(details, timestamp, expires)
        elif action_type == 'linkedin_post':
            content = self._create_social_approval(details, timestamp, expires)
        else:
            content = self._create_generic_approval(action_type, details, timestamp, expires)
        
        filepath.write_text(content, encoding='utf-8')
        return filepath
    
    def _create_email_approval(self, details: dict, created: str, expires: str) -> str:
        """Create email approval request."""
        return f'''---
type: approval_request
action: send_email
to: {details.get('to', '')}
subject: {details.get('subject', '')}
created: {created}
expires: {expires}
status: pending
---

# Approval Request: Send Email

## Details
- **To**: {details.get('to', '')}
{f"- **CC**: {details.get('cc', '')}" if details.get('cc') else ''}
- **Subject**: {details.get('subject', '')}

## Content
{details.get('body', '')}

## Approval Reason
{details.get('reason', 'Email requires approval per Company Handbook.')}

---
**To Approve**: Move this file to `/Approved` folder.
**To Reject**: Move this file to `/Rejected` folder with a comment.
'''
    
    def _create_payment_approval(self, details: dict, created: str, expires: str) -> str:
        """Create payment approval request."""
        return f'''---
type: approval_request
action: payment
amount: {details.get('amount', 0)}
recipient: {details.get('recipient', '')}
created: {created}
expires: {expires}
status: pending
---

# Approval Request: Payment

## Details
- **Amount**: ${details.get('amount', 0)}
- **Recipient**: {details.get('recipient', '')}
- **Invoice**: {details.get('invoice', '')}
- **Due Date**: {details.get('due_date', '')}

## Description
{details.get('description', 'Payment request')}

## Approval Reason
Payment requires approval per Company Handbook.

---
**To Approve**: Move this file to `/Approved` folder.
**To Reject**: Move this file to `/Rejected` folder with a comment.
'''
    
    def _create_social_approval(self, details: dict, created: str, expires: str) -> str:
        """Create social media approval request."""
        return f'''---
type: approval_request
action: linkedin_post
platform: LinkedIn
scheduled_time: {details.get('scheduled_time', '')}
created: {created}
expires: {expires}
status: pending
---

# Approval Request: LinkedIn Post

## Details
- **Platform**: LinkedIn
- **Scheduled**: {details.get('scheduled_time', '')}

## Content
{details.get('content', '')}

## Approval Reason
Social media posts require approval before posting.

---
**To Approve**: Move this file to `/Approved` folder.
**To Reject**: Move this file to `/Rejected` folder with a comment.
'''
    
    def _create_generic_approval(self, action_type: str, details: dict, created: str, expires: str) -> str:
        """Create generic approval request."""
        return f'''---
type: approval_request
action: {action_type}
created: {created}
expires: {expires}
status: pending
---

# Approval Request: {action_type.replace('_', ' ').title()}

## Details
{chr(10).join(f"- **{k.replace('_', ' ').title()}**: {v}" for k, v in details.items())}

## Approval Reason
This action requires approval per Company Handbook.

---
**To Approve**: Move this file to `/Approved` folder.
**To Reject**: Move this file to `/Rejected` folder with a comment.
'''
    
    def execute_approved(self) -> list:
        """Execute all approved actions."""
        executed = []
        
        for filepath in self.approved.glob('*.md'):
            content = filepath.read_text(encoding='utf-8')
            metadata = self._parse_frontmatter(content)
            
            action_type = metadata.get('action', 'unknown')
            
            # Log execution
            self._log_execution(action_type, filepath.name, 'executed')
            
            # Move to Done
            dest = self.done / filepath.name
            shutil.move(str(filepath), str(dest))
            
            executed.append({
                'filename': filepath.name,
                'action': action_type,
                'status': 'executed'
            })
        
        return executed
    
    def _log_execution(self, action_type: str, source: str, status: str):
        """Log action execution."""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action_type': action_type,
            'source': source,
            'status': status,
            'approval_status': 'approved'
        }
        
        # Append to daily log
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
    
    def check_expired(self) -> list:
        """Check for expired approval requests."""
        expired = []
        now = datetime.now()
        
        for filepath in self.pending_approval.glob('*.md'):
            content = filepath.read_text(encoding='utf-8')
            metadata = self._parse_frontmatter(content)
            
            expires = metadata.get('expires', '')
            if expires:
                try:
                    expires_dt = datetime.fromisoformat(expires)
                    if expires_dt < now:
                        expired.append({
                            'filename': filepath.name,
                            'expires': expires,
                            'path': str(filepath)
                        })
                except:
                    pass
        
        return expired


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='HITL Approval Workflow')
    subparsers = parser.add_subparsers(dest='command', help='Command to run')
    
    # List command
    list_parser = subparsers.add_parser('list', help='List pending approvals')
    
    # Create command
    create_parser = subparsers.add_parser('create', help='Create approval request')
    create_parser.add_argument('--type', type=str, required=True, help='Approval type (email, payment, linkedin_post)')
    create_parser.add_argument('--to', type=str, help='Recipient (for email)')
    create_parser.add_argument('--subject', type=str, help='Subject (for email)')
    create_parser.add_argument('--body', type=str, help='Body text (for email)')
    create_parser.add_argument('--amount', type=float, help='Amount (for payment)')
    create_parser.add_argument('--recipient', type=str, help='Recipient (for payment)')
    create_parser.add_argument('--content', type=str, help='Content (for social post)')
    
    # Execute command
    exec_parser = subparsers.add_parser('execute', help='Execute approved actions')
    
    # Expired command
    expired_parser = subparsers.add_parser('expired', help='Check expired approvals')
    
    args = parser.parse_args()
    
    # Get vault path
    vault_path = Path('AI_Employee_Vault')
    
    try:
        workflow = ApprovalWorkflow(str(vault_path))
        
        if args.command == 'list':
            pending = workflow.list_pending()
            print(f"Pending Approvals: {len(pending)}")
            print("=" * 60)
            for item in pending:
                print(f"\nFile: {item['filename']}")
                print(f"  Action: {item['action']}")
                print(f"  Created: {item['created']}")
                if item.get('expires'):
                    print(f"  Expires: {item['expires']}")
        
        elif args.command == 'create':
            details = {}
            
            if args.type == 'email':
                details = {
                    'to': args.to,
                    'subject': args.subject,
                    'body': args.body or '',
                    'reason': 'Manual approval request'
                }
            elif args.type == 'payment':
                details = {
                    'amount': args.amount,
                    'recipient': args.recipient,
                    'description': 'Manual payment request'
                }
            elif args.type == 'linkedin_post':
                details = {
                    'content': args.content or '',
                    'scheduled_time': datetime.now().strftime('%Y-%m-%dT09:00:00Z')
                }
            else:
                details = {}
            
            filepath = workflow.create_approval(args.type, details)
            print(f"Created approval request: {filepath}")
            print(f"Location: {filepath.parent}")
            print("\nMove this file to /Approved to approve, /Rejected to cancel.")
        
        elif args.command == 'execute':
            executed = workflow.execute_approved()
            print(f"Executed {len(executed)} approved action(s):")
            for item in executed:
                print(f"  - {item['filename']} ({item['action']})")
        
        elif args.command == 'expired':
            expired = workflow.check_expired()
            if expired:
                print(f"Expired Approvals: {len(expired)}")
                for item in expired:
                    print(f"  - {item['filename']} (expired: {item['expires']})")
            else:
                print("No expired approvals found.")
        
        else:
            parser.print_help()
    
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()

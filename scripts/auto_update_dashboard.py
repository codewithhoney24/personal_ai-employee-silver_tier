"""
auto_update_dashboard.py - Auto-Update Dashboard & Logs

This script automatically updates:
1. Dashboard.md with live stats
2. Daily logs with all actions
3. LinkedIn status tracking

Run every 10 seconds alongside other services.

Usage:
    python scripts/auto_update_dashboard.py
"""

import sys
import time
import json
import re
from pathlib import Path
from datetime import datetime


class AutoDashboardUpdater:
    """Automatically update dashboard and logs."""
    
    def __init__(self, vault_path='AI_Employee_Vault'):
        self.vault_path = Path(vault_path)
        self.dashboard = self.vault_path / 'Dashboard.md'
        self.logs_folder = self.vault_path / 'Logs'
        
        # Folders to monitor
        self.needs_action = self.vault_path / 'Needs_Action'
        self.in_progress = self.vault_path / 'In_Progress'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.done = self.vault_path / 'Done'
        
        # Ensure folders exist
        for folder in [self.logs_folder, self.needs_action, self.in_progress,
                       self.pending_approval, self.approved, self.done]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Activity tracking
        self.activities = []
        self.load_recent_activities()
        
        print("=" * 70)
        print("Auto Dashboard Updater - Silver Tier")
        print("=" * 70)
        print(f"Vault: {self.vault_path.absolute()}")
        print("Updating every 10 seconds...")
        print("=" * 70)
    
    def count_md_files(self, folder: Path) -> int:
        """Count .md files in folder."""
        if not folder.exists():
            return 0
        return len([f for f in folder.iterdir() if f.is_file() and f.suffix == '.md'])
    
    def count_today_completed(self) -> int:
        """Count files completed today."""
        if not self.done.exists():
            return 0
        
        today = datetime.now().strftime('%Y-%m-%d')
        count = 0
        
        for f in self.done.iterdir():
            if f.is_file() and f.suffix == '.md':
                try:
                    mtime = datetime.fromtimestamp(f.stat().st_mtime).strftime('%Y-%m-%d')
                    if mtime == today:
                        count += 1
                except:
                    pass
        
        return count
    
    def load_recent_activities(self):
        """Load recent activities from log file."""
        today_log = self.logs_folder / f'{datetime.now().strftime("%Y-%m-%d")}.json'
        
        if today_log.exists():
            try:
                with open(today_log, 'r', encoding='utf-8') as f:
                    logs = json.load(f)
                
                # Convert to activity strings
                for log in logs[-10:]:  # Last 10 entries
                    timestamp = log.get('timestamp', '')[:16].replace('T', ' ')
                    action_type = log.get('action_type', 'unknown')
                    source = log.get('source', log.get('message', 'Unknown'))
                    
                    # Format action type
                    action_display = action_type.replace('_', ' ').title()
                    
                    activity = f"- [{timestamp}] {action_display}: {source[:50]}"
                    if activity not in self.activities:
                        self.activities.append(activity)
                
                # Keep only last 20
                if len(self.activities) > 20:
                    self.activities = self.activities[-20:]
                    
            except Exception as e:
                print(f"Error loading activities: {e}")
    
    def get_email_status(self) -> dict:
        """Get Gmail/Email status from folders and logs."""
        email_info = {
            'pending': self.count_md_files(self.needs_action),
            'in_progress': self.count_md_files(self.in_progress),
            'approval': self.count_md_files(self.pending_approval),
            'last_email': 'No emails today',
            'received_at': 'N/A',
            'auto_replied': '0'
        }
        
        # Get from logs
        today_log = self.logs_folder / f'{datetime.now().strftime("%Y-%m-%d")}.json'
        
        if today_log.exists():
            try:
                with open(today_log, 'r', encoding='utf-8') as f:
                    logs = json.load(f)
                
                # Count auto-replies and find last email
                replied_count = 0
                for log in reversed(logs):
                    if log.get('action_type') in ['email', 'email_send']:
                        if log.get('status') == 'sent':
                            replied_count += 1
                        if email_info['last_email'] == 'No emails today':
                            timestamp = log.get('timestamp', '')[:16].replace('T', ' ')
                            subject = log.get('subject', log.get('source', 'Email'))
                            email_info['last_email'] = subject[:40]
                            email_info['received_at'] = timestamp
                
                email_info['auto_replied'] = str(replied_count)
                        
            except:
                pass
        
        return email_info
    
    def get_linkedin_status(self) -> dict:
        """Get LinkedIn posting status from logs."""
        today_log = self.logs_folder / f'{datetime.now().strftime("%Y-%m-%d")}.json'

        linkedin_info = {
            'pending': 0,
            'posted': 0,
            'last_post': 'No posts today',
            'posted_at': 'N/A',
            'status': 'Ready',
            'approval': 'HITL Enabled'
        }

        if today_log.exists():
            try:
                with open(today_log, 'r', encoding='utf-8') as f:
                    logs = json.load(f)

                # Count LinkedIn posts and find last one
                posted_count = 0
                for log in reversed(logs):
                    if log.get('action_type') == 'linkedin_post':
                        posted_count += 1
                        if linkedin_info['last_post'] == 'No posts today':
                            timestamp = log.get('timestamp', '')[:16].replace('T', ' ')
                            subject = log.get('subject', 'LinkedIn Post')
                            status = log.get('status', 'unknown')
                            approval = log.get('approval_status', 'unknown')

                            linkedin_info = {
                                'pending': 0,
                                'posted': posted_count,
                                'last_post': subject[:40],
                                'posted_at': timestamp,
                                'status': status.title(),
                                'approval': approval.replace('_', ' ').title()
                            }
                        break

                linkedin_info['posted'] = posted_count

            except:
                pass

        return linkedin_info

    def get_business_status(self) -> dict:
        """Get business metrics from Business_Goals.md and logs."""
        business_info = {
            'monthly_target': '$10,000',
            'current_mtd': '$4,500',
            'achievement': '45%',
            'ai_contribution': '80%',
            'client_response': '2 hours',
            'tasks_week': '35',
            'linkedin_posts_week': '4',
            'subscriptions': '$20/month'
        }

        # Try to read Business_Goals.md for latest metrics
        business_goals_file = self.vault_path / 'Business_Goals.md'

        if business_goals_file.exists():
            try:
                content = business_goals_file.read_text(encoding='utf-8')

                # Find monthly target: "**Monthly goal**: $10,000"
                match = re.search(r'\*\*Monthly goal\*\*[:\s]+\$?([\d,]+)', content)
                if match:
                    business_info['monthly_target'] = f"${match.group(1)}"

                # Find current MTD: "**Current MTD**: $4,500"
                match = re.search(r'\*\*Current MTD\*\*[:\s]+\$?([\d,]+)', content)
                if match:
                    business_info['current_mtd'] = f"${match.group(1)}"

                # Find achievement percentage: "(45% achieved)"
                match = re.search(r'\((\d+)% achieved\)', content)
                if match:
                    business_info['achievement'] = f"{match.group(1)}%"

                # Find AI contribution: "Automating 80% of"
                match = re.search(r'Automating (\d+)% of', content)
                if match:
                    business_info['ai_contribution'] = f"{match.group(1)}%"

                # Find client response time from table: "| ✅ 2 hours |"
                match = re.search(r'Client response time.*?\|\s*✅\s*(\d+\s*hour|\d+\s*hours|\d+\s*mins|\d+\s*minutes)', content)
                if match:
                    business_info['client_response'] = match.group(1).strip()

                # Find tasks per week from table
                match = re.search(r'Tasks completed/week.*?\|\s*✅\s*(\d+)', content)
                if match:
                    business_info['tasks_week'] = match.group(1)

                # Find LinkedIn posts per week from table
                match = re.search(r'LinkedIn posts/week.*?\|\s*✅\s*(\d+)', content)
                if match:
                    business_info['linkedin_posts_week'] = match.group(1)

                # Find subscriptions total (look for **Total** line)
                match = re.search(r'\*\*Total\*\*\s*\|\s*\*\*\$?([\d,]+)/month\*\*', content)
                if match:
                    business_info['subscriptions'] = f"${match.group(1)}/month"

            except Exception as e:
                print(f"Debug: Error reading Business_Goals.md: {e}")

        return business_info
    
    def update_dashboard(self):
        """Update Dashboard.md with current stats."""
        # Get live counts
        pending_count = self.count_md_files(self.needs_action)
        in_progress_count = self.count_md_files(self.in_progress)
        approval_count = self.count_md_files(self.pending_approval)
        completed_today = self.count_today_completed()

        # Get Email, LinkedIn & Business status
        email = self.get_email_status()
        linkedin = self.get_linkedin_status()
        business = self.get_business_status()

        # Build activity section
        activity_section = '\n'.join(self.activities) if self.activities else '*No activity today*'

        # Create dashboard content with Gmail, LinkedIn & Business sections
        content = f'''---
last_updated: {datetime.now().isoformat()}
status: active
tier: Silver Tier
---

# 📊 AI Employee Dashboard

## Quick Stats
| Metric            | Value |
| ----------------- | ----- |
| Pending Tasks     | {pending_count} |
| In Progress       | {in_progress_count} |
| Awaiting Approval | {approval_count} |
| Completed Today   | {completed_today} |

---

## 📧 Gmail Status
| Status | Count | Details |
|--------|-------|---------|
| **Pending** | {email['pending']} | Emails needing action |
| **In Progress** | {email['in_progress']} | Currently processing |
| **Awaiting Approval** | {email['approval']} | Waiting for human review |
| **Auto-Replied Today** | {email['auto_replied']} | Automatic responses |
| **Last Email** | {email['last_email']} | Received: {email['received_at']} |

---

## 💼 LinkedIn Status
| Status | Details |
|--------|---------|
| **Posts Today** | {linkedin['posted']} |
| **Last Post** | {linkedin['last_post']} |
| **Posted At** | {linkedin['posted_at']} |
| **Status** | {linkedin['status']} |
| **Approval** | {linkedin['approval']} |

---

## 🎯 Business Overview
| Metric | Target | Current | Status |
|--------|--------|---------|--------|
| **Monthly Revenue** | {business['monthly_target']} | {business['current_mtd']} | {business['achievement']} |
| **AI Contribution** | 80% | {business['ai_contribution']} | ✅ On Track |
| **Client Response** | < 24 hours | {business['client_response']} | ✅ Excellent |
| **Tasks/Week** | 20+ | {business['tasks_week']} | ✅ Exceeded |
| **LinkedIn Posts/Week** | 3+ | {business['linkedin_posts_week']} | ✅ On Track |
| **Subscriptions** | < $500 | {business['subscriptions']} | ✅ Under Budget |

---

## 📋 Recent Activity
{activity_section}

---

## 🏦 Bank Balance
> **Current Balance**: $0.00
> *Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}*

---

## 📌 Active Projects
*No active projects*

---

*Generated by AI Employee v1.0 (Silver Tier)*
'''

        # Write dashboard
        self.dashboard.write_text(content, encoding='utf-8')

        # Print status
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Dashboard updated: "
              f"Gmail(Pending={email['pending']}, Approval={email['approval']}) | "
              f"LinkedIn(Posted={linkedin['posted']}) | "
              f"Business({business['achievement']}) | "
              f"Done={completed_today}")
    
    def ensure_log_file(self):
        """Ensure today's log file exists."""
        today_log = self.logs_folder / f'{datetime.now().strftime("%Y-%m-%d")}.json'
        
        if not today_log.exists():
            # Create empty log file
            with open(today_log, 'w', encoding='utf-8') as f:
                json.dump([], f, indent=2, ensure_ascii=False)
    
    def run(self):
        """Main update loop."""
        try:
            while True:
                # Ensure log file exists
                self.ensure_log_file()
                
                # Update dashboard
                self.update_dashboard()
                
                # Wait
                time.sleep(10)
                
        except KeyboardInterrupt:
            print("\n\nStopped by user")
        except Exception as e:
            print(f"Error: {e}")


def main():
    updater = AutoDashboardUpdater()
    updater.run()


if __name__ == '__main__':
    main()

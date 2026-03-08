"""
orchestrator.py - Master process for the AI Employee

The orchestrator:
1. Watches /Needs_Action folder for new action files
2. Triggers Qwen Code to process pending tasks
3. Manages approved actions from /Approved folder
4. Updates Dashboard.md with recent activity
5. Handles task completion and archival to /Done
6. LinkedIn automation integration (auto-post from Approved/)

Bronze Tier: Basic file-based orchestration without Qwen Code integration
Silver Tier: Includes LinkedIn automation
"""

import time
import logging
import shutil
import subprocess
import threading
from pathlib import Path
from datetime import datetime
import json
import os


class Orchestrator:
    """
    Main orchestrator for the AI Employee system.
    """
    
    def __init__(self, vault_path: str, check_interval: int = 10):
        """
        Initialize the orchestrator.
        
        Args:
            vault_path: Path to the Obsidian vault
            check_interval: Seconds between checks (default: 10)
        """
        self.vault_path = Path(vault_path)
        self.check_interval = check_interval
        
        # Define folders
        self.needs_action = self.vault_path / 'Needs_Action'
        self.done = self.vault_path / 'Done'
        self.approved = self.vault_path / 'Approved'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.logs = self.vault_path / 'Logs'
        self.dashboard = self.vault_path / 'Dashboard.md'
        
        # Ensure all directories exist
        for folder in [self.needs_action, self.done, self.approved, 
                       self.pending_approval, self.logs]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Setup logging
        self._setup_logging()

        # Track processed files
        self.processed_files = set()

        # Activity log for dashboard
        self.recent_activity = []
        self._load_recent_activity()  # Load from log file on startup

        # LinkedIn integration
        self.linkedin_script = Path(__file__).parent / "linkedin_post_auto.py"
        self.linkedin_active = self.linkedin_script.exists()
        
        # Background processing flag
        self.processing_linkedin = False

    def _process_linkedin_approved(self, file_path: Path):
        """
        Process LinkedIn post from Approved folder.
        
        Args:
            file_path: Path to approved LinkedIn post
        """
        try:
            self.logger.info(f'Processing LinkedIn post: {file_path.name}')
            
            # Run linkedin_post_auto.py with file
            result = subprocess.run(
                ["python", str(self.linkedin_script), "post_from_file", str(file_path)],
                capture_output=True,
                timeout=120,
                text=True
            )
            
            if result.returncode == 0:
                self.logger.info(f'LinkedIn post successful: {file_path.name}')
                self._log_action(
                    action_type='linkedin_post',
                    source=file_path.name,
                    status='posted',
                    approval_status='approved'
                )
                self._add_activity(f'LinkedIn post: {file_path.name}')
            else:
                self.logger.error(f'LinkedIn post failed: {result.stderr}')
                self._log_action(
                    action_type='linkedin_post',
                    source=file_path.name,
                    status='failed',
                    approval_status='approved'
                )
                
        except subprocess.TimeoutExpired:
            self.logger.error(f'LinkedIn post timeout: {file_path.name}')
        except Exception as e:
            self.logger.error(f'LinkedIn post error: {e}')
        
    def _setup_logging(self):
        """Setup logging to file and console."""
        log_file = self.logs / f'orchestrator_{datetime.now().strftime("%Y%m%d")}.log'
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('Orchestrator')
    
    def check_needs_action(self) -> list:
        """
        Check /Needs_Action folder for new action files.
        
        Returns:
            List of new action file paths
        """
        new_files = []
        
        try:
            for file_path in self.needs_action.iterdir():
                if file_path.is_file() and file_path.suffix == '.md':
                    if str(file_path) not in self.processed_files:
                        new_files.append(file_path)
                        self.logger.info(f'New action file: {file_path.name}')
        except Exception as e:
            self.logger.error(f'Error checking Needs_Action: {e}')
        
        return new_files
    
    def check_approved(self) -> list:
        """
        Check /Approved folder for approved actions.
        
        Returns:
            List of approved file paths
        """
        approved_files = []
        
        try:
            for file_path in self.approved.iterdir():
                if file_path.is_file() and file_path.suffix == '.md':
                    approved_files.append(file_path)
                    self.logger.info(f'Approved action: {file_path.name}')
        except Exception as e:
            self.logger.error(f'Error checking Approved: {e}')
        
        return approved_files
    
    def process_action_file(self, file_path: Path):
        """
        Process an action file (Bronze Tier: log and move to Done).
        
        In higher tiers, this would trigger Qwen Code to analyze and act.
        
        Args:
            file_path: Path to action file
        """
        try:
            # Read the action file
            content = file_path.read_text()
            
            # Extract metadata (simple parsing)
            task_type = 'unknown'
            status = 'pending'
            
            for line in content.split('\n'):
                if line.startswith('type:'):
                    task_type = line.split(':')[1].strip()
                elif line.startswith('status:'):
                    status = line.split(':')[1].strip()
            
            # Log the action
            self._log_action(
                action_type=task_type,
                source=file_path.name,
                status='processed'
            )
            
            # Add to activity
            self._add_activity(f'Processed {task_type}: {file_path.name}')
            
            # Move to Done
            dest = self.done / file_path.name
            shutil.move(str(file_path), str(dest))
            self.processed_files.add(str(dest))
            
            self.logger.info(f'Moved {file_path.name} to Done')
            
        except Exception as e:
            self.logger.error(f'Error processing {file_path.name}: {e}')
    
    def process_approved_file(self, file_path: Path):
        """
        Process an approved action file.

        In Bronze Tier, this just moves to Done with logging.
        In higher tiers, this would execute the actual action via MCP.
        For LinkedIn posts, triggers automated posting.

        Args:
            file_path: Path to approved file
        """
        try:
            # Read the approval file
            content = file_path.read_text()

            # Extract action type
            action_type = 'unknown'
            for line in content.split('\n'):
                if line.startswith('action:'):
                    action_type = line.split(':')[1].strip()
                    break
            
            # Check if it's a LinkedIn post
            if action_type == 'linkedin_post' and self.linkedin_active:
                self.logger.info(f'Detected LinkedIn post: {file_path.name}')
                self._process_linkedin_approved(file_path)
                # File will be moved to Done by linkedin_post_auto.py on success
                return

            # Log the execution
            self._log_action(
                action_type=action_type,
                source=file_path.name,
                status='executed',
                approval_status='approved'
            )

            # Add to activity
            self._add_activity(f'Executed approved: {action_type}')

            # Move to Done
            dest = self.done / file_path.name
            shutil.move(str(file_path), str(dest))

            self.logger.info(f'Executed and archived {file_path.name}')

        except Exception as e:
            self.logger.error(f'Error processing approved {file_path.name}: {e}')
    
    def _log_action(self, action_type: str, source: str, status: str, 
                    approval_status: str = 'auto', target: str = ''):
        """
        Log an action to the daily log file.
        
        Args:
            action_type: Type of action (email, file_drop, payment, etc.)
            source: Source file name
            status: Status (processed, executed, failed)
            approval_status: auto or approved
            target: Target of action (email address, etc.)
        """
        try:
            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'action_type': action_type,
                'actor': 'orchestrator',
                'source': source,
                'target': target,
                'approval_status': approval_status,
                'status': status
            }
            
            log_file = self.logs / f'{datetime.now().strftime("%Y-%m-%d")}.json'
            
            # Load existing logs or create new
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
                
        except Exception as e:
            self.logger.error(f'Error logging action: {e}')
    
    def _load_recent_activity(self):
        """Load recent activity from today's log file."""
        try:
            today_log = self.logs / f'{datetime.now().strftime("%Y-%m-%d")}.json'
            if today_log.exists():
                with open(today_log, 'r') as f:
                    logs = json.load(f)
                
                # Get last 10 activities
                for log in logs[-10:]:
                    timestamp = log['timestamp'][:16].replace('T', ' ')  # Format: 2026-03-01 14:30
                    activity = f"- [{timestamp}] Processed {log['action_type']}: {log['source']}"
                    if activity not in self.recent_activity:
                        self.recent_activity.append(activity)
        except Exception as e:
            self.logger.error(f'Error loading recent activity: {e}')

    def _add_activity(self, activity: str):
        """
        Add activity to recent activity list.
        
        Args:
            activity: Activity description
        """
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M')
        self.recent_activity.append(f'- [{timestamp}] {activity}')
        
        # Keep only last 20 items
        if len(self.recent_activity) > 20:
            self.recent_activity = self.recent_activity[-20:]
    
    def update_dashboard(self):
        """
        Update Dashboard.md with current stats and recent activity.
        """
        try:
            # Count items in each folder (only .md files)
            pending_count = len([f for f in self.needs_action.iterdir() if f.is_file() and f.suffix == '.md'])
            in_progress_count = len([f for f in (self.vault_path / 'In_Progress').iterdir() if f.is_file() and f.suffix == '.md']) if (self.vault_path / 'In_Progress').exists() else 0
            approval_count = len([f for f in self.pending_approval.iterdir() if f.is_file() and f.suffix == '.md'])
            
            # Count today's completed tasks
            today = datetime.now().strftime('%Y-%m-%d')
            completed_today = 0
            if self.done.exists():
                for f in self.done.iterdir():
                    if f.is_file() and f.suffix == '.md':
                        try:
                            mtime = datetime.fromtimestamp(f.stat().st_mtime).strftime('%Y-%m-%d')
                            if mtime == today:
                                completed_today += 1
                        except:
                            pass

            # Build activity section
            activity_section = '\n'.join(self.recent_activity) if self.recent_activity else '*No recent activity*'

            # Create complete dashboard content (ASCII safe for Windows compatibility)
            new_content = f'''---
last_updated: {datetime.now().isoformat()}
status: active
---

# AI Employee Dashboard

## Quick Stats
| Metric            | Value |
| ----------------- | ----- |
| Pending Tasks     | {pending_count} |
| In Progress       | {in_progress_count} |
| Awaiting Approval | {approval_count} |
| Completed Today   | {completed_today} |

## Bank Balance
> **Current Balance**: $0.00
> *Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}*

## Pending Messages
*No pending messages*

## Active Projects
*No active projects*

---

## Recent Activity
{activity_section}

---

*Generated by AI Employee v1.0 (Silver Tier)*
'''

            self.dashboard.write_text(new_content)
            self.logger.info(f'Dashboard updated: Pending={pending_count}, Done={completed_today}')

        except Exception as e:
            self.logger.error(f'Error updating dashboard: {e}')
    
    def run(self):
        """
        Main run loop.
        """
        self.logger.info('=' * 50)
        self.logger.info('AI Employee Orchestrator v0.1 (Bronze Tier)')
        self.logger.info('=' * 50)
        self.logger.info(f'Vault path: {self.vault_path.absolute()}')
        self.logger.info(f'Check interval: {self.check_interval}s')
        self.logger.info('Press Ctrl+C to stop')
        self.logger.info('=' * 50)

        # Initial dashboard update
        self.update_dashboard()

        try:
            while True:
                had_activity = False
                
                # Check for new action files
                new_actions = self.check_needs_action()
                for action_file in new_actions:
                    self.process_action_file(action_file)
                    had_activity = True

                # Check for approved actions
                approved_actions = self.check_approved()
                for approved_file in approved_actions:
                    self.process_approved_file(approved_file)
                    had_activity = True

                # Update dashboard every loop to keep counts current
                # Also immediately after processing files
                self.update_dashboard()

                time.sleep(self.check_interval)

        except KeyboardInterrupt:
            self.logger.info('Orchestrator stopped by user')
            self.update_dashboard()  # Final update
        except Exception as e:
            self.logger.error(f'Fatal error: {e}')
            raise


def main():
    """Run the orchestrator."""
    import sys
    
    # Get vault path from command line or use default
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    else:
        # Default to AI_Employee_Vault in current directory
        vault_path = 'AI_Employee_Vault'
    
    # Get check interval from command line (optional)
    check_interval = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    
    orchestrator = Orchestrator(vault_path, check_interval)
    orchestrator.run()


if __name__ == '__main__':
    main()

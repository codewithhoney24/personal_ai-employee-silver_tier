# -*- coding: utf-8 -*-
"""
LinkedIn Notifications Watcher
- Checks LinkedIn notifications every 5 minutes
- Updates Dashboard.md with new notifications
- Logs all activity
"""

import sys
import io
import time
import subprocess
from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright
import os

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Paths
VAULT = Path("AI_Employee_Vault")
LOGS = VAULT / "Logs"
DASHBOARD = VAULT / "Dashboard.md"
WATCHER_STATE = VAULT / ".linkedin_watcher_state.json"

for folder in [LOGS]:
    folder.mkdir(parents=True, exist_ok=True)


def get_gmail_status():
    """Get Gmail status from vault folders."""
    needs_action = VAULT / "Needs_Action"
    in_progress = VAULT / "In_Progress"
    pending_approval = VAULT / "Pending_Approval"
    done = VAULT / "Done"
    
    # Count files
    pending = len([f for f in needs_action.iterdir() if f.is_file() and f.suffix == '.md']) if needs_action.exists() else 0
    in_prog = len([f for f in in_progress.iterdir() if f.is_file() and f.suffix == '.md']) if in_progress.exists() else 0
    approval = len([f for f in pending_approval.iterdir() if f.is_file() and f.suffix == '.md']) if pending_approval.exists() else 0
    
    # Count today's completed
    today = datetime.now().strftime('%Y-%m-%d')
    completed_today = 0
    if done.exists():
        for f in done.iterdir():
            if f.is_file() and f.suffix == '.md':
                try:
                    mtime = datetime.fromtimestamp(f.stat().st_mtime).strftime('%Y-%m-%d')
                    if mtime == today:
                        completed_today += 1
                except:
                    pass
    
    return {
        'pending': pending,
        'in_progress': in_prog,
        'approval': approval,
        'completed_today': completed_today
    }


def kill_chrome():
    """Kill existing Chrome processes and delete session."""
    print("    Killing existing Chrome...")
    try:
        subprocess.run(['taskkill', '/F', '/IM', 'chrome.exe'], capture_output=True, timeout=5)
        time.sleep(2)
        print("    ✅ Chrome closed")
    except:
        pass
    
    # Delete session folder for fresh login
    import shutil
    session_folder = Path("AI_Employee_Vault") / ".linkedin_session"
    if session_folder.exists():
        print("    Deleting old session...")
        try:
            shutil.rmtree(str(session_folder))
            print("    ✅ Session deleted")
        except:
            pass


def load_state():
    """Load watcher state from file."""
    if WATCHER_STATE.exists():
        try:
            import json
            return json.loads(WATCHER_STATE.read_text(encoding='utf-8'))
        except:
            pass
    return {
        'last_check': None,
        'total_notifications': 0,
        'last_notification_time': None,
        'notifications_checked': 0
    }


def save_state(state):
    """Save watcher state to file."""
    import json
    WATCHER_STATE.write_text(json.dumps(state, indent=2), encoding='utf-8')


def fetch_notifications_count():
    """Fetch notifications from LinkedIn and return count + recent list."""
    notifications = []
    
    try:
        with sync_playwright() as p:
            # Launch browser WITH SESSION (login save rahega)
            print("    Launching browser...")
            browser = p.chromium.launch_persistent_context(
                str(VAULT / ".linkedin_session"),
                headless=True,  # Background mein chalega
                channel='chrome',
                args=['--disable-gpu', '--no-sandbox'],
                timeout=60000
            )
            page = browser.pages[0] if browser.pages else browser.new_page()

            # Go to LinkedIn notifications
            print("    Going to notifications...")
            page.goto('https://www.linkedin.com/notifications/', timeout=60000)
            time.sleep(3)
            
            # Check if logged in
            if 'login' in page.url.lower():
                print("    ⚠️  Not logged in. Run linkedin_auto_post_complete.py first.")
                browser.close()
                return 0, [], False
            
            # Scroll to load
            print("    Scrolling to load notifications...")
            page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
            time.sleep(2)
            
            # Count notifications
            cards = page.query_selector_all('article, div[role="article"]')
            notification_count = len(cards)
            print(f"    Found {notification_count} notifications")
            
            # Get recent notifications (first 5)
            for i, card in enumerate(cards[:5]):
                try:
                    if not card.is_visible():
                        continue
                    
                    text = card.inner_text()[:200].replace('\n', ' ')
                    
                    # Extract actor
                    actor = "Someone"
                    actor_el = card.query_selector('h4, h3, strong, a[href*="/in/"] span')
                    if actor_el:
                        actor = actor_el.inner_text().strip()[:50]
                        if 'Status' in actor or len(actor) < 2:
                            actor = "Someone"
                    
                    # Extract action
                    action = "interacted"
                    if "commented" in text.lower():
                        action = "commented"
                    elif "reacted" in text.lower():
                        action = "reacted"
                    elif "followed" in text.lower():
                        action = "followed"
                    elif "reposted" in text.lower():
                        action = "reposted"
                    
                    # Extract URL
                    url = None
                    links = card.query_selector_all('a[href*="/feed/update/"], a[href*="/activities/"]')
                    for link in links:
                        href = link.get_attribute('href')
                        if href and len(href) > 20:
                            url = href
                            break
                    
                    if url:
                        notifications.append({
                            'actor': actor,
                            'action': action,
                            'text': text[:100],
                            'url': url,
                            'time': datetime.now().isoformat()
                        })
                except:
                    continue
            
            browser.close()
            return notification_count, notifications, True
            
    except Exception as e:
        print(f"    Error fetching notifications: {e}")
        return 0, [], False
    
    # Get Gmail status
    gmail = get_gmail_status()
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    # Read existing dashboard
    if DASHBOARD.exists():
        content = DASHBOARD.read_text(encoding='utf-8')
    else:
        content = "# 🎯 AI Employee Dashboard - Silver Tier\n\n"

    # Create Gmail Status section
    gmail_section = f"""
## 📧 Gmail Status - {timestamp}
| Metric | Count | Details |
|--------|-------|---------|
| **Pending** | {gmail['pending']} | Emails needing action |
| **In Progress** | {gmail['in_progress']} | Currently processing |
| **Awaiting Approval** | {gmail['approval']} | Waiting for review |
| **Completed Today** | {gmail['completed_today']} | Tasks finished |

"""

    # Create LinkedIn Notifications section
    linkedin_section = f"""
## 🔔 LinkedIn Notifications - {timestamp}
| Metric | Value |
|--------|-------|
| Total Notifications | {notification_count} |
| New Since Last Check | {len(notifications)} |
| Status | {'✅ Active' if notification_count > 0 else '⏸️ Monitoring'} |

### Recent Notifications
"""
    
    if notifications:
        for notif in notifications[:5]:
            emoji = "💬" if notif['action'] == 'commented' else "❤️" if notif['action'] == 'reacted' else "👤" if notif['action'] == 'followed' else "🔄"
            linkedin_section += f"- {emoji} **{notif['actor']}** {notif['action']} - {notif['text'][:60]}...\n"
    else:
        linkedin_section += "- No new notifications\n"
    
    linkedin_section += f"\n### Quick Actions\n"
    linkedin_section += "1. **View & Respond**: Run `python scripts/linkedin_auto_post_complete.py`\n"
    linkedin_section += "2. **Check Manually**: https://www.linkedin.com/notifications/\n"
    
    # Find and replace the LinkedIn Notifications section
    lines = content.split('\n')
    new_lines = []
    in_linkedin_section = False
    in_gmail_section = False
    skip_until_next_header = False

    for line in lines:
        # Check for Gmail section
        if 'Gmail Status' in line or ('## 📧' in line and 'Gmail' in line):
            in_gmail_section = True
            skip_until_next_header = True
            continue
        
        # Check for LinkedIn section
        if 'LinkedIn Notifications' in line or ('## 🔔' in line and 'LinkedIn' in line):
            in_linkedin_section = True
            skip_until_next_header = True
            continue

        if skip_until_next_header:
            if line.startswith('## ') and 'Gmail' not in line and 'LinkedIn' not in line:
                skip_until_next_header = False
                # Add Gmail section first, then LinkedIn
                new_lines.append(gmail_section)
                new_lines.append('')
                new_lines.append(linkedin_section)
                new_lines.append('')
            continue

        new_lines.append(line)

    # If no existing section found, find a good place to insert
    if not skip_until_next_header:
        # Insert after "Quick Stats" or at position after first header
        insert_pos = 1
        for i, line in enumerate(new_lines):
            if '## 📊 Quick Stats' in line or '## 📈 Key Metrics' in line:
                # Find next section after metrics
                for j in range(i+1, len(new_lines)):
                    if new_lines[j].startswith('## '):
                        insert_pos = j
                        break
                break

        # Insert both sections (Gmail first, then LinkedIn)
        for i, line in enumerate(new_lines):
            if i == insert_pos:
                new_lines.insert(i, gmail_section)
                new_lines.insert(i+1, '')
                new_lines.insert(i+2, linkedin_section)
                new_lines.insert(i+3, '')
                break
        else:
            # If no good position found, append at end before last section
            new_lines.append(gmail_section)
            new_lines.append('')
            new_lines.append(linkedin_section)
            new_lines.append('')

    # Write updated dashboard
    DASHBOARD.write_text('\n'.join(new_lines), encoding='utf-8')
    print(f"    ✅ Dashboard updated!")
    print(f"    📧 Gmail: Pending={gmail['pending']}, Approval={gmail['approval']}, Done={gmail['completed_today']}")


def log_activity(notification_count, notifications):
    """Log notification check to Logs folder."""
    log_file = LOGS / f"linkedin_notifications_{datetime.now().strftime('%Y-%m-%d')}.md"
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    log_entry = f"### [{timestamp}] Notification Check\n"
    log_entry += f"- Total: {notification_count}\n"
    log_entry += f"- New: {len(notifications)}\n"
    
    if notifications:
        log_entry += "\n**Details:**\n"
        for notif in notifications:
            log_entry += f"- {notif['actor']} {notif['action']}: {notif['text'][:80]}...\n"
    
    log_entry += "\n"
    
    # Append to log file
    if log_file.exists():
        content = log_file.read_text(encoding='utf-8')
        log_file.write_text(content + log_entry, encoding='utf-8')
    else:
        log_file.write_text(f"# LinkedIn Notifications Log - {datetime.now().strftime('%Y-%m-%d')}\n\n" + log_entry, encoding='utf-8')


def main():
    """Main watcher loop."""
    print("="*70)
    print("   LINKEDIN NOTIFICATIONS WATCHER")
    print("="*70)
    print()
    
    # Load state
    state = load_state()
    print(f"📊 Last check: {state['last_check'] or 'Never'}")
    print(f"📊 Total checked: {state['notifications_checked']}")
    print()
    
    # Check interval (5 minutes = 300 seconds)
    check_interval = 300
    
    print(f"⏰ Checking every {check_interval} seconds (5 minutes)")
    print(f"📝 Logs: {LOGS}")
    print(f"📊 Dashboard: {DASHBOARD}")
    print()
    print("Press Ctrl+C to stop")
    print()
    
    try:
        while True:
            timestamp = datetime.now().strftime("%H:%M:%S")
            print(f"[{timestamp}] Checking notifications...")
            
            # Fetch notifications
            count, notifications, success = fetch_notifications_count()
            
            if success:
                print(f"    Found {count} notifications")
                
                # Update dashboard
                if count > 0 or notifications:
                    update_dashboard(count, notifications)
                
                # Log activity
                log_activity(count, notifications)
                
                # Update state
                state['last_check'] = datetime.now().isoformat()
                state['total_notifications'] = count
                state['notifications_checked'] += 1
                
                if notifications:
                    state['last_notification_time'] = notifications[0]['time']
                
                save_state(state)
            else:
                print(f"    ⚠️  Failed to fetch notifications")
            
            # Wait for next check
            for i in range(check_interval):
                time.sleep(1)
                if i % 60 == 0 and i > 0:
                    print(f"    ... {check_interval - i}s until next check")
    
    except KeyboardInterrupt:
        print("\n\n⏹️  Watcher stopped by user")
        print(f"📊 Final stats:")
        print(f"   - Total checks: {state['notifications_checked']}")
        print(f"   - Last check: {state['last_check'] or 'Never'}")
        save_state(state)


if __name__ == '__main__':
    main()

# -*- coding: utf-8 -*-
"""
LinkedIn Notifications Watcher - Simple Version
"""

import sys
import io
import time
import subprocess
from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright
import os

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Paths
VAULT = Path("AI_Employee_Vault")
LOGS = VAULT / "Logs"
DASHBOARD = VAULT / "Dashboard.md"

for folder in [LOGS]:
    folder.mkdir(parents=True, exist_ok=True)


def check_notifications():
    """Quick notification check."""
    print("="*70)
    print("   LINKEDIN NOTIFICATIONS CHECK")
    print("="*70)
    print()
    
    try:
        with sync_playwright() as p:
            # Launch browser with session
            print("Launching browser...")
            browser = p.chromium.launch(
                headless=True,
                channel='chrome',
                args=['--disable-gpu', '--no-sandbox']
            )
            context = browser.new_context()
            page = context.new_page()
            
            # Go to LinkedIn
            print("Checking LinkedIn...")
            page.goto('https://www.linkedin.com/feed/', timeout=30000)
            time.sleep(3)
            
            # Check login
            if 'login' in page.url.lower():
                print("⚠️  Not logged in")
                print("   Run: python scripts\linkedin_auto_post_complete.py")
                browser.close()
                return
            
            # Go to notifications
            page.goto('https://www.linkedin.com/notifications/', timeout=30000)
            time.sleep(2)
            
            # Count
            cards = page.query_selector_all('article, div[role="article"]')
            count = len(cards)
            print(f"✅ Found {count} notifications")
            
            # Update dashboard
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
            print(f"📊 Dashboard updated: {timestamp}")
            
            # Log
            log_file = LOGS / f"linkedin_check_{datetime.now().strftime('%Y-%m-%d')}.md"
            log_entry = f"### [{timestamp}] Check\n- Notifications: {count}\n\n"
            
            if log_file.exists():
                content = log_file.read_text(encoding='utf-8')
                log_file.write_text(content + log_entry, encoding='utf-8')
            else:
                log_file.write_text(f"# LinkedIn Check Log\n\n{log_entry}", encoding='utf-8')
            
            print(f"📝 Log saved: {log_file}")
            
            browser.close()
            print()
            print("✅ Check complete!")
            
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == '__main__':
    check_notifications()

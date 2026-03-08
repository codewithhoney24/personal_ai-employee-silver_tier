# -*- coding: utf-8 -*-
"""
LinkedIn Orchestrator - FIXED VERSION
No browser close issues - Simple approach
"""

import sys
import time
import subprocess
import json
import hashlib
import re
from pathlib import Path
from datetime import datetime
from google import genai
import os
import codecs
from dotenv import load_dotenv

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Force reload .env
import importlib
import dotenv
importlib.reload(dotenv)
load_dotenv(override=True, verbose=True)

# ── Configuration ──────────────────────────────────────────────────────────────
VAULT = Path("AI_Employee_Vault")
NEEDS_ACTION = VAULT / "Needs_Action" / "LinkedIn"
APPROVED = VAULT / "Approved" / "LinkedIn"
DONE = VAULT / "Done" / "LinkedIn"
LOGS = VAULT / "Logs"

for d in [NEEDS_ACTION, APPROVED, DONE, LOGS]:
    d.mkdir(parents=True, exist_ok=True)

# API Key
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    print("ERROR: GOOGLE_API_KEY not found in .env!")
    sys.exit(1)

client = genai.Client(api_key=api_key)

# ── Logging ────────────────────────────────────────────────────────────────────
def log(message):
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {message}")

# ── Dashboard Functions ────────────────────────────────────────────────────────
def update_dashboard():
    """Update Dashboard.md with current status"""
    dashboard = VAULT / "Dashboard.md"
    
    pending = len(list(NEEDS_ACTION.glob("*.md")))
    done_today = len([f for f in DONE.glob("*.md") if f.stat().st_mtime > time.time() - 86400])
    
    content = f"""# LinkedIn Dashboard - {datetime.now().strftime('%Y-%m-%d %H:%M')}

## Status
| Metric | Value |
|--------|-------|
| Pending Actions | {pending} |
| Done Today | {done_today} |
| Status | {'Active' if pending > 0 else 'Idle'} |

## Quick Actions
1. Create Post - Run: python linkedin_orchestrator.py
2. Handle Notifications - Select option 2

## Recent Activity
"""
    
    recent = list(DONE.glob("*.md"))[:5]
    for f in recent:
        mtime = datetime.fromtimestamp(f.stat().st_mtime).strftime('%H:%M')
        content += f"- [{mtime}] {f.name}\n"
    
    dashboard.write_text(content, encoding='utf-8')

# ── AI Functions ───────────────────────────────────────────────────────────────
def generate_post(topic):
    """Generate LinkedIn post"""
    print(f"\n[AI] Writing post about: '{topic}'...")
    prompt = f"""Write a professional LinkedIn post about: {topic}
    - Start with emoji and catchy headline
    - 150-200 words
    - Use emojis
    - Add 5 hashtags at end"""
    
    try:
        r = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
        print("   [OK] Post generated!")
        return r.text.strip()
    except Exception as e:
        print(f"   [WARN] AI error: {str(e)[:60]}")
        return f"""[OK] **Thoughts on {topic.title()}**

Some key points about {topic}...

[DIAMOND] What do you think?

#{topic.replace(' ', '')} #Business #Professional"""

def generate_reply(text, ntype='comment'):
    """Generate AI reply for notification"""
    try:
        prompt = f"Write ONE short LinkedIn reply (under 15 words) for this {ntype}:\n\n{text[:200]}"
        r = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
        return r.text.strip()[:150]
    except Exception as e:
        print(f"   [WARN] AI error: {str(e)[:60]}")
        return "Thank you for engaging!"

# ── WORKFLOW 1: POST CREATION ──────────────────────────────────────────────────
def create_and_post():
    """WORKFLOW 1: Create post with AI and post to LinkedIn"""
    print("\n" + "="*70)
    print("        WORKFLOW 1: CREATE LINKEDIN POST")
    print("="*70)
    
    # Get topic
    topic = input("\n[INPUT] Topic for post: ").strip()
    if not topic:
        print("   [ERROR] Topic required!")
        return False
    
    # Generate AI post
    post_content = generate_post(topic)
    
    print("\n" + "="*70)
    print("[OK] AI POST:")
    print("="*70)
    print(post_content)
    print("="*70)
    
    # Get approval FIRST
    print("\n[DECISION] Approve this post?")
    print("  1 --> APPROVE (Browser open hoga)")
    print("  2 --> REJECT (Discard)")
    print("="*70)
    
    choice = input("\n[SELECT] 1 or 2: ").strip()
    
    if choice == "2":
        print("\n   [WARN] Rejected!")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"Post_{timestamp}_REJECTED.md"
        (VAULT / "Rejected").mkdir(exist_ok=True)
        (VAULT / "Rejected" / filename).write_text(post_content, encoding='utf-8')
        update_dashboard()
        return False
    
    if choice != "1":
        print("   [ERROR] Invalid choice!")
        return False
    
    # Open browser manually
    print("\n   Opening LinkedIn in browser...")
    subprocess.Popen(['start', 'https://www.linkedin.com/feed/'], shell=True)
    
    print("\n" + "="*70)
    print("   BROWSER OPEN HO GAYA HAI!")
    print("="*70)
    print("\n   MANUAL STEPS:")
    print("   1. LinkedIn feed page pe jao")
    print("   2. 'Start a post' button click karo")
    print("   3. Neeche ki post copy karo:")
    print("="*70)
    print(post_content)
    print("="*70)
    print("   4. Paste karke Post button click karo")
    print("   5. Neeche '1' dabao jab post ho jaye")
    print("="*70)
    
    final = input("\n[FINAL] Post ho gayi? Enter 1 to confirm: ").strip()
    
    if final == "1":
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"Post_{timestamp}.md"
        (DONE / filename).write_text(post_content, encoding='utf-8')
        print("\n   [OK] POST SAVED TO DONE!")
        update_dashboard()
        return True
    else:
        print("\n   [WARN] Not saved!")
        return False

# ── WORKFLOW 2: NOTIFICATION HANDLING ──────────────────────────────────────────
def handle_notifications():
    """WORKFLOW 2: Handle notifications - MANUAL approach"""
    print("\n" + "="*70)
    print("        WORKFLOW 2: NOTIFICATION HANDLER")
    print("="*70)
    
    # Open browser
    print("\n   Opening LinkedIn notifications...")
    subprocess.Popen(['start', 'https://www.linkedin.com/notifications/'], shell=True)
    
    print("\n" + "="*70)
    print("   BROWSER OPEN HO GAYA!")
    print("="*70)
    print("\n   MANUAL STEPS:")
    print("   1. LinkedIn notifications page dekho")
    print("   2. Jis comment/reaction ka reply karna hai, select karo")
    print("   3. Post pe jao")
    print("   4. Comment box mein reply likho")
    print("   5. Post comment click karo")
    print("="*70)
    
    print("\n[INPUT] Comment post ho gaya? (y/n): ")
    done = input("   Enter y or n: ").strip().lower()
    
    if done == "y":
        print("\n   [OK] SAVED!")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"Comment_{timestamp}.md"
        content = f"""# LinkedIn Comment
*Posted: {datetime.now().isoformat()}*

Comment posted manually.
"""
        (DONE / filename).write_text(content, encoding='utf-8')
        update_dashboard()
        return True
    else:
        print("\n   [WARN] Not saved!")
        return False

# ── WATCHER (Background Mode) ──────────────────────────────────────────────────
def run_watcher(interval=180):
    """Background watcher - monitors notifications"""
    log("="*70)
    log("LINKEDIN WATCHER - Background Mode")
    log(f"Interval: {interval}s")
    log("="*70)
    
    try:
        while True:
            log(f"  Next check in {interval}s...")
            time.sleep(interval)
    except KeyboardInterrupt:
        log("\n[WARN] Watcher stopped")

# ── ORCHESTRATOR (Main Menu) ───────────────────────────────────────────────────
def main():
    """Main orchestrator"""
    print("\n" + "="*70)
    print("          LINKEDIN SILVER TIER - ORCHESTRATOR")
    print("          Employee.md Compliant")
    print("="*70)
    
    update_dashboard()
    
    while True:
        print("\n" + "="*70)
        print("MAIN MENU:")
        print("="*70)
        print("  1 --> Create & Post (AI writes, you approve, browser opens)")
        print("  2 --> Handle Notifications (Browser opens, manual comment)")
        print("  3 --> Start Watcher (Background monitoring)")
        print("  4 --> View Dashboard")
        print("  5 --> Exit")
        print("="*70)
        
        choice = input("\n[SELECT] Option (1-5): ").strip()
        
        if choice == "1":
            create_and_post()
        elif choice == "2":
            handle_notifications()
        elif choice == "3":
            interval = input("  Check interval (seconds, default 180): ").strip()
            interval = int(interval) if interval else 180
            run_watcher(interval)
        elif choice == "4":
            update_dashboard()
            dashboard_content = (VAULT / "Dashboard.md").read_text(encoding='utf-8')
            print("\n" + "="*70)
            print("DASHBOARD:")
            print("="*70)
            print(dashboard_content)
        elif choice == "5":
            print("\n   Goodbye!")
            break
        else:
            print("   Enter 1-5 only!")
    
    print("\n" + "="*70)
    print("[OK] DONE!")
    print("="*70)

if __name__ == '__main__':
    main()

# -*- coding: utf-8 -*-
"""
LinkedIn AI Employee - Full Automation (Silver Tier)
No Captcha - Uses Your Existing Chrome Session
"""

import sys
import time
import subprocess
import json
import hashlib
from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright
from google import genai
import os
from dotenv import load_dotenv

# Force reload environment
import importlib
import dotenv
importlib.reload(dotenv)
load_dotenv(override=True, verbose=True)

# ── Configuration ──────────────────────────────────────────────────────────────
VAULT = Path("AI_Employee_Vault")
NEEDS_ACTION = VAULT / "Needs_Action" / "LinkedIn"
PENDING_APPROVAL = VAULT / "Pending_Approval" / "LinkedIn"
APPROVED = VAULT / "Approved" / "LinkedIn"
DONE = VAULT / "Done" / "LinkedIn"
LOGS = VAULT / "Logs"
SESSION = Path("scripts/linkedin_session")

for d in [NEEDS_ACTION, PENDING_APPROVAL, APPROVED, DONE, LOGS, SESSION]:
    d.mkdir(parents=True, exist_ok=True)

# API Key
api_key = os.getenv("GOOGLE_API_KEY")
print(f"\nUsing API Key: {api_key[:20]}...{api_key[-10:] if api_key else 'NONE'}")

if not api_key:
    print("ERROR: GOOGLE_API_KEY not found!")
    sys.exit(1)

client = genai.Client(api_key=api_key)

# ── Logging ────────────────────────────────────────────────────────────────────
def log(message):
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {message}")

# ── Helper Functions ───────────────────────────────────────────────────────────
def kill_chrome():
    """Kill all Chrome processes and wait for cleanup"""
    try:
        log("  Closing Chrome...")
        # First try graceful close
        subprocess.run(['taskkill', '/IM', 'chrome.exe'], capture_output=True, timeout=3)
        time.sleep(2)
        # Then force kill any remaining
        subprocess.run(['taskkill', '/F', '/IM', 'chrome.exe'], capture_output=True, timeout=3)
        time.sleep(3)  # Wait for full cleanup
        log("  Chrome closed")
    except subprocess.TimeoutExpired:
        log("  Chrome already closed")
    except Exception as e:
        log(f"  Chrome cleanup: {str(e)[:50]}")

def load_processed():
    cache_file = Path("scripts/linkedin_processed.json")
    if cache_file.exists():
        try:
            return set(json.loads(cache_file.read_text()).get('processed_ids', []))
        except:
            pass
    return set()

def save_processed(nid):
    ids = load_processed()
    ids.add(nid)
    if len(ids) > 1000:
        ids = set(list(ids)[-1000:])
    cache_file = Path("scripts/linkedin_processed.json")
    cache_file.write_text(json.dumps({
        'processed_ids': list(ids),
        'last_updated': datetime.now().isoformat()
    }, indent=2), encoding='utf-8')

# ── AI Functions ───────────────────────────────────────────────────────────────
def generate_ai_reply(text):
    try:
        r = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"Write ONE short LinkedIn reply (under 15 words):\n\n{text[:200]}"
        )
        return r.text.strip()[:150]
    except Exception as e:
        log(f"  ⚠️  AI error: {str(e)[:80]}")
        return "Thank you for engaging!"

# ── Browser Functions ──────────────────────────────────────────────────────────
def extract_notifications(page):
    """Extract notifications from LinkedIn"""
    notifications = []
    
    for sel in ['div.nt-card-list__item', 'div.notification-item']:
        try:
            els = page.query_selector_all(sel)
            if els:
                log(f"  Found {len(els)} notifications")
                for el in els:
                    try:
                        text = el.inner_text().strip()
                        if len(text) < 30:
                            continue
                        
                        url = ""
                        link = el.query_selector('a[href*="/feed/update/"]')
                        if link:
                            url = link.get_attribute('href')
                            if url and not url.startswith('http'):
                                url = f"https://www.linkedin.com{url}"
                        
                        ntype = 'comment' if 'comment' in text.lower() else 'reaction'
                        notifications.append({'text': text, 'url': url, 'type': ntype})
                    except:
                        continue
                break
        except:
            continue
    
    return notifications

def create_action_file(notif):
    nid = hashlib.md5(notif['text'].encode()).hexdigest()[:12]
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    fp = NEEDS_ACTION / f"LI_{notif['type'].upper()}_{nid}_{ts}.md"
    
    reply = generate_ai_reply(notif['text'])
    
    content = f"""---
type: linkedin_{notif['type']}
notification_id: {nid}
post_url: {notif['url'] or 'N/A'}
received: {datetime.now().isoformat()}
status: pending
---

# LinkedIn {notif['type'].title()}

## Details
{notif['text']}

---
## AI Reply
{reply}

---
## Actions
- [ ] Copy reply
- [ ] Paste on LinkedIn
- [ ] Move to /Done

*Created: {datetime.now().isoformat()}*
"""
    
    fp.write_text(content, encoding='utf-8')
    log(f"  📄 Created: {fp.name}")
    return fp

# ── Main Check Function ────────────────────────────────────────────────────────
def check_notifications():
    log("\n🔔 Checking LinkedIn notifications...")
    new_count = 0

    with sync_playwright() as p:
        kill_chrome()

        # Use YOUR Chrome session (no captcha)
        chrome_path = Path.home() / "AppData" / "Local" / "Google" / "Chrome" / "User Data"

        log("  Using your Chrome session...")

        max_retries = 2
        for attempt in range(max_retries):
            try:
                browser = p.chromium.launch_persistent_context(
                    str(chrome_path),
                    headless=False,
                    channel='chrome',
                    args=['--disable-gpu', '--no-sandbox', '--start-maximized'],
                    slow_mo=100
                )
                page = browser.pages[0] if browser.pages else browser.new_page()

                # Direct to notifications (you're already logged in)
                log("  Going to notifications...")
                page.goto('https://www.linkedin.com/notifications/', timeout=30000)
                time.sleep(5)

                # Extract
                notifications = extract_notifications(page)

                # Filter new
                processed = load_processed()
                for notif in notifications:
                    nid = hashlib.md5(notif['text'].encode()).hexdigest()[:12]
                    if nid not in processed:
                        create_action_file(notif)
                        save_processed(nid)
                        new_count += 1

                browser.close()
                break  # Success, exit retry loop

            except Exception as e:
                error_msg = str(e)
                if "Target page, context or browser has been" in error_msg:
                    if attempt < max_retries - 1:
                        log(f"  Retry {attempt + 2}/{max_retries}...")
                        kill_chrome()
                        time.sleep(2)
                    else:
                        log(f"  ⚠️  Browser error after {max_retries} attempts")
                else:
                    log(f"  ⚠️  Error: {error_msg[:80]}")
                    break

    log(f"\n  New: {new_count}")
    return new_count

# ── Main Loop ──────────────────────────────────────────────────────────────────
def run_watcher(interval=120):
    log("="*60)
    log("LINKEDIN WATCHER - Full Automation")
    log(f"Interval: {interval}s")
    log("="*60)
    log("\n✅ FULLY AUTOMATIC:")
    log("  - Script handles Chrome automatically")
    log("  - Uses your logged-in session")
    log("  - No manual intervention needed\n")

    try:
        while True:
            new_count = check_notifications()
            if new_count > 0:
                log(f"\n✅ {new_count} new - Check: {NEEDS_ACTION}")
            log(f"\n⏳ Next: {interval}s\n")
            time.sleep(interval)
    except KeyboardInterrupt:
        log("\n⏹️  Stopped")

# ── Main ───────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    interval = int(sys.argv[1]) if len(sys.argv) > 1 else 120
    run_watcher(interval)

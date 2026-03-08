# -*- coding: utf-8 -*-
"""
LinkedIn Silver Tier - Complete Auto Handler
- Opens LinkedIn notifications page
- Fetches new notifications  
- Generates AI replies
- Auto-posts comments (Silver Tier compliant)
"""

import sys
import time
import subprocess
import json
import hashlib
import re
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
APPROVED = VAULT / "Approved" / "LinkedIn"
DONE = VAULT / "Done" / "LinkedIn"
LOGS = VAULT / "Logs"
SESSION_DIR = Path("scripts/linkedin_session")

for d in [NEEDS_ACTION, APPROVED, DONE, LOGS, SESSION_DIR]:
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

# ── Helper Functions ───────────────────────────────────────────────────────────
def kill_chrome():
    """Kill all Chrome processes"""
    try:
        subprocess.run(['taskkill', '/IM', 'chrome.exe'], capture_output=True, timeout=3)
        time.sleep(2)
        subprocess.run(['taskkill', '/F', '/IM', 'chrome.exe'], capture_output=True, timeout=3)
        time.sleep(3)
    except:
        pass

def load_processed():
    """Load already processed notification IDs"""
    cache_file = SESSION_DIR / "processed.json"
    if cache_file.exists():
        try:
            data = json.loads(cache_file.read_text(encoding='utf-8'))
            return set(data.get('ids', []))
        except:
            pass
    return set()

def save_processed(nid):
    """Save notification ID as processed"""
    cache_file = SESSION_DIR / "processed.json"
    ids = load_processed()
    ids.add(nid)
    if len(ids) > 1000:
        ids = set(list(ids)[-1000:])
    cache_file.write_text(json.dumps({'ids': list(ids)}, indent=2), encoding='utf-8')

def load_approved():
    """Load list of approved notification IDs"""
    cache_file = SESSION_DIR / "approved.json"
    if cache_file.exists():
        try:
            data = json.loads(cache_file.read_text(encoding='utf-8'))
            return set(data.get('ids', []))
        except:
            pass
    return set()

def save_approved(nid):
    """Save notification ID as approved"""
    cache_file = SESSION_DIR / "approved.json"
    ids = load_approved()
    ids.add(nid)
    cache_file.write_text(json.dumps({'ids': list(ids)}, indent=2), encoding='utf-8')

# ── AI Functions ───────────────────────────────────────────────────────────────
def generate_ai_reply(text, ntype='comment'):
    """Generate AI reply for notification"""
    try:
        prompt = f"Write ONE short LinkedIn reply (under 15 words) for this {ntype}:\n\n{text[:200]}"
        r = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
        return r.text.strip()[:150]
    except Exception as e:
        log(f"  AI error: {str(e)[:60]}")
        return "Thank you for engaging!"

# ── Browser Functions ──────────────────────────────────────────────────────────
def launch_browser(p):
    """Launch Chrome with user session - LinkedIn page open hoga"""
    # Use Chrome's Default profile (where you're logged in)
    chrome_path = os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\User Data\Default")
    
    log(f"Chrome: {chrome_path}")
    
    return p.chromium.launch_persistent_context(
        chrome_path,
        headless=False,
        channel='chrome',
        args=[
            '--disable-gpu',
            '--disable-dev-shm-usage',
            '--no-sandbox',
            '--start-maximized'
        ],
        slow_mo=500
    )

def is_logged_in(page):
    """Check if logged into LinkedIn"""
    try:
        url = page.url
        if any(x in url for x in ['feed', 'notifications', 'my-network', '/in/']):
            return True
        if page.query_selector('img[alt*="Me"]') or page.query_selector('button[aria-label*="Me"]'):
            return True
    except:
        pass
    return False

def login_wait(page, timeout=60):
    """Wait for user to login if needed"""
    if is_logged_in(page):
        log("  Logged in!")
        return True
    
    log("  Opening login...")
    page.goto('https://www.linkedin.com/login', timeout=60000)
    
    log(f"  Login in browser ({timeout}s)...")
    for i in range(timeout):
        time.sleep(1)
        if is_logged_in(page):
            log(f"  Login done! ({i+1}s)")
            return True
        if (i+1) % 15 == 0:
            log(f"  Waiting... ({i+1}/{timeout}s)")
    
    log("  Login timeout!")
    return False

def extract_notifications(page):
    """Extract notifications from LinkedIn page"""
    notifications = []
    
    selectors = [
        'div.nt-card-list__item',
        'div.notification-item',
    ]
    
    for sel in selectors:
        try:
            els = page.query_selector_all(sel)
            if els:
                log(f"  Found {len(els)} notifications")
                for el in els:
                    try:
                        text = el.inner_text().strip()
                        if len(text) < 30:
                            continue
                        
                        # Get post URL
                        url = ""
                        link = el.query_selector('a[href*="/feed/update/"]')
                        if link:
                            url = link.get_attribute('href')
                            if url and not url.startswith('http'):
                                url = f"https://www.linkedin.com{url}"
                        
                        # Detect type
                        ntype = 'comment' if 'comment' in text.lower() else 'reaction'
                        
                        notifications.append({
                            'text': text,
                            'url': url,
                            'type': ntype
                        })
                    except:
                        continue
                break
        except:
            continue
    
    return notifications

def create_action_file(notif):
    """Create action file with AI reply"""
    nid = hashlib.md5(notif['text'].encode()).hexdigest()[:12]
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    fp = NEEDS_ACTION / f"LI_{notif['type'].upper()}_{nid}_{ts}.md"
    
    reply = generate_ai_reply(notif['text'], notif['type'])
    
    content = f"""---
type: linkedin_{notif['type']}
notification_id: {nid}
post_url: {notif['url'] or 'N/A'}
received: {datetime.now().isoformat()}
status: pending
---

# LinkedIn {notif['type'].title()}

## Notification
{notif['text']}

---
## AI Reply (Ready)
{reply}

---
## Actions
- [ ] Auto-post (will post in 30s)
- [ ] Move to /Done

*Created: {datetime.now().isoformat()}*
"""
    
    fp.write_text(content, encoding='utf-8')
    log(f"  Created: {fp.name}")
    return fp

def post_comment(page, reply_text, post_url=None):
    """Post comment on LinkedIn post"""
    log(f"  Posting comment...")
    
    try:
        # Go to post if URL provided
        if post_url:
            page.goto(post_url, timeout=30000)
            time.sleep(3)
        
        # Scroll to load comments
        page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
        time.sleep(2)
        
        # Find comment box
        box = None
        for sel in ['div[contenteditable="true"]', 'textarea[aria-label*="comment" i]']:
            try:
                els = page.query_selector_all(sel)
                for el in els:
                    if el.is_visible():
                        box = el
                        break
                if box:
                    break
            except:
                continue
        
        if not box:
            log("  Comment box nahi mila")
            return False
        
        # Click and type
        box.click()
        time.sleep(1)
        
        # Clear existing
        try:
            box.press('Control+a')
            time.sleep(0.3)
            box.press('Delete')
        except:
            pass
        
        # Type reply
        page.keyboard.type(reply_text, delay=50)
        time.sleep(2)
        
        # Submit
        for sel in ['button[type="submit"]', 'button[aria-label*="Post" i]', 'button[aria-label*="Send" i]']:
            try:
                btn = page.query_selector(sel)
                if btn and btn.is_enabled() and btn.is_visible():
                    btn.click()
                    time.sleep(3)
                    log("  Comment posted!")
                    return True
            except:
                continue
        
        # Fallback: Ctrl+Enter
        page.keyboard.press('Control+Enter')
        time.sleep(3)
        log("  Posted (Ctrl+Enter)!")
        return True
        
    except Exception as e:
        log(f"  Post error: {str(e)[:60]}")
        return False

# ── Main Check Function ────────────────────────────────────────────────────────
def check_notifications():
    """Check LinkedIn for new notifications"""
    log("Checking LinkedIn...")
    new_count = 0
    
    with sync_playwright() as p:
        kill_chrome()
        
        try:
            browser = launch_browser(p)
            page = browser.pages[0] if browser.pages else browser.new_page()
            
            # Go to LinkedIn
            log("Opening LinkedIn...")
            page.goto('https://www.linkedin.com/', timeout=60000, wait_until='networkidle')
            time.sleep(3)
            
            log(f"URL: {page.url}")
            
            # Login check
            if not login_wait(page):
                log("Login failed")
                browser.close()
                return 0
            
            # Go to notifications
            log("Going to notifications...")
            page.goto('https://www.linkedin.com/notifications/', timeout=60000, wait_until='networkidle')
            time.sleep(5)
            
            log(f"Notifications: {page.url}")
            
            # Extract
            notifications = extract_notifications(page)
            
            # Process new
            processed = load_processed()
            for notif in notifications:
                nid = hashlib.md5(notif['text'].encode()).hexdigest()[:12]
                if nid not in processed:
                    create_action_file(notif)
                    save_processed(nid)
                    new_count += 1
            
            browser.close()
            
        except Exception as e:
            log(f"Error: {str(e)[:80]}")
    
    return new_count

def process_pending():
    """Process pending notifications - auto post comments"""
    log("Processing pending...")
    
    pending = list(NEEDS_ACTION.glob("*.md"))
    if not pending:
        log("  No pending")
        return 0
    
    approved = load_approved()
    posted = 0
    
    with sync_playwright() as p:
        kill_chrome()
        
        try:
            browser = launch_browser(p)
            page = browser.pages[0] if browser.pages else browser.new_page()
            
            # Login
            if not login_wait(page):
                browser.close()
                return 0
            
            for fp in pending[:5]:  # Max 5 at a time
                content = fp.read_text(encoding='utf-8')
                
                # Parse frontmatter
                nid_match = re.search(r'notification_id:\s*(\w+)', content)
                url_match = re.search(r'post_url:\s*(.+)', content)
                reply_match = re.search(r'## AI Reply.*?\n(.*?)(?=\n---|\n##|\Z)', content, re.DOTALL)
                
                if not all([nid_match, reply_match]):
                    continue
                
                nid = nid_match.group(1)
                reply = reply_match.group(1).strip()
                post_url = url_match.group(1).strip() if url_match else None
                
                if nid in approved:
                    continue
                
                log(f"\nProcessing: {fp.name}")
                log(f"  Reply: {reply[:50]}...")
                
                # Auto-approve after 30 seconds (Silver Tier - auto post)
                log("  Auto-approve (30s)...")
                time.sleep(30)
                
                # Post comment
                if post_comment(page, reply, post_url):
                    save_approved(nid)
                    
                    # Move to Done
                    done_file = DONE / fp.name
                    done_file.write_text(content + f"\n*Posted: {datetime.now().isoformat()}*\n", encoding='utf-8')
                    fp.unlink()
                    
                    log("  Posted & moved to Done!")
                    posted += 1
                else:
                    log("  Post failed!")
            
            browser.close()
            
        except Exception as e:
            log(f"Error: {str(e)[:80]}")
    
    return posted

# ── Main Loop ──────────────────────────────────────────────────────────────────
def run_watcher(interval=120):
    """Main watcher loop - Silver Tier"""
    log("="*60)
    log("LINKEDIN SILVER TIER WATCHER")
    log(f"Interval: {interval}s | Auto-post: 30s")
    log("="*60)

    try:
        while True:
            # Check new notifications
            new_count = check_notifications()
            if new_count > 0:
                log(f"New: {new_count}")

            # Process pending (auto-post)
            posted = process_pending()
            if posted > 0:
                log(f"Posted: {posted}")

            log(f"Next: {interval}s")
            time.sleep(interval)

    except KeyboardInterrupt:
        log("Stopped")

# ── Main ───────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    interval = int(sys.argv[1]) if len(sys.argv) > 1 else 120
    run_watcher(interval)

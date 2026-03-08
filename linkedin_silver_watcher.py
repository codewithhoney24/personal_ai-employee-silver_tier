# -*- coding: utf-8 -*-
"""
LinkedIn Silver Tier - COMPLETE WORKING VERSION
Based on linkedin_auto_post_complete.py pattern

Features:
- Uses SESSION folder (not temp profile)
- Opens LinkedIn login page
- Fetches notifications with proper URL extraction
- Generates AI replies
- Auto-posts comments after 30s
- Moves files to /Done
"""

import sys
import time
import subprocess
import json
import hashlib
import re
import shutil
from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright
from google import genai
import os
from dotenv import load_dotenv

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
    # Also write to log file
    log_file = LOGS / f"linkedin_{datetime.now().strftime('%Y-%m-%d')}.log"
    try:
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(f"[{ts}] {message}\n")
    except:
        pass

# ── Helper Functions ───────────────────────────────────────────────────────────
def kill_chrome():
    """Kill all Chrome processes"""
    try:
        subprocess.run(['taskkill', '/F', '/IM', 'chrome.exe'], capture_output=True, timeout=5)
        time.sleep(2)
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
    """Launch Chrome with SESSION folder (like linkedin_auto_post_complete.py)"""
    log(f"Session: {SESSION_DIR}")
    
    return p.chromium.launch_persistent_context(
        str(SESSION_DIR),
        headless=False,
        channel='chrome',
        args=[
            '--disable-gpu',
            '--disable-dev-shm-usage',
            '--start-maximized',
            '--no-sandbox',
            '--disable-blink-features=AutomationControlled',
        ],
        ignore_default_args=['--enable-automation'],
        slow_mo=100
    )

def is_logged_in(page):
    """Check if logged into LinkedIn"""
    try:
        url = page.url
        if any(x in url for x in ['feed', 'notifications', 'my-network', '/in/']):
            return True
        if page.query_selector('img[alt*="Me"]'):
            return True
    except:
        pass
    return False

def login_wait(page, timeout=60):
    """Wait for user to login"""
    if is_logged_in(page):
        log("  Already logged in!")
        return True
    
    log("  Opening LinkedIn login...")
    page.goto('https://www.linkedin.com/login', timeout=30000)
    page.wait_for_timeout(2000)
    
    log(f"  LOGIN IN BROWSER ({timeout}s max)...")
    for i in range(timeout):
        time.sleep(1)
        if is_logged_in(page):
            log(f"  Logged in! ({i+1}s)")
            return True
        if (i+1) % 15 == 0:
            log(f"  Waiting... ({i+1}/{timeout}s)")
    
    log("  Login timeout - continuing anyway...")
    return True

def extract_notifications(page):
    """Extract notifications from LinkedIn page"""
    notifications = []
    
    # Find all articles (notification cards)
    articles = page.query_selector_all('article')
    log(f"  Found {len(articles)} notifications")
    
    for article in articles[:10]:  # Max 10
        try:
            text = article.inner_text().strip()
            if len(text) < 30 or len(text) > 500:
                continue
            
            # Get URL from highlightedUpdateUrn
            url = ""
            links = article.query_selector_all('a[href]')
            for link in links:
                href = link.get_attribute('href')
                if href and 'highlightedUpdateUrn=' in href and 'activity' in href:
                    try:
                        import urllib.parse
                        parts = href.split('highlightedUpdateUrn=')
                        if len(parts) > 1:
                            urn_encoded = parts[1].split('&')[0]
                            urn_decoded = urllib.parse.unquote(urn_encoded)
                            if 'urn:li:activity:' in urn_decoded:
                                activity_id = urn_decoded.split('urn:li:activity:')[1].split('/')[0]
                                url = f"https://www.linkedin.com/feed/update/urn:li:activity:{activity_id}/"
                                break
                    except:
                        continue
            
            # Detect type
            text_lower = text.lower()
            if 'comment' in text_lower:
                ntype = 'comment'
            elif 'reacted' in text_lower or 'like' in text_lower:
                ntype = 'reaction'
            elif 'message' in text_lower:
                ntype = 'message'
            elif 'impression' in text_lower or 'analytics' in text_lower:
                continue  # Skip analytics
            else:
                continue  # Skip others
            
            notifications.append({
                'text': text,
                'url': url,
                'type': ntype
            })
        except Exception as e:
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
    """Post comment on LinkedIn post (from auto_comment.py)"""
    log(f"  Posting comment...")
    
    if not post_url or post_url == 'N/A':
        log("  No post URL - skipping")
        return False
    
    try:
        # Go to post
        page.goto(post_url, timeout=30000, wait_until='domcontentloaded')
        time.sleep(5)
        
        # Scroll down
        page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
        time.sleep(3)
        
        for _ in range(5):
            page.keyboard.press('PageDown')
            time.sleep(1)
        
        # Find comment box
        box = None
        selectors = [
            'div[contenteditable="true"][data-placeholder*="Add a comment" i]',
            'div[contenteditable="true"][data-placeholder*="Comment" i]',
            'div[contenteditable="true"][aria-label*="Comment" i]',
            'div[contenteditable="true"]',
            'textarea[aria-label*="Comment" i]',
        ]
        
        for sel in selectors:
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
        time.sleep(2)
        
        page.keyboard.press('Control+a')
        time.sleep(0.5)
        page.keyboard.press('Delete')
        
        page.keyboard.type(reply_text, delay=80)
        time.sleep(3)
        
        # Submit
        btn = page.query_selector('button[aria-label*="Post" i]')
        if btn:
            page.evaluate('(el) => el.click()', btn)
            time.sleep(5)
            log("  Comment posted!")
            return True
        else:
            page.keyboard.press('Control+Enter')
            time.sleep(3)
            log("  Posted (Ctrl+Enter)!")
            return True
        
    except Exception as e:
        log(f"  Post error: {str(e)[:60]}")
        return False

# ── Main Functions ─────────────────────────────────────────────────────────────
def check_notifications():
    """Check LinkedIn for new notifications"""
    log("Checking LinkedIn...")
    new_count = 0
    
    with sync_playwright() as p:
        kill_chrome()
        
        try:
            browser = launch_browser(p)
            page = browser.pages[0] if browser.pages else browser.new_page()
            
            # Login
            page.goto('https://www.linkedin.com/feed/', timeout=60000)
            time.sleep(5)
            
            if not login_wait(page):
                browser.close()
                return 0
            
            # Go to notifications
            log("Going to notifications...")
            page.goto('https://www.linkedin.com/notifications/', timeout=60000)
            time.sleep(5)
            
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
        log("  No pending files")
        return 0
    
    approved = load_approved()
    posted = 0
    
    log(f"  Found {len(pending)} pending files")
    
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
                
                # Parse AI Reply
                reply = ""
                reply_patterns = [
                    r'## AI Reply.*?\n(.*?)\n---',
                    r'## AI Reply.*?\n(.*?)\n\n##',
                    r'## AI Reply \(Ready\)\n(.*?)\n\n---',
                ]
                for pattern in reply_patterns:
                    reply_match = re.search(pattern, content, re.DOTALL)
                    if reply_match:
                        reply = reply_match.group(1).strip()
                        break
                
                if not all([nid_match, reply]):
                    log(f"  Skip {fp.name} - missing data")
                    continue
                
                nid = nid_match.group(1)
                post_url = url_match.group(1).strip() if url_match else None
                
                if nid in approved:
                    log(f"  Skip {fp.name} - already approved")
                    continue
                
                log(f"\nProcessing: {fp.name}")
                log(f"  Reply: {reply[:60]}...")
                log(f"  URL: {post_url}")
                
                # Auto-approve after 30 seconds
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
def run_watcher(interval=180):
    """Main watcher loop"""
    log("="*70)
    log("LINKEDIN SILVER TIER WATCHER")
    log(f"Interval: {interval}s | Auto-post: 30s")
    log("="*70)
    log("\nFIRST RUN: Login when browser opens!")
    log("="*70)
    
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
    interval = int(sys.argv[1]) if len(sys.argv) > 1 else 180
    run_watcher(interval)

# -*- coding: utf-8 -*-
"""
LinkedIn Notification Handler - Direct & Simple
Goes to feed → Extracts notifications → Creates files → AI replies
No login wait, no captcha handling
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

if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

load_dotenv(override=True)
api_key = os.getenv("GOOGLE_API_KEY")
client = genai.Client(api_key=api_key)

# Paths
VAULT = Path("AI_Employee_Vault")
NEEDS_ACTION = VAULT / "Needs_Action" / "LinkedIn"
DONE = VAULT / "Done" / "LinkedIn"
LOGS = VAULT / "Logs"

for d in [NEEDS_ACTION, DONE, LOGS]:
    d.mkdir(parents=True, exist_ok=True)

def log(msg):
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {msg}")

def extract_notifications(page):
    """Extract notifications from feed"""
    notifs = []
    
    # Find notification cards in feed
    for sel in ['div.nt-card-list__item', 'div.notification-item']:
        try:
            els = page.query_selector_all(sel)
            for el in els:
                try:
                    text = el.inner_text().strip()
                    if len(text) < 30:
                        continue
                    
                    # Get URL
                    url = ""
                    link = el.query_selector('a[href*="/feed/update/"]')
                    if link:
                        url = link.get_attribute('href')
                        if url and not url.startswith('http'):
                            url = f"https://www.linkedin.com{url}"
                    
                    # Type
                    ntype = 'comment' if 'comment' in text.lower() else 'reaction'
                    
                    notifs.append({'text': text, 'url': url, 'type': ntype})
                except:
                    continue
            if notifs:
                break
        except:
            continue
    
    return notifs

def create_file(notif):
    """Create action file with AI reply"""
    nid = hashlib.md5(notif['text'].encode()).hexdigest()[:12]
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    fp = NEEDS_ACTION / f"LI_{nid}_{ts}.md"
    
    # AI reply
    try:
        r = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"Short reply (under 15 words):\n{notif['text'][:150]}"
        )
        reply = r.text.strip()[:120]
    except:
        reply = "Thank you!"
    
    content = f"""---
type: linkedin_{notif['type']}
post_url: {notif['url'] or 'N/A'}
time: {datetime.now().isoformat()}
---

# Notification
{notif['text']}

---
## AI Reply
{reply}

---
## Action
[ ] Post reply to LinkedIn
"""
    
    fp.write_text(content, encoding='utf-8')
    return fp, reply

def main():
    log("="*60)
    log("LINKEDIN NOTIFICATION HANDLER")
    log("="*60)
    
    with sync_playwright() as p:
        # Kill existing Chrome
        try:
            subprocess.run(['taskkill', '/F', '/IM', 'chrome.exe'], timeout=3)
            time.sleep(2)
        except:
            pass
        
        # Launch
        log("\n[1/4] Browser...")
        browser = p.chromium.launch(
            headless=False,
            channel='chrome',
            args=['--disable-gpu', '--start-maximized'],
            slow_mo=50
        )
        page = browser.new_page()
        
        # Direct to feed
        log("[2/4] LinkedIn feed...")
        page.goto('https://www.linkedin.com/feed/', timeout=30000)
        time.sleep(5)
        
        # Wait for login (max 60s)
        log("[3/4] Login check (60s max)...")
        for i in range(60):
            time.sleep(1)
            try:
                if 'feed' in page.url and page.query_selector('img[alt*="Me"]'):
                    log(f"  OK ({i+1}s)")
                    break
            except:
                pass
            if (i+1) % 20 == 0:
                log(f"  {i+1}s...")
        
        # Go to notifications
        log("\n[4/4] Notifications...")
        page.goto('https://www.linkedin.com/notifications/', timeout=30000)
        time.sleep(5)
        
        # Extract
        log("\nExtracting notifications...")
        notifs = extract_notifications(page)
        log(f"  Found: {len(notifs)}")
        
        # Process
        if notifs:
            log("\nProcessing...")
            for i, n in enumerate(notifs[:10], 1):
                fp, reply = create_file(n)
                log(f"  [{i}] {n['type']} → {fp.name}")
                log(f"      AI: {reply}")
            
            log(f"\n✅ Done! Files in: {NEEDS_ACTION}")
            log(f"   Check Obsidian vault")
        else:
            log("  No notifications found")
        
        browser.close()
    
    log("\n" + "="*60)
    log("COMPLETE")
    log("="*60)

if __name__ == '__main__':
    main()

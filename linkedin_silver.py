# -*- coding: utf-8 -*-
"""
LinkedIn Silver Tier - INTERACTIVE COMPLETE
Based on linkedin_auto_post_complete.py pattern

WORKFLOW:
1. POST CREATION:
   - User se topic poocho
   - AI post banaye
   - Browser mein preview dikhao
   - Approve/Reject → Post ho jaye

2. NOTIFICATION HANDLING:
   - Notifications fetch karo
   - User ko dikhao (1, 2, 3...)
   - User select kare konsi ka reply karna hai
   - AI reply generate karo
   - Auto comment → Done

Usage:
    python linkedin_silver.py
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

# ── Helper Functions ───────────────────────────────────────────────────────────
def kill_chrome():
    """Kill all Chrome processes"""
    try:
        subprocess.run(['taskkill', '/F', '/IM', 'chrome.exe'], capture_output=True, timeout=5)
        time.sleep(2)
    except:
        pass

def log(message):
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {message}")

# ── AI Functions ───────────────────────────────────────────────────────────────
def generate_post(topic):
    """Generate LinkedIn post"""
    print(f"\n🤖 AI post likh raha hai: '{topic}'...")
    prompt = f"""Write a professional LinkedIn post about: {topic}
    - Start with emoji and catchy headline
    - 150-200 words
    - Use emojis
    - Add 5 hashtags at end
    - Engaging and professional English"""
    
    try:
        r = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
        print("   ✅ Post generated!")
        return r.text.strip()
    except Exception as e:
        print(f"   ⚠️  AI error: {str(e)[:60]}")
        return f"""🚀 **Thoughts on {topic.title()}**

Some key points about {topic}...

💡 What do you think?

#{topic.replace(' ', '')} #Business #Professional"""

def generate_reply(text, ntype='comment'):
    """Generate AI reply for notification"""
    try:
        prompt = f"Write ONE short LinkedIn reply (under 15 words) for this {ntype}:\n\n{text[:200]}"
        r = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
        return r.text.strip()[:150]
    except Exception as e:
        print(f"   ⚠️  AI error: {str(e)[:60]}")
        return "Thank you for engaging!"

# ── Browser Functions ──────────────────────────────────────────────────────────
def launch_browser(p):
    """Launch Chrome with SESSION folder"""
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
        print("   ✅ Already logged in!")
        return True
    
    print("   Opening LinkedIn login...")
    page.goto('https://www.linkedin.com/login', timeout=30000)
    page.wait_for_timeout(2000)
    
    print(f"   LOGIN IN BROWSER ({timeout}s max)...")
    for i in range(timeout):
        time.sleep(1)
        if is_logged_in(page):
            print(f"   ✅ Logged in! ({i+1}s)")
            return True
        if (i+1) % 15 == 0:
            print(f"   Waiting... ({i+1}/{timeout}s)")
    
    print("   ⚠️  Login timeout - continuing...")
    return True

# ── POST CREATION WORKFLOW ─────────────────────────────────────────────────────
def create_and_post():
    """STEP 1: Create post with AI and post to LinkedIn"""
    print("\n" + "="*70)
    print("        📝 STEP 1: CREATE LINKEDIN POST")
    print("="*70)
    
    # Get topic
    topic = input("\n📝 Kis topic pe post chahiye? : ").strip()
    if not topic:
        print("   ❌ Topic likho!")
        return False
    
    # Generate AI post
    post_content = generate_post(topic)
    
    print("\n" + "="*70)
    print("📝 AI ne ye post likhi:")
    print("="*70)
    print(post_content)
    print("="*70)
    
    # Get approval
    print("\nBrowser mein post preview hoga...")
    print("  1 --> APPROVE  (Post ho jaegi)")
    print("  2 --> REJECT   (Post delete ho jaegi)")
    print("="*70)
    
    with sync_playwright() as p:
        kill_chrome()
        
        browser = launch_browser(p)
        page = browser.pages[0] if browser.pages else browser.new_page()
        
        # Login
        if not login_wait(page):
            browser.close()
            return False
        
        # Go to feed
        page.goto('https://www.linkedin.com/feed/', timeout=60000)
        page.wait_for_timeout(5000)
        
        # Open post dialog
        print("\n   Opening post box...")
        posted = False
        
        for sel in ['div.share-box-feed-entry__top-bar', 'button.share-box-feed-entry__trigger']:
            try:
                el = page.wait_for_selector(sel, timeout=3000)
                if el:
                    el.click()
                    page.wait_for_timeout(2000)
                    posted = True
                    break
            except:
                continue
        
        if not posted:
            try:
                page.get_by_text("Start a post").first.click(timeout=5000)
                posted = True
            except:
                pass
        
        if not posted:
            print("   ❌ Post box nahi khula!")
            browser.close()
            return False
        
        # Type content
        print("   Typing content...")
        try:
            editor = page.locator('.ql-editor').first
            editor.click()
            editor.type(post_content, delay=30)
        except:
            page.keyboard.type(post_content, delay=30)
        
        page.wait_for_timeout(2000)
        
        # Get user decision
        while True:
            choice = input("\nDecision (1=Approve / 2=Reject): ").strip()
            
            if choice == "1":
                print("\n   ✅ Approved! Posting...")
                success = False
                
                for sel in ['button.share-actions__primary-action', '.share-actions__primary-action']:
                    try:
                        btn = page.wait_for_selector(sel, timeout=3000)
                        if btn:
                            btn.click()
                            page.wait_for_timeout(4000)
                            success = True
                            break
                    except:
                        continue
                
                if success:
                    # Save to Done
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"Post_{timestamp}.md"
                    (DONE / filename).write_text(post_content, encoding='utf-8')
                    print("\n   🎉 POST HO GAYI!")
                else:
                    print("   ❌ Post button nahi mila!")
                
                browser.close()
                return success
            
            elif choice == "2":
                print("\n   ❌ Rejected!")
                
                for sel in ['button[aria-label="Discard post"]', 'button:has-text("Discard")']:
                    try:
                        btn = page.wait_for_selector(sel, timeout=2000)
                        if btn:
                            btn.click()
                            page.wait_for_timeout(1000)
                            break
                    except:
                        continue
                
                # Save to Rejected
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"Post_{timestamp}_REJECTED.md"
                (VAULT / "Rejected").mkdir(exist_ok=True)
                (VAULT / "Rejected" / filename).write_text(post_content, encoding='utf-8')
                
                browser.close()
                return False
            
            else:
                print("   Sirf 1 ya 2 daalo!")

# ── NOTIFICATION HANDLING WORKFLOW ─────────────────────────────────────────────
def fetch_and_show_notifications(page):
    """Fetch notifications and show to user"""
    print("\n" + "="*70)
    print("        🔔 STEP 2: LINKEDIN NOTIFICATIONS")
    print("="*70)
    
    # Go to notifications
    print("\n   Going to notifications...")
    page.goto('https://www.linkedin.com/notifications/', timeout=60000)
    time.sleep(5)
    
    # Find all articles
    articles = page.query_selector_all('article')
    print(f"   Found {len(articles)} notifications")
    
    if not articles:
        print("   ❌ Koi notification nahi!")
        return []
    
    # Extract notifications
    notifications = []
    for i, article in enumerate(articles[:10]):
        try:
            text = article.inner_text().strip()
            if len(text) < 30 or len(text) > 500:
                continue
            
            # Get URL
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
            else:
                continue
            
            notifications.append({
                'index': len(notifications) + 1,
                'text': text[:150],
                'full_text': text,
                'url': url,
                'type': ntype
            })
        except:
            continue
    
    # Show notifications
    if not notifications:
        print("   ❌ Koi actionable notification nahi!")
        return []
    
    print("\n" + "="*70)
    print("NOTIFICATIONS (Select karne ke liye number daalo):")
    print("="*70)
    
    for notif in notifications:
        print(f"\n  [{notif['index']}] {notif['type'].upper()}")
        print(f"      {notif['text']}...")
        if notif['url']:
            print(f"      URL: {notif['url'][:60]}...")
    
    print("\n" + "="*70)
    print("  0 --> Skip all")
    print("  1,2,3... --> Select notification for reply")
    print("="*70)
    
    return notifications

def reply_to_notification(page, notif):
    """Reply to selected notification"""
    print(f"\n   Processing notification {notif['index']}...")
    
    # Generate AI reply
    reply = generate_reply(notif['full_text'], notif['type'])
    
    print("\n" + "="*70)
    print(f"   AI REPLY for notification {notif['index']}:")
    print("="*70)
    print(f"   {reply}")
    print("="*70)
    
    # Get approval
    print("\n   1 --> Post this reply")
    print("   2 --> Skip")
    print("="*70)
    
    choice = input("   Decision: ").strip()
    
    if choice != "1":
        print("   Skipped!")
        return False
    
    if not notif['url'] or notif['url'] == 'N/A':
        print("   ❌ Post URL nahi mila!")
        return False
    
    # Post comment
    print("\n   Posting comment...")
    
    try:
        # Go to post
        page.goto(notif['url'], timeout=30000, wait_until='domcontentloaded')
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
            'div[contenteditable="true"]',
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
            print("   ❌ Comment box nahi mila!")
            return False
        
        # Click and type
        box.click()
        time.sleep(2)
        
        page.keyboard.press('Control+a')
        time.sleep(0.5)
        page.keyboard.press('Delete')
        
        page.keyboard.type(reply, delay=80)
        time.sleep(3)
        
        # Submit
        btn = page.query_selector('button[aria-label*="Post" i]')
        if btn:
            page.evaluate('(el) => el.click()', btn)
            time.sleep(5)
            print("   ✅ COMMENT POSTED!")
            
            # Save to Done
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"Comment_{timestamp}.md"
            content = f"""# LinkedIn Comment
## Notification
{notif['full_text']}

## Reply Posted
{reply}

*Posted: {datetime.now().isoformat()}*
"""
            (DONE / filename).write_text(content, encoding='utf-8')
            
            return True
        else:
            page.keyboard.press('Control+Enter')
            time.sleep(3)
            print("   ✅ Posted (Ctrl+Enter)!")
            return True
        
    except Exception as e:
        print(f"   ❌ Error: {str(e)[:60]}")
        return False

def handle_notifications():
    """STEP 2: Handle notifications interactively"""
    with sync_playwright() as p:
        kill_chrome()
        
        browser = launch_browser(p)
        page = browser.pages[0] if browser.pages else browser.new_page()
        
        # Login
        if not login_wait(page):
            browser.close()
            return 0
        
        # Fetch and show notifications
        notifications = fetch_and_show_notifications(page)
        
        if not notifications:
            browser.close()
            return 0
        
        # Let user select
        replied = 0
        while True:
            choice = input("\nSelect notification (0 to exit): ").strip()
            
            if choice == "0":
                break
            
            try:
                idx = int(choice) - 1
                if 0 <= idx < len(notifications):
                    if reply_to_notification(page, notifications[idx]):
                        replied += 1
                else:
                    print("   Invalid number!")
            except ValueError:
                print("   Number daalo!")
        
        browser.close()
        return replied

# ── MAIN WORKFLOW ──────────────────────────────────────────────────────────────
def main():
    """Main interactive workflow"""
    print("\n" + "="*70)
    print("          🚀 LINKEDIN SILVER TIER - COMPLETE")
    print("          Post Creation + Notification Handling")
    print("="*70)
    
    while True:
        print("\n" + "="*70)
        print("MAIN MENU:")
        print("="*70)
        print("  1 --> Create & Post (AI se post likhwao)")
        print("  2 --> Handle Notifications (Reply to comments)")
        print("  3 --> Exit")
        print("="*70)
        
        choice = input("\nSelect option (1/2/3): ").strip()
        
        if choice == "1":
            create_and_post()
        elif choice == "2":
            handle_notifications()
        elif choice == "3":
            print("\n   Goodbye!")
            break
        else:
            print("   Sirf 1, 2, ya 3 daalo!")
    
    print("\n" + "="*70)
    print("✅ DONE!")
    print("="*70)

if __name__ == '__main__':
    main()

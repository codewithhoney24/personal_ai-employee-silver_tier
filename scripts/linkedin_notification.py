# -*- coding: utf-8 -*-
"""
LinkedIn Notification Handler - Fixed Browser
"""

import sys
import time
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
from google import genai
import os
from dotenv import load_dotenv

if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

# Force reload .env
import importlib
import dotenv
importlib.reload(dotenv)
load_dotenv(override=True)

api_key = os.getenv("GOOGLE_API_KEY")
print(f"\nAPI Key: {api_key[:20]}...{api_key[-10:] if api_key else 'NONE'}")

if not api_key:
    print("ERROR: API key not found!")
    sys.exit(1)

client = genai.Client(api_key=api_key)

def kill_chrome():
    try:
        subprocess.run(['taskkill', '/F', '/IM', 'chrome.exe'], capture_output=True, timeout=5)
        time.sleep(2)
    except:
        pass

def main():
    print("="*70)
    print("  LINKEDIN NOTIFICATION HANDLER")
    print("="*70)
    
    with sync_playwright() as p:
        kill_chrome()
        
        print("\n[1/5] Browser...")
        
        # Use Chrome with user data
        chrome_path = os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\User Data")
        
        try:
            browser = p.chromium.launch_persistent_context(
                chrome_path,
                headless=False,
                channel='chrome',
                args=['--disable-gpu', '--no-sandbox', '--start-maximized'],
                slow_mo=100
            )
            print("       Browser launched")
        except Exception as e:
            print(f"       Error: {e}")
            print("       Trying regular launch...")
            browser = p.chromium.launch(
                headless=False,
                channel='chrome',
                args=['--disable-gpu', '--no-sandbox', '--start-maximized'],
                slow_mo=100
            )
        
        page = browser.pages[0] if browser.pages else browser.new_page()
        
        print("[2/5] LinkedIn login...")
        page.goto('https://www.linkedin.com/login', timeout=60000)
        time.sleep(3)
        
        print("       Login karein (90s max)...")
        print("       ⚠️  Browser mein login karein!\n")
        
        for i in range(90):
            time.sleep(1)
            try:
                current_url = page.url
                if 'feed' in current_url or 'notifications' in current_url:
                    # Check for Me icon
                    if page.query_selector('img[alt*="Me"]') or page.query_selector('button[aria-label*="Me"]'):
                        print(f"\n       ✓ Logged in! ({i+1}s)\n")
                        break
            except:
                pass
            if (i + 1) % 15 == 0:
                print(f"       {i+1}s... URL: {page.url[:50]}...")
        
        print("[3/5] Notifications...")
        try:
            page.goto('https://www.linkedin.com/notifications/', timeout=60000)
            print("       Page loaded")
        except Exception as e:
            print(f"       Error: {e}")
        
        print("       Loading...")
        time.sleep(10)
        
        print("[4/5] Finding notifications...")
        notifications = []
        
        selectors = [
            'div.nt-card-list__item',
            'div.notification-item',
        ]
        
        for sel in selectors:
            try:
                els = page.query_selector_all(sel)
                print(f"       {sel[:30]}: {len(els)} found")
                if els:
                    for el in els:
                        try:
                            text = el.inner_text().strip()
                            if len(text) > 30:
                                # Get URL
                                url = ""
                                link = el.query_selector('a[href*="/feed/update/"]')
                                if link:
                                    url = link.get_attribute('href')
                                    if url and not url.startswith('http'):
                                        url = f"https://www.linkedin.com{url}"
                                
                                notifications.append({
                                    'text': text,
                                    'url': url
                                })
                        except:
                            continue
                    break
            except:
                continue
        
        comment_notifications = [n for n in notifications if 'comment' in n['text'].lower()]
        
        print(f"\n       Total: {len(notifications)}")
        print(f"       Comments: {len(comment_notifications)}")
        
        if not comment_notifications:
            print("\n       No comment notifications")
            time.sleep(5)
            browser.close()
            return
        
        print("\n[5/5] Replying...")
        
        for i, notif in enumerate(comment_notifications[:10]):
            print(f"\n       [{i+1}] {notif['text'][:80]}...")
            
            if not notif['url']:
                print("           No URL - skip")
                continue
            
            print("           Generating reply...")
            try:
                r = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=f"ONE short reply (under 15 words):\n\n{notif['text'][:200]}"
                )
                reply = r.text.strip()[:120]
                print(f"           {reply}")
            except Exception as e:
                print(f"           AI Error: {str(e)[:60]}")
                reply = "Thank you!"
            
            # Go to post
            print("           Going to post...")
            page.goto(notif['url'], timeout=60000)
            time.sleep(5)
            
            # Scroll
            page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
            time.sleep(3)
            
            for _ in range(3):
                page.keyboard.press('PageDown')
                time.sleep(1)
            
            # Find box
            box = None
            try:
                els = page.query_selector_all('div[contenteditable="true"]')
                for el in els:
                    if el.is_visible():
                        box = el
                        break
            except:
                pass
            
            if box:
                print("           Posting...")
                box.click()
                time.sleep(1)
                
                page.keyboard.press('Control+a')
                time.sleep(0.3)
                page.keyboard.press('Delete')
                
                page.keyboard.type(reply, delay=80)
                time.sleep(2)
                
                btn = page.query_selector('button[aria-label*="Post" i]')
                if btn:
                    page.evaluate('(el) => el.click()', btn)
                    print("           Posted!")
                else:
                    page.keyboard.press('Control+Enter')
                
                time.sleep(3)
                
                # Back
                page.goto('https://www.linkedin.com/notifications/', timeout=60000)
                time.sleep(3)
            else:
                print("           Box nahi mila")
        
        print("\n" + "="*70)
        print("       DONE")
        print("="*70)
        
        time.sleep(10)
        browser.close()

if __name__ == '__main__':
    main()

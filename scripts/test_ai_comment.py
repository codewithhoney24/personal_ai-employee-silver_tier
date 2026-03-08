# -*- coding: utf-8 -*-
"""
Test AI Comment - Original Simple Version
"""

import sys
import time
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
from google import genai
import os
from dotenv import load_dotenv

# Fix Windows console
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

load_dotenv(override=True)
api_key = os.getenv("GOOGLE_API_KEY")
print(f"Using API Key: {api_key[:20]}...{api_key[-10:]}")
client = genai.Client(api_key=api_key)

def kill_chrome():
    try:
        subprocess.run(['taskkill', '/F', '/IM', 'chrome.exe'], capture_output=True, timeout=5)
        time.sleep(2)
    except:
        pass

def launch_browser(p):
    return p.chromium.launch(
        headless=False,
        channel='chrome',
        args=['--disable-gpu', '--disable-dev-shm-usage', '--start-maximized', '--no-sandbox'],
        slow_mo=100
    )

def is_logged_in(page):
    try:
        if any(x in page.url for x in ['feed', 'my-network', 'notifications', 'in/']):
            return True
        if page.query_selector('img[alt*="Me"]'):
            return True
    except:
        pass
    return False

def login_if_needed(page):
    print("\n    Login check...")
    page.goto('https://www.linkedin.com/feed/', timeout=60000)
    time.sleep(3)
    
    if is_logged_in(page):
        print("    Already logged in!")
        return True
    
    print("    Login manually (60s)...")
    for i in range(60):
        time.sleep(1)
        if is_logged_in(page):
            print(f"    Login ho gaya! ({i+1}s)")
            return True
        if (i+1) % 15 == 0:
            print(f"      [{i+1}/60s]...")
    
    print("    Login timeout")
    return False

def read_post(page, url):
    print(f"\n    Reading post...")
    page.goto(url, timeout=30000, wait_until='domcontentloaded')
    time.sleep(5)
    
    content = ""
    for sel in ['div.feed-shared-update-v2__description', 'span.update-components-text-component__caption']:
        try:
            el = page.query_selector(sel)
            if el:
                content = el.inner_text().strip()
                if len(content) > 50:
                    print(f"    Content found ({len(content)} chars)")
                    break
        except:
            continue
    
    if not content:
        content = "LinkedIn post"
        print(f"    Using fallback")
    
    return content

def generate_comment(content):
    print(f"\n    Generating AI comment...")
    prompt = f"Write ONE short LinkedIn comment (1 sentence, under 15 words):\n\n{content[:500]}"
    
    try:
        r = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
        comment = r.text.strip()
        if len(comment) > 150:
            comment = comment[:150]
        print(f"    Generated: {comment}")
        return comment
    except Exception as e:
        print(f"    AI error: {e}")
        return "Great post! Thanks for sharing."

def post_comment(page, text):
    print(f"\n    Posting comment...")
    
    # Scroll
    for _ in range(3):
        page.keyboard.press('PageDown')
        time.sleep(1)
    
    # Find box
    box = None
    for sel in ['div[contenteditable="true"]', 'textarea']:
        try:
            els = page.query_selector_all(sel)
            for el in els:
                if el.is_visible():
                    box = el
                    print(f"    Comment box found")
                    break
            if box:
                break
        except:
            continue
    
    if not box:
        print(f"    Comment box nahi mila")
        return False
    
    # Type
    box.click()
    time.sleep(1)
    page.keyboard.type(text, delay=100)
    time.sleep(2)
    
    # Submit
    for sel in ['button[aria-label*="Post" i]']:
        try:
            btn = page.query_selector(sel)
            if btn and btn.is_visible() and btn.is_enabled():
                btn.click()
                time.sleep(5)
                print(f"    Comment submitted!")
                return True
        except:
            continue
    
    # Fallback
    page.keyboard.press('Control+Enter')
    time.sleep(5)
    print(f"    Ctrl+Enter pressed")
    return True

def main():
    print("="*70)
    print("   AI LINKEDIN COMMENT TEST")
    print("="*70)
    
    print("\nEnter LinkedIn post URL:")
    url = input("> ").strip()
    
    if not url:
        print("No URL provided")
        return
    
    with sync_playwright() as p:
        kill_chrome()
        browser = launch_browser(p)
        page = browser.new_page()
        
        if not login_if_needed(page):
            browser.close()
            return
        
        # Read
        content = read_post(page, url)
        
        # Generate
        comment = generate_comment(content)
        
        # Ask
        print(f"\nPost this? (y/n):")
        choice = input("> ").strip().lower()
        
        if choice == 'y':
            success = post_comment(page, comment)
            if success:
                print("\n    SUCCESS! Check LinkedIn")
            else:
                print("\n    Failed")
        else:
            print("\n    Skipped")
        
        browser.close()
    
    print("\n" + "="*70)
    print("DONE")
    print("="*70)

if __name__ == '__main__':
    main()

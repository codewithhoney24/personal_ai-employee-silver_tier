# -*- coding: utf-8 -*-
"""
Auto LinkedIn Comment - With Debug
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

load_dotenv(override=True)
api_key = os.getenv("GOOGLE_API_KEY")
client = genai.Client(api_key=api_key)

def kill_chrome():
    try:
        subprocess.run(['taskkill', '/F', '/IM', 'chrome.exe'], capture_output=True, timeout=5)
        time.sleep(2)
    except:
        pass

def main():
    print("="*70)
    print("   AUTO LINKEDIN COMMENT")
    print("="*70)

    # Check if URL passed via stdin (from linkedin_auto_post_complete.py)
    # or ask for input
    print("\nPost URL:")
    try:
        # Try to read from stdin with timeout
        import select
        if select.select([sys.stdin], [], [], 0.5)[0]:
            url = sys.stdin.readline().strip()
            if url:
                print(f"> {url}")
        else:
            url = input("> ").strip()
    except:
        # Windows doesn't support select, use try-except
        try:
            url = sys.stdin.readline().strip()
            if not url:
                url = input("> ").strip()
        except:
            url = input("> ").strip()

    if not url:
        return

    # Auto-confirm mode (when called from linkedin_auto_post_complete.py)
    auto_confirm = False
    if len(sys.argv) > 1 and sys.argv[1] == '--auto':
        auto_confirm = True
    
    with sync_playwright() as p:
        kill_chrome()
        
        # Browser
        print("\n[1/6] Browser...")
        browser = p.chromium.launch(
            headless=False,
            channel='chrome',
            args=['--disable-gpu', '--no-sandbox', '--start-maximized'],
            slow_mo=100
        )
        page = browser.new_page()
        
        # Login
        print("[2/6] Login...")
        page.goto('https://www.linkedin.com/feed/', timeout=60000)
        time.sleep(5)
        
        print("       Login karein (60s)...")
        for i in range(60):
            time.sleep(1)
            try:
                if 'feed' in page.url and page.query_selector('img[alt*="Me"]'):
                    print(f"       OK ({i+1}s)")
                    break
            except:
                pass
            if (i+1) % 15 == 0:
                print(f"       {i+1}s...")
        
        # Post
        print(f"\n[3/6] Going to post...")
        print(f"       URL: {url[:60]}...")
        
        page.goto(url, timeout=60000, wait_until='domcontentloaded')
        print("       Page loaded")
        
        # Wait and screenshot
        print("[4/6] Waiting 10s...")
        time.sleep(10)
        
        # Take screenshot
        try:
            page.screenshot(path='debug_page.png')
            print("       Screenshot: debug_page.png")
        except:
            pass
        
        # Check URL
        print(f"       Current URL: {page.url[:70]}...")
        
        # Content
        print("[5/6] Content...")
        content = ""
        selectors = [
            'div.feed-shared-update-v2__description',
            'span.update-components-text-component__caption',
            'div.update-v2__content',
        ]
        
        for sel in selectors:
            try:
                el = page.query_selector(sel)
                if el:
                    text = el.inner_text().strip()
                    if len(text) > 50:
                        content = text
                        print(f"       Found ({len(content)} chars)")
                        break
            except:
                continue
        
        if not content:
            content = "Post"
            print("       Using fallback")
        
        # AI
        print("[6/6] AI...")
        try:
            r = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=f"ONE short comment (under 15 words):\n\n{content}"
            )
            comment = r.text.strip()[:120]
            print(f"       {comment}")
        except:
            comment = "Great post!"

        # Ask
        print(f"\n       Post? (y/n):")
        if auto_confirm:
            print("       > y (auto-confirm)")
            choice = 'y'
        else:
            try:
                # Try to read from stdin first
                choice = sys.stdin.readline().strip().lower()
                if not choice:
                    choice = input("       > ").strip().lower()
            except:
                choice = input("       > ").strip().lower()

        if choice != 'y':
            browser.close()
            return
        
        # Post
        print("\n       Posting comment...")
        
        # Scroll down
        print("       Scrolling...")
        page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
        time.sleep(3)
        
        for _ in range(5):
            page.keyboard.press('PageDown')
            time.sleep(1)
        
        # Screenshot before finding box
        try:
            page.screenshot(path='debug_comments.png')
            print("       Screenshot: debug_comments.png")
        except:
            pass
        
        # Find comment box with MANY selectors
        print("       Finding comment box...")
        box = None
        
        selectors = [
            'div[contenteditable="true"][data-placeholder*="Add a comment" i]',
            'div[contenteditable="true"][data-placeholder*="Comment" i]',
            'div[contenteditable="true"][aria-label*="Comment" i]',
            'div[contenteditable="true"]',
            'textarea[aria-label*="Comment" i]',
            'textarea[placeholder*="Comment" i]',
            'div[role="textbox"]',
        ]
        
        for sel in selectors:
            try:
                print(f"         Trying: {sel[:50]}...")
                els = page.query_selector_all(sel)
                print(f"           Found {len(els)} elements")
                
                for el in els:
                    try:
                        if el.is_visible():
                            box = el
                            print(f"         Found visible box!")
                            break
                    except:
                        continue
                
                if box:
                    break
            except Exception as e:
                print(f"         Error: {e}")
                continue
        
        if box:
            print("\n         Typing...")
            box.click()
            time.sleep(2)
            
            page.keyboard.press('Control+a')
            time.sleep(0.5)
            page.keyboard.press('Delete')
            
            page.keyboard.type(comment, delay=80)
            time.sleep(3)
            
            # Submit
            print("         Submit...")
            btn = page.query_selector('button[aria-label*="Post" i]')
            if btn:
                page.evaluate('(el) => el.click()', btn)
                print("         Clicked")
            else:
                page.keyboard.press('Control+Enter')
            
            time.sleep(5)
            
            print("\n" + "="*70)
            print("         CHECK LINKEDIN")
            print("         Screenshots: debug_page.png, debug_comments.png")
            print("="*70)
            time.sleep(15)
        else:
            print("\n         Comment box nahi mila!")
            print(f"         Comment: {comment}")
            print("         Check screenshots for debugging")
            print("         Manually paste karein")
            time.sleep(20)
        
        browser.close()

if __name__ == '__main__':
    main()

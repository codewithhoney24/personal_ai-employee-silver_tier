# -*- coding: utf-8 -*-
"""
Debug LinkedIn structure - Find correct selectors
"""

import sys
import time
import subprocess
from playwright.sync_api import sync_playwright

def kill_chrome():
    try:
        subprocess.run(['taskkill', '/F', '/IM', 'chrome.exe'],
                       capture_output=True, timeout=5)
        time.sleep(2)
    except:
        pass

def launch_browser(p):
    SESSION = Path("scripts/linkedin_session")
    from pathlib import Path
    SESSION.mkdir(parents=True, exist_ok=True)
    return p.chromium.launch_persistent_context(
        str(SESSION),
        headless=False,
        channel='chrome',
        args=[
            '--disable-gpu',
            '--disable-dev-shm-usage',
            '--start-maximized',
            '--no-sandbox'
        ],
        ignore_default_args=['--enable-automation'],
        slow_mo=80
    )

def debug_linkedin_structure():
    from pathlib import Path
    
    print("="*70)
    print("   🔍 LINKEDIN STRUCTURE DEBUGGER")
    print("="*70)
    
    with sync_playwright() as p:
        kill_chrome()
        browser = launch_browser(p)
        page = browser.pages[0] if browser.pages else browser.new_page()
        
        # Login check
        print("\n📝 Login to LinkedIn manually...")
        page.goto('https://www.linkedin.com/feed/', timeout=60000)
        
        print("\n⏳ Waiting for you to confirm page is loaded...")
        input("Press ENTER when LinkedIn feed is visible...")
        
        # Debug post structure
        print("\n🔍 Analyzing post structure...")
        
        # Try different post selectors
        selectors = {
            'Post cards': ['div.feed-shared-update-v2', 'div.update-v2', 'article'],
            'Comment boxes': ['div[contenteditable="true"]', 'textarea', 'div[contenteditable="true"][data-placeholder]'],
            'Comment buttons': ['button[aria-label*="Comment" i]', 'button:has-text("Comment")'],
            'Reply buttons': ['button[aria-label*="Reply" i]', 'button:has-text("Reply")'],
        }
        
        for category, sel_list in selectors.items():
            print(f"\n{category}:")
            for sel in sel_list:
                try:
                    elements = page.query_selector_all(sel)
                    visible = sum(1 for el in elements if el.is_visible())
                    print(f"  {sel}")
                    print(f"    → Found: {len(elements)}, Visible: {visible}")
                    
                    if visible > 0 and category in ['Comment boxes', 'Reply buttons']:
                        # Show attributes
                        el = elements[0]
                        attrs = {}
                        for attr in ['placeholder', 'aria-label', 'data-placeholder', 'type', 'class']:
                            try:
                                val = el.get_attribute(attr)
                                if val:
                                    attrs[attr] = val[:100]
                            except:
                                pass
                        if attrs:
                            print(f"    → Attributes: {attrs}")
                            
                except Exception as e:
                    print(f"  {sel} → Error: {e}")
        
        # Navigate to a post with comments
        print("\n\n📖 Now go to a post with comments...")
        print("Paste a post URL with comments:")
        post_url = input("> ").strip()
        
        if post_url:
            print(f"\nNavigating to: {post_url[:60]}...")
            page.goto(post_url, timeout=30000, wait_until='domcontentloaded')
            page.wait_for_timeout(5000)
            
            # Scroll to load comments
            print("\n⬇️  Scrolling to load comments...")
            for i in range(5):
                page.keyboard.press('PageDown')
                page.wait_for_timeout(1000)
            
            # Debug comment structure
            print("\n🔍 Analyzing comment structure...")
            
            comment_selectors = [
                'article.comments-comment-item',
                'div.comments-comment-item',
                'li.comments-comment-item',
                '[class*="comment-item"]',
            ]
            
            for sel in comment_selectors:
                try:
                    comments = page.query_selector_all(sel)
                    visible = sum(1 for el in comments if el.is_visible())
                    print(f"\n{sel}")
                    print(f"  → Found: {len(comments)}, Visible: {visible}")
                    
                    if visible > 0:
                        # Check for reply button
                        first_comment = comments[0]
                        reply_btn = first_comment.query_selector('button[aria-label*="Reply"]')
                        if reply_btn:
                            print(f"  → Reply button found!")
                            try:
                                print(f"     Aria-label: {reply_btn.get_attribute('aria-label')}")
                            except:
                                pass
                        else:
                            print(f"  → No reply button found")
                            
                except Exception as e:
                    print(f"  {sel} → Error: {e}")
            
            # Debug comment box
            print("\n🔍 Looking for comment box...")
            box_selectors = [
                'div[contenteditable="true"]',
                'textarea',
                'div[role="textbox"]',
            ]
            
            for sel in box_selectors:
                try:
                    boxes = page.query_selector_all(sel)
                    visible = sum(1 for el in boxes if el.is_visible())
                    print(f"\n{sel}")
                    print(f"  → Found: {len(boxes)}, Visible: {visible}")
                    
                    if visible > 0:
                        el = boxes[0]
                        attrs = {}
                        for attr in ['placeholder', 'aria-label', 'data-placeholder', 'role']:
                            try:
                                val = el.get_attribute(attr)
                                if val:
                                    attrs[attr] = val[:100]
                            except:
                                pass
                        print(f"  → Attributes: {attrs}")
                        
                except Exception as e:
                    print(f"  {sel} → Error: {e}")
        
        print("\n" + "="*70)
        print("✅ Debug complete!")
        print("="*70)
        print("\n💡 Copy this output and share it for fixing selectors")
        
        input("\nPress ENTER to close...")
        browser.close()

if __name__ == '__main__':
    debug_linkedin_structure()

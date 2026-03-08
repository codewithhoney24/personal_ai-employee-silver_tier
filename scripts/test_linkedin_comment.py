# -*- coding: utf-8 -*-
"""
Test LinkedIn Comment - Single Post
Use this to test commenting on a specific post URL
"""

import sys
import time
import subprocess
from pathlib import Path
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

def is_logged_in(page):
    try:
        url = page.url
        if any(x in url for x in ['feed', 'my-network', 'notifications', 'in/']):
            return True
        if page.query_selector('img[alt*="Me"]'):
            return True
    except:
        pass
    return False

def login_if_needed(page):
    print("\n    📝 Login check...")
    if is_logged_in(page):
        print("    ✅ Already logged in!")
        return True

    page.goto('https://www.linkedin.com/login', timeout=30000)
    page.wait_for_timeout(2000)
    print("    ⚠️  Browser mein login karo (60s)...")
    for i in range(60):
        time.sleep(1)
        if is_logged_in(page):
            print(f"    ✅ Login ho gaya! ({i+1}s)")
            return True
        if (i+1) % 15 == 0:
            print(f"      [{i+1}/60s] Waiting...")
    print("    ❌ Login timeout")
    return False

def test_comment(post_url, comment_text):
    """Test commenting on a specific post."""
    print("="*70)
    print("   🧪 LINKEDIN COMMENT TEST")
    print("="*70)
    print(f"\n📝 Post URL: {post_url[:60]}...")
    print(f"💬 Comment: {comment_text[:80]}...")
    print()
    
    with sync_playwright() as p:
        kill_chrome()
        browser = launch_browser(p)
        page = browser.pages[0] if browser.pages else browser.new_page()
        
        if not login_if_needed(page):
            print("❌ Login failed")
            browser.close()
            return False
        
        # Navigate to post
        print(f"\n📍 Navigating to post...")
        try:
            page.goto(post_url, timeout=30000, wait_until='domcontentloaded')
            page.wait_for_timeout(5000)
            print("    ✅ Post loaded")
        except Exception as e:
            print(f"    ❌ Navigation error: {e}")
            browser.close()
            return False
        
        # Find comment box
        print("\n🔍 Finding comment box...")
        box = None
        selectors = [
            'div[contenteditable="true"][data-placeholder*="Comment" i]',
            'div[contenteditable="true"][data-placeholder*="Add a comment" i]',
            'div[contenteditable="true"]',
            'textarea[aria-label*="Comment" i]',
        ]
        
        for sel in selectors:
            try:
                el = page.wait_for_selector(sel, timeout=3000)
                if el and el.is_visible():
                    box = el
                    print(f"    ✅ Comment box found: {sel}")
                    
                    # Get attributes
                    attrs = {}
                    for attr in ['placeholder', 'aria-label', 'data-placeholder', 'role']:
                        try:
                            val = el.get_attribute(attr)
                            if val:
                                attrs[attr] = val[:100]
                        except:
                            pass
                    print(f"    ℹ️  Attributes: {attrs}")
                    break
            except:
                continue
        
        if not box:
            print("    ❌ Comment box nahi mila")
            print("\n💡 Trying to click Comment button first...")
            
            # Click Comment button
            btn_selectors = [
                'button[aria-label*="Comment" i]',
                'button:has-text("Comment")',
            ]
            
            for sel in btn_selectors:
                try:
                    btn = page.query_selector(sel)
                    if btn and btn.is_visible():
                        btn.click()
                        page.wait_for_timeout(2000)
                        print(f"    ✅ Comment button clicked: {sel}")
                        
                        # Try finding box again
                        for sel2 in selectors:
                            try:
                                el = page.wait_for_selector(sel2, timeout=2000)
                                if el and el.is_visible():
                                    box = el
                                    print(f"    ✅ Comment box found after click: {sel2}")
                                    break
                            except:
                                continue
                        break
                except:
                    continue
        
        if not box:
            print("    ❌ Comment box still nahi mila")
            print("\nℹ️  Available contenteditable elements:")
            try:
                all_boxes = page.query_selector_all('div[contenteditable="true"]')
                for i, b in enumerate(all_boxes[:5]):
                    try:
                        if b.is_visible():
                            attrs = {}
                            for attr in ['placeholder', 'aria-label', 'data-placeholder']:
                                try:
                                    attrs[attr] = b.get_attribute(attr)[:50]
                                except:
                                    pass
                            print(f"  {i+1}. {attrs}")
                    except:
                        pass
            except Exception as e:
                print(f"  Error: {e}")
            
            browser.close()
            return False
        
        # Type comment
        print(f"\n⌨️  Typing comment ({len(comment_text)} chars)...")
        try:
            box.click()
            page.wait_for_timeout(500)
            
            # Clear existing
            try:
                box.press('Control+a')
                page.wait_for_timeout(200)
                box.press('Delete')
                page.wait_for_timeout(200)
            except:
                pass
            
            # Type - simple approach without evaluate
            try:
                # Just use keyboard type (works for both textarea and contenteditable)
                page.keyboard.type(comment_text, delay=50)
                print(f"    ✅ Typed comment ({len(comment_text)} chars)")
            except Exception as e:
                print(f"    ⚠️  Keyboard type error: {e}")
                # Fallback: try fill
                try:
                    box.fill(comment_text)
                    print(f"    ✅ Filled (fallback)")
                except:
                    print(f"    ❌ Both methods failed")
                    browser.close()
                    return False
            
        except Exception as e:
            print(f"    ❌ Type error: {e}")
            browser.close()
            return False
        
        # Submit
        print("\n📤 Submitting comment...")
        submit_clicked = False
        submit_selectors = [
            'button[type="submit"]',
            'button[aria-label*="Post" i]',
            'button[aria-label*="Send" i]',
            'button.artdeco-button--primary',
        ]
        
        for sel in submit_selectors:
            try:
                btn = page.query_selector(sel)
                if btn and btn.is_enabled() and btn.is_visible():
                    print(f"    ℹ️  Found submit button: {sel}")
                    btn.click()
                    page.wait_for_timeout(4000)
                    print(f"    ✅ Comment submitted!")
                    submit_clicked = True
                    break
            except:
                continue
        
        if not submit_clicked:
            print("    ⚠️  Submit button nahi mila - Ctrl+Enter try kar raha hai...")
            page.keyboard.press('Control+Enter')
            page.wait_for_timeout(4000)
            print("    ✅ Ctrl+Enter press kiya")
        
        print("\n" + "="*70)
        print("✅ TEST COMPLETE")
        print("="*70)
        
        browser.close()
        return True

if __name__ == '__main__':
    # Get post URL from user
    print("\n📝 Enter LinkedIn post URL:")
    post_url = input("> ").strip()
    
    if not post_url:
        print("❌ No URL provided")
        sys.exit(1)
    
    # Test comment
    test_comment(post_url, "Great post! Thanks for sharing these insights. What's been your experience with this topic?")

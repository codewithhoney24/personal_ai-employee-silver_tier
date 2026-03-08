# -*- coding: utf-8 -*-
"""
Test Notifications Fetch - Debug Script
"""

import sys
import io
import time
import subprocess

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright

def kill_chrome():
    try:
        subprocess.run(['taskkill', '/F', '/IM', 'chrome.exe'], capture_output=True, timeout=5)
        time.sleep(2)
    except:
        pass

def main():
    print("="*70)
    print("   TEST NOTIFICATIONS FETCH")
    print("="*70)
    
    with sync_playwright() as p:
        kill_chrome()
        
        # Browser
        print("\n[1/4] Browser launch...")
        browser = p.chromium.launch(
            headless=False,
            channel='chrome',
            args=['--disable-gpu', '--no-sandbox', '--start-maximized'],
            slow_mo=100
        )
        page = browser.new_page()
        
        # Login
        print("[2/4] Login...")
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
        
        # Navigate to notifications
        print("\n[3/4] Going to notifications...")
        page.goto('https://www.linkedin.com/notifications/', timeout=60000)
        time.sleep(5)
        
        # Scroll
        print("       Scrolling...")
        for _ in range(3):
            page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
            time.sleep(2)
        
        # Screenshot
        page.screenshot(path='test_notif_debug.png')
        print("       Screenshot: test_notif_debug.png")
        
        # Extract
        print("\n[4/4] Extracting notifications...\n")
        
        # Method 1: article tags
        cards = page.query_selector_all('article, div[role="article"]')
        print(f"Method 1 - Article tags: {len(cards)} cards")
        
        # Method 2: Find by text patterns
        patterns = [
            'commented on your post',
            'reacted to your post',
            'followed you',
            'liked your post',
        ]
        
        for pattern in patterns:
            elements = page.query_selector_all(f'div:has-text("{pattern}")')
            if elements:
                print(f"Method 2 - '{pattern}': {len(elements)} elements")
        
        # Method 3: Get all post links
        post_links = page.query_selector_all('a[href*="/feed/update/"], a[href*="/activities/"], a[href*="/posts/"]')
        print(f"Method 3 - Post links: {len(post_links)} links")
        
        # Show first few
        print("\n" + "="*70)
        print("FIRST 5 NOTIFICATIONS (from post links):")
        print("="*70)
        
        for i, link in enumerate(post_links[:5]):
            try:
                href = link.get_attribute('href')
                if not href.startswith('http'):
                    href = 'https://www.linkedin.com' + href
                
                # Get text using JavaScript
                text = link.evaluate('''el => {
                    let p = el.closest('article, div[role="article"]') || el.parentElement;
                    return p ? p.innerText.substring(0, 150).replace(/\\n/g, ' ') : '';
                }''')
                
                # Get actor
                actor = link.evaluate('''el => {
                    let p = el.closest('article, div[role="article"]');
                    if (p) {
                        let actor = p.querySelector('h4, h3, strong, a[href*="/in/"] span');
                        return actor ? actor.innerText.substring(0, 50) : 'Someone';
                    }
                    return 'Someone';
                }''')
                
                print(f"\n{i+1}. {href[:80]}...")
                print(f"   Actor: {actor}")
                print(f"   Text: {text[:100]}...")
            except Exception as e:
                print(f"\n{i+1}. Error: {e}")
        
        print("\n" + "="*70)
        print("Check screenshot: test_notif_debug.png")
        print("="*70)
        
        time.sleep(10)
        browser.close()

if __name__ == '__main__':
    main()

# -*- coding: utf-8 -*-
"""
LinkedIn Debug - Find all links in notification cards
"""

from playwright.sync_api import sync_playwright
import os, time, tempfile, json

chrome_profile = os.path.join(tempfile.gettempdir(), 'linkedin_chrome_profile')

print("Launching Chrome...")
with sync_playwright() as p:
    browser = p.chromium.launch_persistent_context(
        chrome_profile,
        headless=False,
        channel='chrome',
        args=['--disable-gpu', '--no-sandbox', '--start-maximized'],
        slow_mo=200
    )
    
    page = browser.pages[0] if browser.pages else browser.new_page()
    
    # Go to notifications
    print("Going to notifications...")
    page.goto('https://www.linkedin.com/notifications/', timeout=60000, wait_until='commit')
    time.sleep(8)
    
    # Find all articles (notification cards)
    articles = page.query_selector_all('article')
    print(f"\nFound {len(articles)} articles")
    
    for i, article in enumerate(articles[:5]):
        print(f"\n=== Card {i+1} ===")
        try:
            text = article.inner_text().strip()[:200]
            print(f"Text: {text}")
            
            # Find all links
            links = article.query_selector_all('a[href]')
            print(f"Links: {len(links)}")
            
            for j, link in enumerate(links):
                try:
                    href = link.get_attribute('href')
                    aria = link.get_attribute('aria-label') or ''
                    text_short = link.inner_text().strip()[:50]
                    print(f"  [{j}] href: {href[:100] if href else 'N/A'}")
                    if aria:
                        print(f"      aria: {aria[:50]}")
                    if text_short:
                        print(f"      text: {text_short}")
                except Exception as e:
                    print(f"  [{j}] Error: {e}")
        except Exception as e:
            print(f"Card error: {e}")
    
    browser.close()
    print("\nDone!")

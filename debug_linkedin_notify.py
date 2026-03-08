# -*- coding: utf-8 -*-
"""
LinkedIn Debug - Check notifications page
"""

from playwright.sync_api import sync_playwright
import os, time, tempfile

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
    
    # Login
    print("Going to LinkedIn...")
    page.goto('https://www.linkedin.com/', timeout=60000, wait_until='commit')
    time.sleep(3)
    
    print(f"URL: {page.url}")
    print("Login if needed...")
    time.sleep(10)  # Give time to login
    
    # Go to notifications
    print("\nGoing to notifications...")
    page.goto('https://www.linkedin.com/notifications/', timeout=60000, wait_until='commit')
    time.sleep(8)
    
    # Take screenshot
    page.screenshot(path='debug_notifications.png')
    print("Screenshot saved: debug_notifications.png")
    
    # Get page content
    content = page.content()
    print(f"\nPage length: {len(content)} chars")
    
    # Try to find notifications
    selectors = [
        'div.nt-card-list__item',
        'div.notification-item',
        'div.scaffold-finite-scroll__content',
    ]
    
    for sel in selectors:
        try:
            els = page.query_selector_all(sel)
            print(f"\nSelector '{sel}': {len(els)} elements")
            for i, el in enumerate(els[:3]):
                try:
                    text = el.inner_text().strip()[:100]
                    print(f"  [{i}] {text}")
                except Exception as e:
                    print(f"  [{i}] Error: {e}")
        except Exception as e:
            print(f"Selector '{sel}' error: {e}")
    
    # Get URL
    print(f"\nFinal URL: {page.url}")
    
    browser.close()
    print("\nDone!")

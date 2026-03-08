from playwright.sync_api import sync_playwright
import os, time, tempfile

# Use temporary profile instead of Default
temp_profile = os.path.join(tempfile.gettempdir(), 'chrome_test_profile')
print(f'Using temp profile: {temp_profile}')

with sync_playwright() as p:
    print('Launching browser...')
    browser = p.chromium.launch_persistent_context(
        temp_profile,
        headless=False,
        channel='chrome',
        args=['--disable-gpu', '--no-sandbox'],
        slow_mo=200
    )
    print('Browser launched!')
    
    page = browser.pages[0] if browser.pages else browser.new_page()
    print(f'Initial URL: {page.url}')
    
    print('Going to LinkedIn...')
    page.goto('https://www.linkedin.com/', timeout=60000, wait_until='commit')
    time.sleep(5)
    
    print(f'Current URL: {page.url}')
    
    print('Success!')
    
    browser.close()
    print('Done')

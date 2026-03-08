# -*- coding: utf-8 -*-
"""
LinkedIn Comment - Human-Like Mode
Adds random delays and human-like behavior to avoid detection
"""

import sys
import time
import random
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
from google import genai
import os
from dotenv import load_dotenv

load_dotenv(override=True)
api_key = os.getenv("GOOGLE_API_KEY")
client = genai.Client(api_key=api_key)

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
        slow_mo=200  # Slower = more human-like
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
    page.wait_for_timeout(3000)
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

def human_type(page, text, selector):
    """Type like a human with random delays."""
    print(f"    ⌨️  Human typing ({len(text)} chars)...")
    
    # Find element
    box = page.wait_for_selector(selector, timeout=5000)
    if not box:
        print(f"    ❌ Comment box nahi mila")
        return False
    
    box.click()
    time.sleep(random.uniform(0.5, 1.5))  # Human pause before typing
    
    # Clear existing
    try:
        box.press('Control+a')
        time.sleep(random.uniform(0.2, 0.5))
        box.press('Delete')
        time.sleep(random.uniform(0.2, 0.5))
    except:
        pass
    
    # Type word by word with random delays
    words = text.split()
    for i, word in enumerate(words):
        page.keyboard.type(word + ' ', delay=random.randint(50, 150))
        if i % 5 == 0:  # Pause every 5 words
            time.sleep(random.uniform(0.3, 0.8))
    
    time.sleep(random.uniform(0.5, 1.5))  # Final pause
    print(f"    ✅ Typed")
    return True

def generate_comment(post_content):
    """Generate 1-line comment."""
    print("\n🤖 Generating AI comment...")
    
    prompt = f"""Write ONE short LinkedIn comment (1 sentence, under 15 words) based on this post:

POST CONTENT:
{post_content[:500]}

GUIDELINES:
- Just 1 sentence
- Natural, conversational
- Ask a question OR make observation
- English only, no emojis
- Under 15 words

Comment:"""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        comment = response.text.strip()
        if len(comment) > 150:
            comment = comment[:150]
        print(f"    ✅ Generated: {comment}")
        return comment
    except Exception as e:
        print(f"    ❌ AI error: {e}")
        return "Great insights! What's your experience with this?"

def post_comment(page, comment_text):
    """Post comment with human-like behavior."""
    print("\n💬 Posting comment (human-like mode)...")
    
    # Find comment box
    selectors = [
        'div[contenteditable="true"][data-placeholder*="Comment" i]',
        'div[contenteditable="true"]',
    ]
    
    box = None
    for sel in selectors:
        try:
            el = page.wait_for_selector(sel, timeout=3000)
            if el and el.is_visible():
                box = el
                print(f"    ✅ Comment box found")
                break
        except:
            continue
    
    if not box:
        print("    ❌ Comment box nahi mila")
        return False
    
    # Human typing
    success = human_type(page, comment_text, selectors[0])
    if not success:
        return False
    
    # Wait before submitting (human behavior)
    wait_time = random.uniform(2, 4)
    print(f"    ⏳ Waiting {wait_time:.1f}s before posting...")
    time.sleep(wait_time)
    
    # Submit - try multiple methods
    print("    📤 Submitting...")
    
    # Method 1: Click Post button
    submit_selectors = [
        'button[aria-label*="Post comment" i]',
        'button[aria-label*="Post" i]',
        'button[type="submit"]',
    ]
    
    for sel in submit_selectors:
        try:
            btn = page.query_selector(sel)
            if btn and btn.is_visible() and btn.is_enabled():
                # Move mouse to button first (human-like)
                btn.hover()
                time.sleep(random.uniform(0.3, 0.7))
                btn.click()
                print(f"    ✅ Clicked: {sel}")
                
                # Wait for submission
                time.sleep(random.uniform(3, 5))
                print(f"    ✅ Comment submitted!")
                return True
        except Exception as e:
            continue
    
    # Method 2: Ctrl+Enter
    print("    ⌨️  Trying Ctrl+Enter...")
    page.keyboard.press('Control+Enter')
    time.sleep(random.uniform(3, 5))
    print(f"    ✅ Ctrl+Enter pressed")
    return True

def main():
    print("="*70)
    print("   🤖 LINKEDIN COMMENT - HUMAN-LIKE MODE")
    print("="*70)
    print("\n💡 Adds random delays to avoid LinkedIn detection\n")
    
    print("📝 Enter LinkedIn post URL:")
    post_url = input("> ").strip()
    
    if not post_url:
        print("❌ No URL provided")
        sys.exit(1)
    
    with sync_playwright() as p:
        kill_chrome()
        browser = launch_browser(p)
        page = browser.pages[0] if browser.pages else browser.new_page()
        
        if not login_if_needed(page):
            browser.close()
            return
        
        # Read post
        print(f"\n📖 Reading post...")
        page.goto(post_url, timeout=30000, wait_until='domcontentloaded')
        time.sleep(random.uniform(3, 5))  # Human reading time
        
        content = ""
        for sel in ['div.feed-shared-update-v2__description',
                    'span.update-components-text-component__caption']:
            try:
                el = page.query_selector(sel)
                if el and el.is_visible():
                    content = el.inner_text().strip()[:500]
                    print(f"    ✅ Content found ({len(content)} chars)")
                    break
            except:
                continue
        
        if not content:
            content = "LinkedIn post"
        
        # Generate comment
        comment = generate_comment(content)
        
        # Ask approval
        print(f"\n📤 Post this comment? (y/n):")
        choice = input("> ").strip().lower()
        
        if choice != 'y':
            print("\n⏭️  Skipped")
            browser.close()
            return
        
        # Post
        success = post_comment(page, comment)
        
        if success:
            print("\n" + "="*70)
            print("✅ SUCCESS! Check LinkedIn to verify comment")
            print("="*70)
        else:
            print("\n❌ Failed")
        
        browser.close()

if __name__ == '__main__':
    main()

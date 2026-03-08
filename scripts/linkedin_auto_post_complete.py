"""
linkedin_auto_post_complete.py - Complete LinkedIn Automation

ONE COMMAND:
1. Login (if not already logged in)
2. AI se post likhwao
3. Browser mein preview dekho
4. Approve/Reject karo
5. Automatically save ho jaye

Usage:
    python scripts/linkedin_auto_post_complete.py

Ya topic ke saath:
    python scripts/linkedin_auto_post_complete.py "business growth"
"""

import sys
import io

# Fix Windows console encoding for emojis
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import time
import subprocess
from pathlib import Path
from datetime import datetime
from google import genai
import os
from dotenv import load_dotenv

try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("ERROR: Playwright not installed")
    print("Run: pip install playwright && playwright install chromium")
    sys.exit(1)

load_dotenv()
client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

# Paths
VAULT = Path("AI_Employee_Vault")
DONE = VAULT / "Done"
REJECTED = VAULT / "Rejected"
LOGS = VAULT / "Logs"
SCRIPTS_DIR = Path(__file__).parent
SESSION = SCRIPTS_DIR / "linkedin_session"

for folder in [DONE, REJECTED, LOGS, SESSION]:
    folder.mkdir(parents=True, exist_ok=True)


def fetch_notifications(page):
    """Fetch all notifications from LinkedIn notifications page."""
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Notifications fetch ho rahe hain...")
    
    # Navigate to notifications page
    page.goto('https://www.linkedin.com/notifications/', timeout=60000)
    page.wait_for_timeout(3000)
    
    notifications = []
    
    # Scroll to load more notifications
    print("    Scrolling to load notifications...")
    for _ in range(3):
        page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
        time.sleep(2)
    
    # Take screenshot for debugging
    try:
        page.screenshot(path='debug_notifications.png')
        print("    Screenshot: debug_notifications.png")
    except:
        pass
    
    # LinkedIn notification structure from screenshot
    # Each notification is in a div with role="article" or article tag
    # Contains: actor name, action text, post preview, timestamp
    
    print("    Finding notification cards...")
    
    # Wait for notifications to load
    page.wait_for_timeout(2000)
    
    # Get all article/notification elements
    notification_cards = page.query_selector_all('article, div[role="article"], div.notification-item, li.notification-item')
    
    print(f"    Found {len(notification_cards)} notification cards")
    
    if not notification_cards:
        # Try alternative: find by content structure
        # Look for "commented on your post" text containers
        comment_notifs = page.query_selector_all('div:has-text("commented on your post"), div:has-text("reacted to your post"), div:has-text("followed you")')
        print(f"    Alternative search found {len(comment_notifs)} notifications")
    
    for i, card in enumerate(notification_cards[:10]):  # Max 10
        try:
            if not card.is_visible():
                continue
            
            # Get all text content from the card
            text_content = card.inner_text()
            
            # Skip if too short or empty
            if len(text_content.strip()) < 10:
                continue
            
            # Extract actor name using JavaScript
            actor = card.evaluate('''el => {
                let actor = el.querySelector('h4, h3, strong, a[href*="/in/"] span, span[aria-hidden="true"]');
                if (actor) {
                    let name = actor.innerText.substring(0, 50).trim();
                    // Filter out accessibility text like "Status is reachable"
                    if (name.includes('Status is') || name.includes('unread') || name.length < 2) {
                        // Try alternative: look for image alt text or link title
                        let img = el.querySelector('img[alt]');
                        if (img) {
                            let alt = img.getAttribute('alt');
                            if (alt && alt.length > 2 && !alt.includes('Status')) {
                                return alt.substring(0, 50);
                            }
                        }
                        // Try link href for profile
                        let profileLink = el.querySelector('a[href*="/in/"]');
                        if (profileLink) {
                            let href = profileLink.getAttribute('href');
                            if (href) {
                                // Extract name from URL
                                let match = href.match(/in\/([^/]+)/);
                                if (match) {
                                    return decodeURIComponent(match[1]).replace(/-/g, ' ').substring(0, 50);
                                }
                            }
                        }
                        return 'Someone';
                    }
                    return name;
                }
                return 'Someone';
            }''')
            
            if not actor or len(actor) < 2:
                actor = "Someone"
            
            # Determine action type from text
            action = "interacted"
            if "commented" in text_content.lower():
                action = "commented"
            elif "reacted" in text_content.lower():
                action = "reacted"
            elif "followed" in text_content.lower():
                action = "followed"
            elif "liked" in text_content.lower():
                action = "liked"
            elif "reposted" in text_content.lower():
                action = "reposted"
            elif "shared" in text_content.lower():
                action = "shared"
            
            # Extract post URL - look for links with /feed/update/ or /activities/
            post_url = None
            links = card.query_selector_all('a[href*="/feed/update/"], a[href*="/activities/"], a[href*="/posts/"]')
            for link in links:
                href = link.get_attribute('href')
                if href and len(href) > 20:
                    post_url = href
                    break
            
            # If no post URL found, skip this notification (can't comment without post)
            if not post_url:
                continue
            
            # Convert relative URL to full URL
            if post_url and not post_url.startswith('http'):
                post_url = 'https://www.linkedin.com' + post_url
            
            # Extract preview text using JavaScript
            preview_text = card.evaluate('''el => {
                let p = el.querySelector('p, span:not([class*="actor"])');
                return p ? p.innerText.substring(0, 200).replace(/\\n/g, ' ').trim() : '';
            }''')
            
            # Skip if preview contains "Unread notification" only
            if preview_text and 'Unread notification' in preview_text and len(preview_text) < 50:
                preview_text = text_content[:200]
            
            notifications.append({
                'index': len(notifications) + 1,
                'actor': actor,
                'action': action,
                'text': preview_text,
                'url': post_url,
                'is_new': i < 5
            })
            
        except Exception as e:
            print(f"    Error processing card {i}: {e}")
            continue
    
    # If still no notifications, try a more aggressive approach
    if not notifications:
        print("    Trying alternative extraction method...")
        # Find all links to posts
        all_post_links = page.query_selector_all('a[href*="/feed/update/"], a[href*="/activities/"]')
        print(f"    Found {len(all_post_links)} post links")
        
        for i, link in enumerate(all_post_links[:5]):
            try:
                href = link.get_attribute('href')
                if href and not href.startswith('http'):
                    href = 'https://www.linkedin.com' + href
                
                # Get parent text using JavaScript
                text = link.evaluate('''el => {
                    let p = el.closest('div') || el.parentElement;
                    return p ? p.innerText.substring(0, 200).replace(/\\n/g, ' ') : '';
                }''')
                
                # Extract actor from nearby elements
                actor_el = link.evaluate('''el => {
                    let p = el.closest('article, div[role="article"]');
                    if (p) {
                        let actor = p.querySelector('h4, h3, strong, a[href*="/in/"] span');
                        return actor ? actor.innerText.substring(0, 50) : 'Someone';
                    }
                    return 'Someone';
                }''')
                
                notifications.append({
                    'index': len(notifications) + 1,
                    'actor': actor if actor else "Someone",
                    'action': 'commented',
                    'text': text,
                    'url': href,
                    'is_new': i < 3
                })
                print(f"      Added: {actor}")
            except Exception as e:
                print(f"      Error: {e}")
                continue
    
    print(f"    Total: {len(notifications)} notifications with valid URLs")
    return notifications


def show_notifications_list(notifications):
    """Display numbered list of notifications."""
    print("\n" + "=" * 70)
    print("📬 NOTIFICATIONS")
    print("=" * 70)
    
    if not notifications:
        print("    Koi notification nahi hai")
        print("=" * 70)
        return
    
    for notif in notifications:
        new_badge = "🆕" if notif['is_new'] else "  "
        print(f"    {new_badge} {notif['index']}. {notif['actor']} - {notif['action']}")
        if notif['text']:
            # Truncate long text
            text = notif['text'][:80] + "..." if len(notif['text']) > 80 else notif['text']
            print(f"       \"{text}\"")
        print()
    
    print("=" * 70)


def handle_notifications_flow(browser, page):
    """Complete notifications handling flow - using same browser."""
    print("\n" + "=" * 70)
    print("📬 HANDLE NOTIFICATIONS (Browser opens, auto AI comment)")
    print("=" * 70)
    
    # Fetch notifications
    notifications = fetch_notifications(page)
    
    if not notifications:
        print("\n    Koi notifications nahi hain")
        return
    
    # Show notifications list
    show_notifications_list(notifications)
    
    # Get user selection
    while True:
        print("\nSelect notification to comment (1/2/3/4/5...) or 0 to skip:")
        try:
            choice = input("> ").strip()
            
            if choice == "0":
                print("    Skipping notifications...")
                break
            
            if not choice.isdigit():
                print("    Sirf number daalo (1/2/3/4/5...)")
                continue
            
            choice_num = int(choice)
            
            if choice_num < 1 or choice_num > len(notifications):
                print(f"    1 se {len(notifications)} ke beech number daalo")
                continue
            
            # Selected notification
            selected = notifications[choice_num - 1]
            print(f"\n    Selected: {selected['actor']} - {selected['action']}")
            
            # Build notification URL
            notif_url = selected['url']
            if not notif_url:
                print("    ❌ No valid URL for this notification")
                continue
            
            print(f"    URL: {notif_url[:60]}...")
            
            # Call auto_comment_on_page function (same browser)
            print("\n    Opening notification in same browser...")
            print("    AI comment generate ho raha hai...")
            
            success = auto_comment_on_page(page, notif_url)
            
            if success:
                print("\n    ✅ Comment posted successfully!")
            else:
                print("\n    ⚠️  Comment process had issues")
            
            # Ask for more
            print("\nMore notifications? (y/n) or type 'exit' to quit:")
            more = input("> ").strip().lower()
            
            if more == 'exit' or more == 'quit' or more == 'q':
                print("\n    Exiting notifications flow...")
                break
            
            if more != 'y':
                break
            
            # Refresh notifications
            print("\n    Refreshing notifications...")
            notifications = fetch_notifications(page)
            show_notifications_list(notifications)
            
        except EOFError:
            print("\n    Input error")
            break
        except Exception as e:
            print(f"\n    Error: {e}")
            break
    
    print("\n    Notifications flow complete!")


def auto_comment_on_page(page, post_url):
    """Comment on a post using existing browser page."""
    try:
        # Navigate to post
        print(f"    Going to post...")
        page.goto(post_url, timeout=60000, wait_until='domcontentloaded')
        page.wait_for_timeout(3000)
        
        # Scroll to comments section
        print("    Scrolling to comments...")
        for _ in range(5):
            page.keyboard.press('PageDown')
            time.sleep(1)
        
        # Take screenshot
        try:
            page.screenshot(path='debug_comment_page.png')
        except:
            pass
        
        # Extract post content for AI context
        print("    Extracting post content...")
        content = ""
        selectors = [
            'div.feed-shared-update-v2__description',
            'span.update-components-text-component__caption',
            'div.update-v2__content',
            'div.feed-shared-text-update',
        ]
        
        for sel in selectors:
            try:
                el = page.query_selector(sel)
                if el:
                    text = el.inner_text().strip()
                    if len(text) > 50:
                        content = text[:500]
                        print(f"    Found content ({len(content)} chars)")
                        break
            except:
                continue
        
        if not content:
            content = "LinkedIn post"
        
        # Generate AI comment
        print("    AI generating comment...")
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=f"Write ONE short, engaging LinkedIn comment (under 15 words) for this post:\n\n{content}"
            )
            comment = response.text.strip()[:120]
            # Remove any markdown
            comment = comment.replace('**', '').replace('*', '').replace('"', '')
            print(f"    AI Comment: {comment}")
        except Exception as e:
            comment = "Great insights! Thanks for sharing."
            print(f"    Using fallback comment: {comment}")
        
        # Ask user
        print(f"\n    Post comment? (y/n):")
        confirm = input("    > ").strip().lower()
        
        if confirm != 'y':
            print("    Comment cancelled")
            return False
        
        # Find comment box
        print("\n    Finding comment box...")
        comment_box = None
        
        comment_selectors = [
            'div[contenteditable="true"][data-placeholder*="Add a comment" i]',
            'div[contenteditable="true"][data-placeholder*="Comment" i]',
            'div[contenteditable="true"][aria-label*="Comment" i]',
            'div[contenteditable="true"]',
        ]
        
        for sel in comment_selectors:
            try:
                el = page.query_selector(sel)
                if el and el.is_visible():
                    comment_box = el
                    print(f"    Found comment box!")
                    break
            except:
                continue
        
        if not comment_box:
            # Try scrolling more
            print("    Scrolling more...")
            page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
            time.sleep(2)
            
            for sel in comment_selectors:
                try:
                    els = page.query_selector_all(sel)
                    for el in els:
                        try:
                            if el.is_visible():
                                comment_box = el
                                break
                        except:
                            continue
                    if comment_box:
                        break
                except:
                    continue
        
        if comment_box:
            # Click and type
            print("    Typing comment...")
            comment_box.click()
            time.sleep(2)
            
            # Clear any existing text
            page.keyboard.press('Control+a')
            time.sleep(0.5)
            page.keyboard.press('Delete')
            time.sleep(0.5)
            
            # Type comment
            page.keyboard.type(comment, delay=50)
            time.sleep(2)
            
            # Submit
            print("    Submitting comment...")
            
            # Try multiple submit methods
            submitted = False
            
            # Method 1: Post button
            submit_btns = page.query_selector_all('button[aria-label*="Post" i], button:has-text("Post")')
            for btn in submit_btns:
                try:
                    if btn.is_visible():
                        page.evaluate('(el) => el.click()', btn)
                        submitted = True
                        break
                except:
                    continue
            
            # Method 2: Ctrl+Enter
            if not submitted:
                page.keyboard.press('Control+Enter')
                submitted = True
            
            time.sleep(3)
            
            # Screenshot
            try:
                page.screenshot(path='debug_comment_submitted.png')
            except:
                pass
            
            print("    Comment submitted!")
            return True
        else:
            print("    ❌ Comment box nahi mila!")
            print(f"    Manual comment: {comment}")
            time.sleep(10)
            return False
            
    except Exception as e:
        print(f"    Error: {e}")
        return False


def kill_chrome():
    """Kill existing Chrome processes."""
    try:
        subprocess.run(['taskkill', '/F', '/IM', 'chrome.exe'], 
                      capture_output=True, timeout=5)
        time.sleep(2)
        return True
    except:
        return False


def ai_post_banao(topic):
    """Generate AI post with retry logic and fallback."""
    print(f"\n🤖 AI post likh raha hai: '{topic}'...")
    prompt = f"""Write a SHORT LinkedIn post about: {topic}
    - Start with emoji and catchy headline
    - ONLY 3 lines total
    - Use emojis
    - Add 3 hashtags at end
    - Engaging and professional English"""
    
    # Retry logic
    max_retries = 2
    retry_delay = 3
    
    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
            print("   ✅ Post generated!")
            return response.text
        except Exception as e:
            error_msg = str(e)
            if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg or "quota" in error_msg.lower():
                print(f"   ⚠️  Rate limit (Attempt {attempt + 1}/{max_retries})")
                if attempt < max_retries - 1:
                    print(f"   ⏱️  Waiting {retry_delay}s...")
                    time.sleep(retry_delay)
                else:
                    print("   ⚠️  Using fallback template...")
                    return generate_fallback(topic)
            else:
                print(f"   ⚠️  API error: {type(e).__name__}")
                return generate_fallback(topic)
    
    return generate_fallback(topic)


def generate_fallback(topic):
    """Fallback template if API fails - 3 lines only."""
    templates = [
        f"""🚀 **Key Insights on {topic.title()}**
Continuous learning drives success • Adaptability is crucial • Focus on delivering value
#{topic.replace(' ', '')} #Business #Growth""",

        f"""💭 **Let's Talk About {topic.title()}**
How is {topic} evolving in 2026? What challenges are you facing? Share your thoughts! 👇
#{topic.replace(' ', '')} #Discussion #Business""",

        f"""📌 **Top Tips for {topic.title()}**
Stay updated with trends • Network with professionals • Invest in learning
#{topic.replace(' ', '')} #Tips #Success""",
    ]

    return templates[hash(topic) % len(templates)]


def check_logged_in(page):
    """Check if already logged in to LinkedIn."""
    try:
        current_url = page.url
        if 'feed' in current_url.lower() or 'my-network' in current_url.lower():
            return True
        return False
    except:
        return False


def login_to_linkedin(page):
    """ALWAYS open login page first for email/password."""
    print("\n📝 LinkedIn login page load kar raha hai...")

    # Delete old session to force fresh login
    import shutil
    if SESSION.exists():
        print("    Purana session delete kar raha hai...")
        try:
            shutil.rmtree(str(SESSION))
            print("    ✅ Old session deleted!")
        except:
            pass

    # ALWAYS go to login page
    print("    Going to login page...")
    page.context.clear_cookies()
    page.goto('https://www.linkedin.com/login', wait_until='domcontentloaded', timeout=30000)
    page.wait_for_timeout(3000)

    print("\n" + "=" * 70)
    print("LINKEDIN LOGIN PAGE OPEN")
    print("=" * 70)
    print()
    print("Browser mein:")
    print("  1. Email enter karo")
    print("  2. Password enter karo")
    print("  3. Sign in click karo")
    print()
    print("Login ke baad automatically feed page khulega...")
    print("=" * 70)
    print()

    # Wait for login and redirect to feed
    max_wait = 60  # 1 minute
    waited = 0

    while waited < max_wait:
        time.sleep(1)
        waited += 1

        try:
            current_url = page.url
            
            # Check for logged-in pages
            if 'feed' in current_url.lower():
                print(f"\n✅ Login detected! ({waited}s) - Feed page")
                return True
            
            if 'my-network' in current_url.lower() or 'messaging' in current_url.lower():
                print(f"\n✅ Login detected! ({waited}s) - Logged in page")
                # Navigate to feed
                try:
                    page.goto('https://www.linkedin.com/feed/', timeout=15000)
                    page.wait_for_timeout(2000)
                except:
                    pass
                return True
            
            # Check for login page - if still on login, user hasn't completed
            if 'login' in current_url.lower() and waited > 5:
                # Check if user is on verification step
                try:
                    # Look for any logged-in indicator
                    profile_icon = page.query_selector('img[alt*="Me"]')
                    if profile_icon:
                        print(f"\n✅ Login detected! ({waited}s) - Profile found")
                        page.goto('https://www.linkedin.com/feed/', timeout=15000)
                        page.wait_for_timeout(2000)
                        return True
                except:
                    pass
            
            if waited % 10 == 0 and waited > 0:
                print(f"  [{waited}s/{max_wait}s] Waiting for login...")
        except:
            pass

    print("\n⚠️  Login timeout - continuing anyway...")
    print("    Manually navigate to feed if needed")
    page.wait_for_timeout(2000)
    return True  # Return True anyway to continue


def post_to_linkedin(content):
    """Post content to LinkedIn with approve/reject."""
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] LinkedIn feed khul raha hai...")
    
    with sync_playwright() as p:
        # Kill existing Chrome
        kill_chrome()
        
        # Launch browser
        print("    Browser launch ho raha hai...")
        print(f"    Session: {SESSION}")
        
        try:
            browser = p.chromium.launch_persistent_context(
                str(SESSION),
                headless=False,
                channel='chrome',
                args=[
                    '--disable-gpu',
                    '--disable-dev-shm-usage',
                    '--start-maximized',
                    '--no-sandbox',
                    '--disable-blink-features=AutomationControlled',
                    '--disable-extensions',
                    '--disable-background-networking',
                    '--disable-default-apps',
                    '--no-first-run'
                ],
                ignore_default_args=['--enable-automation'],
                slow_mo=100
            )
        except Exception as e:
            print(f"\n❌ ERROR: {e}")
            print("\nSolution:")
            print("  1. Close all Chrome windows")
            print("  2. Run: taskkill /F /IM chrome.exe")
            print("  3. Try again")
            return False
        
        page = browser.pages[0] if browser.pages else browser.new_page()
        
        # Check login
        if not login_to_linkedin(page):
            browser.close()
            return False
        
        # Navigate to feed
        print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Feed load ho raha hai...")
        page.goto('https://www.linkedin.com/feed/', timeout=60000)
        page.wait_for_timeout(5000)
        
        # Open post dialog
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Post box khol raha hai...")
        posted = False
        
        for sel in [
            'div.share-box-feed-entry__top-bar',
            'button.share-box-feed-entry__trigger',
            'div.share-creation-state__placeholder',
        ]:
            try:
                el = page.wait_for_selector(sel, timeout=3000)
                if el:
                    el.click()
                    page.wait_for_timeout(2000)
                    posted = True
                    break
            except:
                continue
        
        if not posted:
            try:
                page.get_by_text("Start a post").first.click(timeout=5000)
                posted = True
            except:
                pass
        
        if not posted:
            print("❌ Post box nahi khula!")
            browser.close()
            return False
        
        # Type content
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Content type ho raha hai...")
        page.wait_for_timeout(1000)
        
        try:
            editor = page.locator('.ql-editor').first
            editor.click()
            editor.type(content, delay=30)
        except:
            page.keyboard.type(content, delay=30)
        
        page.wait_for_timeout(2000)
        
        # Show preview in browser
        print("\n" + "=" * 70)
        print("👀 BROWSER MEIN APNI POST DEKHO!")
        print("=" * 70)
        print("  1 --> APPROVE  (Post ho jaegi)")
        print("  2 --> REJECT   (Post delete ho jaegi)")
        print("=" * 70)
        print("\n⏳ Terminal pe focus karo aur decision do...\n")

        # Get user decision while browser is open
        while True:
            try:
                choice = input("\nDecision (1=Approve / 2=Reject): ").strip()

                if choice == "1":
                    print("\n✅ Approved! Post ho rahi hai...")
                    success = False

                    for sel in [
                        'button.share-actions__primary-action',
                        '.share-actions__primary-action',
                    ]:
                        try:
                            btn = page.wait_for_selector(sel, timeout=3000)
                            if btn:
                                btn.click()
                                page.wait_for_timeout(4000)
                                success = True
                                break
                        except:
                            continue

                    if success:
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        filename = f"Post_{timestamp}.md"
                        (DONE / filename).write_text(content, encoding='utf-8')

                        log_file = LOGS / f"{datetime.now().strftime('%Y-%m-%d')}.txt"
                        with open(log_file, "a", encoding='utf-8') as f:
                            f.write(f"[{datetime.now().isoformat()}] POSTED: {filename}\n")

                        print("\n" + "=" * 70)
                        print("🎉 POST HO GAYI LINKEDIN PE!")
                        print("=" * 70)
                        
                        # 🆕 HANDLE NOTIFICATIONS (Browser opens, auto AI comment)
                        print("\n    Post complete! Ab notifications handle karte hain...")
                        handle_notifications_flow(browser, page)
                    else:
                        print("❌ Post button nahi mila!")

                    browser.close()
                    return success

                elif choice == "2":
                    print("\n❌ Rejected!")

                    for sel in [
                        'button[aria-label="Discard post"]',
                        'button:has-text("Discard")',
                    ]:
                        try:
                            btn = page.wait_for_selector(sel, timeout=2000)
                            if btn:
                                btn.click()
                                page.wait_for_timeout(1000)
                                try:
                                    confirm = page.wait_for_selector('button:has-text("Discard")', timeout=2000)
                                    if confirm:
                                        confirm.click()
                                except:
                                    pass
                                break
                        except:
                            continue

                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"Post_{timestamp}.md"
                    (REJECTED / filename).write_text(content, encoding='utf-8')

                    log_file = LOGS / f"{datetime.now().strftime('%Y-%m-%d')}.txt"
                    with open(log_file, "a", encoding='utf-8') as f:
                        f.write(f"[{datetime.now().isoformat()}] REJECTED: {filename}\n")

                    print("❌ Post reject ho gayi")
                    browser.close()
                    return False

                else:
                    print("Sirf 1 ya 2 daalo!")

            except EOFError:
                print("\nInput error")
                browser.close()
                return False


def update_dashboard_post(post_content, success):
    """Update Dashboard.md after post is complete."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    dashboard_path = VAULT / "Dashboard.md"
    
    # Create dashboard if doesn't exist
    if not dashboard_path.exists():
        dashboard_path.write_text("# LinkedIn Dashboard\n\n", encoding='utf-8')
    
    # Read existing content
    content = dashboard_path.read_text(encoding='utf-8')
    
    # Create new post entry
    status_emoji = "✅" if success else "❌"
    post_preview = post_content[:100].replace('\n', ' ').replace('|', '-')
    
    new_entry = f"""
## Recent Post - {timestamp}
| Metric | Value |
|--------|-------|
| Status | {status_emoji} {'Posted' if success else 'Failed/Rejected'} |
| Preview | {post_preview}... |

### Quick Stats
- Posts Today: Check Logs folder
- Last Post: {timestamp}
- Next Action: Monitor notifications

"""
    
    # Insert after first line (title)
    lines = content.split('\n')
    if len(lines) > 0 and lines[0].startswith('#'):
        new_content = lines[0] + '\n' + new_entry + '\n'.join(lines[1:])
    else:
        new_content = new_entry + content
    
    dashboard_path.write_text(new_content, encoding='utf-8')
    print(f"    📊 Dashboard updated!")


def main():
    """Main function."""
    print()
    print("=" * 70)
    print("          🚀 LINKEDIN AUTO POST - COMPLETE")
    print("          Login + AI Post + Preview + Approve")
    print("=" * 70)
    print()

    # Get topic
    if len(sys.argv) > 1:
        topic = " ".join(sys.argv[1:])
    else:
        topic = input("\n📝 Kis topic pe post chahiye? : ").strip()

    if not topic:
        print("❌ Topic likho!")
        return

    # Generate AI post
    post_content = ai_post_banao(topic)

    print("\n" + "=" * 70)
    print("📝 AI ne ye post likhi:")
    print("=" * 70)
    print(post_content)
    print("=" * 70)

    # Post to LinkedIn
    success = post_to_linkedin(post_content)

    # Update dashboard
    print("\n    Updating dashboard...")
    update_dashboard_post(post_content, success)

    print()
    print("=" * 70)
    if success:
        print("✅ SUCCESS! Process complete!")
    else:
        print("⚠️  Process ended")
    print("=" * 70)
    print()


if __name__ == '__main__':
    main()

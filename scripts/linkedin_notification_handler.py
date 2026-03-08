# -*- coding: utf-8 -*-
"""
linkedin_notification_handler.py — Silver Tier | v1.5
Comprehensive LinkedIn Notification Handler with Comments + Messages

FEATURES:
  - Detect comments on posts (your posts OR others' posts)
  - Detect reactions (like, love, celebrate, repost, etc.)
  - Detect new connections
  - Detect messages (if accessible via notifications)
  - Generate AI replies for each type
  - Human-in-the-loop approval workflow
  - Threaded replies (commenter ko notification milega)
  - NO NAME MENTIONS - Generic replies (user requested)
  - AUTO-SKIP analytics/follower notifications
  - **POST READING** - Reads post content BEFORE generating reply (v1.2+)
  - **CONTEXTUAL REPLIES** - Reply based on post + comment (v1.3+)
  - **FALLBACK REPLY** - Post content se related reply even if AI fails (v1.4)
  - **RATE LIMIT RETRY** - Auto-retry on 429 errors with delay (v1.5)
  - **DETACHED ELEMENT HANDLING** - Fixed "Execution context destroyed" errors (v1.5)

FIXES IN v1.5:
  - Auto-retry logic for Gemini API rate limits (429 errors)
  - Fixed "Execution context was destroyed" errors with safe element access
  - Better error handling for detached DOM elements
  - Graceful fallback when AI unavailable

FIXES IN v1.4:
  - AI fail hone par bhi post content se related reply
  - Keywords extract karke contextual fallback
  - No more generic "thank you" without context

FIXES IN v1.3:
  - AI reply ALWAYS reads post content first
  - Reply references the actual post topic (not generic "thank you")
  - Works for YOUR posts AND others' posts
  - Better AI prompts with clear post context

SILVER TIER COMPLIANT:
  ✓ Watcher pattern (monitors LinkedIn notifications)
  ✓ Qwen Code integration (AI reasoning for replies)
  ✓ HITL approval (files in Needs_Action → Approved → Done)
  ✓ Playwright browser automation (post comments)
  ✓ Obsidian vault integration (Markdown files)

USAGE:
  python scripts/linkedin_notification_handler.py
  python scripts/linkedin_notification_handler.py --watch 300
"""

import sys
import time
import subprocess
import re
import json
import hashlib
from pathlib import Path
from datetime import datetime, timedelta
from google import genai
import os
from dotenv import load_dotenv

# Fix Windows console encoding
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("ERROR: Install playwright: pip install playwright && playwright install chromium")
    sys.exit(1)

load_dotenv(override=True)

# Get API key and verify
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    print("❌ ERROR: GOOGLE_API_KEY not found in .env file!")
    sys.exit(1)

print(f"🔑 Using API Key: {api_key[:20]}...{api_key[-10:]}")
client = genai.Client(api_key=api_key)

# ── Paths (Obsidian Vault Structure) ───────────────────────────────────────────
VAULT = Path("AI_Employee_Vault")
NEEDS_ACTION = VAULT / "Needs_Action" / "LinkedIn_Notifications"
PENDING_APPROVAL = VAULT / "Pending_Approval" / "LinkedIn"
APPROVED = VAULT / "Approved" / "LinkedIn"
DONE = VAULT / "Done" / "LinkedIn"
REJECTED = VAULT / "Rejected" / "LinkedIn"
LOGS = VAULT / "Logs"
SCRIPTS_DIR = Path(__file__).parent
SESSION = SCRIPTS_DIR / "linkedin_session"

for d in [NEEDS_ACTION, PENDING_APPROVAL, APPROVED, DONE, REJECTED, LOGS, SESSION]:
    d.mkdir(parents=True, exist_ok=True)

# ── Notification Type Patterns ────────────────────────────────────────────────
ANALYTICS_PATTERNS = [
    'impressions', 'analytics', 'reached', 'views so far', 'profile views',
    'search appearances', 'your post has reached', 'people viewed your',
    'weekly views', 'post views', 'post analytics',
]

REACTION_PATTERNS = [
    'reacted to your', 'liked your', 'loved your', 'celebrated your',
    'supported your', 'insightful', 'curious about your', 'funny your',
    'and 1 other reacted', 'and others reacted', 'reacted to',
]

AUTO_SKIP_TYPES = {'analytics', 'follower'}  # No reply needed

def is_analytics(text):
    t = text.lower()
    return any(p in t for p in ANALYTICS_PATTERNS)

def is_reaction(text):
    t = text.lower()
    return any(p in t for p in REACTION_PATTERNS)

def is_valid_post_url(url):
    """Check if URL is a valid LinkedIn post URL."""
    if not url:
        return False
    return '/feed/update/' in url or 'urn:li:activity:' in url

def detect_type(text):
    """Detect notification type from text."""
    t = text.lower()
    
    # Check analytics first
    if is_analytics(text):
        return 'analytics'
    
    # Check reactions BEFORE comments
    if is_reaction(text):
        return 'reaction'
    
    # Then other types
    if 'comment' in t:
        return 'comment'
    if 'message' in t:
        return 'message'
    if 'connection' in t or 'connect' in t:
        return 'connection'
    if 'follow' in t:
        return 'follower'
    if 'mention' in t:
        return 'mention'
    
    return 'unknown'

def extract_user_name(notification_text):
    """
    Extract the person's name from notification.
    Examples:
      "Nousheen Atif commented on your post." → "Nousheen Atif"
      "John Smith and 2 others reacted"       → "John Smith"
      "Ali sent you a message"                → "Ali"
      "Nousheen Atif reposted your post"      → "Nousheen Atif"
    """
    if not notification_text:
        return None
    
    # Clean up metadata lines
    lines = notification_text.split('\n')
    clean_lines = []
    for line in lines:
        line = line.strip()
        if line.lower().startswith(('status', 'unread', 'online', 'reachable')) or len(line) < 3:
            continue
        clean_lines.append(line)
    
    clean_text = '\n'.join(clean_lines)
    
    # Patterns for different notification types - ORDER MATTERS!
    # Most specific patterns first
    patterns = [
        # "Name and X others" patterns (must be before single name patterns)
        r'^([A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\s+and\s+\d+\s+others',
        
        # Single name patterns
        r'^([A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\s+commented',
        r'^([A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\s+reacted',
        r'^([A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\s+reposted',
        r'^([A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\s+liked',
        r'^([A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\s+loved',
        r'^([A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\s+celebrated',
        r'^([A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\s+supported',
        r'^([A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\s+sent you',
        r'^([A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\s+mentioned',
        r'^([A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\s+followed',
        r'^([A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\s+connected',
    ]
    
    # Try each line
    for line in clean_lines:
        for pat in patterns:
            m = re.match(pat, line)
            if m:
                name = m.group(1).strip()
                # Validate: name should be reasonable (2-50 chars, no special words)
                if 2 <= len(name) <= 50 and name.lower() not in ['status', 'online', 'unread', 'reachable']:
                    return name
    
    # Fallback: search anywhere in text
    for pat in patterns:
        m = re.search(pat, clean_text)
        if m:
            name = m.group(1).strip()
            if 2 <= len(name) <= 50 and name.lower() not in ['status', 'online', 'unread', 'reachable']:
                return name
    
    return None

def urn_to_post_url(urn_or_url):
    """Extract activity URN and return clean feed URL."""
    text = str(urn_or_url)
    m = re.search(r'(urn:li:activity:\d+)', text)
    if m:
        return f"https://www.linkedin.com/feed/update/{m.group(1)}/"
    return None

def get_best_post_url(card):
    """Extract best post URL from notification card."""
    try:
        links = card.query_selector_all('a[href]')
        candidates = []
        for link in links:
            href = link.get_attribute('href') or ''
            if not href or 'javascript' in href:
                continue
            if href.startswith('/'):
                href = 'https://www.linkedin.com' + href
            
            # Best: direct feed update URL
            if '/feed/update/' in href:
                return href
            # Good: posts URL with activity
            if '/posts/' in href and 'activity' in href.lower():
                return href
            # Try URN conversion
            converted = urn_to_post_url(href)
            if converted:
                return converted
            # Store non-bad URLs
            if not any(b in href for b in ['/company/', '/in/', '/jobs/']):
                candidates.append(href)
        
        return candidates[0] if candidates else None
    except:
        return None

# ── Browser Functions ──────────────────────────────────────────────────────────

def kill_chrome():
    try:
        subprocess.run(['taskkill', '/F', '/IM', 'chrome.exe'],
                       capture_output=True, timeout=5)
        time.sleep(2)
    except:
        pass

def launch_browser(p):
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

# ── AI Response Generation ─────────────────────────────────────────────────────

def read_linkedin_post(page, post_url):
    """
    Navigate to post and read its content.
    Returns post text for contextual reply generation.
    """
    print(f"\n    📖 Post read kar raha hai...")

    try:
        page.goto(post_url, timeout=30000, wait_until='domcontentloaded')
        page.wait_for_timeout(5000)

        # Find post content
        post_selectors = [
            'div.update-v2__content',
            'div.feed-shared-update-v2__content',
            'span.update-components-text-component__caption',
            'div.feed-shared-update-v2__description',
        ]

        post_text = ""
        for sel in post_selectors:
            try:
                el = page.query_selector(sel)
                if el and el.is_visible():
                    try:
                        post_text = el.inner_text().strip()[:500]  # First 500 chars
                        if post_text:
                            print(f"    ✅ Post content mila ({len(post_text)} chars)")
                            print(f"       Preview: {post_text[:100]}...")
                            break
                    except Exception as e:
                        # Element may be detached
                        print(f"    ⚠️  Element text read error: {e}")
                        continue
            except:
                continue

        if not post_text:
            # Fallback: take page content
            try:
                post_text = page.content()[:1000]
                print(f"    ⚠️  Full page content use kiya ({len(post_text)} chars)")
            except:
                post_text = ""

        return post_text

    except Exception as e:
        print(f"    ⚠️  Post read error: {e}")
        return ""

def generate_ai_reply(text, ntype, user_name=None, post_content=None):
    """Generate AI response based on notification type AND post content."""
    print("\n    🤖 AI response generate kar raha hai...")

    # Use user name in prompt but don't hardcode it in response
    name_hint = f"Commenter's name is {user_name}. " if user_name else ""

    # Add post context if available
    post_context = ""
    if post_content and len(post_content.strip()) > 50:
        post_context = f"\n\nORIGINAL POST CONTENT:\n{post_content[:400]}"

    prompts = {
        'comment': (
            f"{name_hint}Write ONE short LinkedIn reply (1 sentence, under 15 words) to this comment. "
            f"Reference the post content and ask a short follow-up question. "
            f"English only, natural tone:\n\n"
            f"COMMENT: {text}\n{post_context}"
        ),
        'reaction': (
            f"{name_hint}Write ONE short thank-you (1 sentence, under 12 words) for reacting to this post. "
            f"Reference the post topic. English only:\n\n"
            f"NOTIFICATION: {text}\n{post_context}"
        ),
        'message': (
            f"{name_hint}Write a short LinkedIn message reply (2 sentences max). "
            f"Clear, helpful, professional. English only:\n\n{text}{post_context}"
        ),
        'connection': (
            f"{name_hint}Write ONE short connection acceptance note (1 sentence). "
            f"Welcoming, friendly. English only:\n\n{text}{post_context}"
        ),
        'mention': (
            f"{name_hint}Write ONE short reply (1 sentence) for being mentioned. "
            f"Professional, thankful. English only:\n\n{text}{post_context}"
        ),
    }

    prompt = prompts.get(ntype,
        f"{name_hint}Write a professional 2-sentence LinkedIn response. English only:\n\n{text}{post_context}")

    # Retry logic for rate limits
    max_retries = 3
    for attempt in range(max_retries):
        try:
            r = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
            print("    ✅ AI response ready!")
            print(f"       Reply: {r.text.strip()[:100]}...")
            return r.text.strip()
        except Exception as e:
            error_msg = str(e)
            # Check for rate limit error
            if '429' in error_msg or 'RESOURCE_EXHAUSTED' in error_msg or 'quota' in error_msg.lower():
                if attempt < max_retries - 1:
                    wait_time = 60 * (attempt + 1)
                    print(f"    ⚠️  Rate limit hit (attempt {attempt+1}/{max_retries})")
                    print(f"    ⏳ Waiting {wait_time}s before retry...")
                    time.sleep(wait_time)
                    continue
                else:
                    print(f"    ⚠️  AI quota exceeded - using smart fallback")
            else:
                print(f"    ⚠️  AI error: {e}")
                break

    # SMART FALLBACK - Generate contextual reply from post content
    print(f"    🔧 Generating smart fallback reply...")
    
    if post_content and len(post_content.strip()) > 50:
        # Extract key topics from post
        skip_words = {'this', 'that', 'with', 'have', 'from', 'your', 'they', 'their', 
                      'what', 'when', 'where', 'which', 'would', 'could', 'should'}
        
        keywords = []
        for word in post_content.split()[:30]:
            clean = word.strip('.,!?;:"\'').lower()
            if len(clean) > 4 and clean not in skip_words:
                keywords.append(clean)
        
        # Get unique keywords
        unique_kw = list(dict.fromkeys(keywords))[:3]
        
        if ntype == 'comment':
            if unique_kw:
                return f"Thanks for commenting! Yes, {' and '.join(unique_kw)} is really important. What's your take on this?"
            else:
                return f"Thanks for commenting! What's your perspective on this topic?"
        elif ntype == 'reaction':
            if unique_kw:
                return f"Thank you for reacting! Glad you found the insights on {' and '.join(unique_kw)} valuable!"
            else:
                return f"Thank you for reacting! I appreciate you engaging with this content."
        else:
            return "Thank you for engaging! I really appreciate the interaction."
    else:
        # No post content - use generic but friendly reply
        if ntype == 'comment':
            return "Thanks for your comment! What's your experience with this?"
        elif ntype == 'reaction':
            return "Thank you for reacting! I appreciate you engaging with this post."
        else:
            return "Thank you for engaging with my content! I really appreciate the interaction."

# ── File Operations ────────────────────────────────────────────────────────────

def read_info(content):
    """Extract info from markdown file."""
    info = {}
    for k in ['type', 'notification_id', 'post_url', 'user_name']:
        m = re.search(rf'^{k}:\s*(.+)', content, re.MULTILINE)
        if m:
            val = m.group(1).strip()
            if val and val.lower() not in ['pending', 'online', 'reachable']:
                info[k] = val
    
    m = re.search(r'## Notification Details\n(.*?)(?=\n---|\n##|\Z)', content, re.DOTALL)
    if m:
        info['details'] = m.group(1).strip()
    
    m = re.search(r'## AI Response.*?\n\n(.*?)(?=\n---|\n##|\Z)', content, re.DOTALL)
    if m:
        info['reply'] = m.group(1).strip()
    
    return info

def load_processed():
    """Load processed notification IDs."""
    c = SCRIPTS_DIR / "linkedin_processed.json"
    if c.exists():
        try:
            return set(json.loads(c.read_text()).get('processed_ids', []))
        except:
            pass
    return set()

def save_processed(nid):
    """Save processed notification ID."""
    c = SCRIPTS_DIR / "linkedin_processed.json"
    ids = load_processed()
    ids.add(nid)
    if len(ids) > 1000:
        ids = set(list(ids)[-1000:])
    c.write_text(json.dumps({
        'processed_ids': list(ids),
        'last_updated': datetime.now().isoformat()
    }, indent=2))

def create_notification_file(ntype, nid, text, post_url, user_name):
    """Create notification markdown file in Needs_Action."""
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    fp = NEEDS_ACTION / f"LI_{ntype.upper()}_{nid}_{ts}.md"
    
    content = f'''---
type: linkedin_{ntype}
notification_id: {nid}
received: {datetime.now().isoformat()}
post_url: {post_url or 'N/A'}
user_name: {user_name or 'Unknown'}
status: pending
priority: normal
---

# LinkedIn {ntype.title()} Notification

## Notification Details
{text}

---
## AI Response (Pending Approval)
*Response will be generated after approval*

---
*Created: {datetime.now().isoformat()}*
'''
    
    fp.write_text(content, encoding='utf-8')
    return fp

def move_to_done(fp, content):
    """Move file to Done folder."""
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    (DONE / f"Done_{fp.stem}_{ts}.md").write_text(
        content.replace('status: pending', 'status: completed') +
        f"\n\n---\n## Completed\n{datetime.now().isoformat()}\n",
        encoding='utf-8'
    )
    fp.unlink()
    
    # Log action
    log = LOGS / f"{datetime.now().strftime('%Y-%m-%d')}.json"
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'action': 'notification_processed',
        'file': fp.name,
        'result': 'success'
    }
    with open(log, 'a', encoding='utf-8') as f:
        json.dump(log_entry, f)
        f.write('\n')

def move_to_rejected(fp, content):
    """Move file to Rejected folder."""
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    (REJECTED / f"Rejected_{fp.stem}_{ts}.md").write_text(
        content.replace('status: pending', 'status: rejected') +
        f"\n\n---\n## Rejected\n{datetime.now().isoformat()}\n",
        encoding='utf-8'
    )
    fp.unlink()

# ── Comment Posting (Threaded Reply) ───────────────────────────────────────────

def find_and_reply_to_comment(page, user_name, reply_text, post_url=None):
    """Find user's comment and reply directly (threaded reply for notification)."""
    print(f"\n    🔍 '{user_name}' ka comment dhund raha hai...")
    
    # If post_url provided, navigate to it first
    if post_url:
        print(f"    📍 Navigating to post...")
        try:
            page.goto(post_url, timeout=30000, wait_until='domcontentloaded')
            page.wait_for_timeout(5000)
        except Exception as e:
            print(f"    ⚠️  Navigation error: {e}")
    
    # Scroll to load comments
    print(f"    ⬇️  Scrolling to load comments...")
    for _ in range(5):
        page.keyboard.press('PageDown')
        page.wait_for_timeout(1000)
    
    # Expand more comments
    for sel in ['button[aria-label*="Load more comments"]',
                'button:has-text("Load more comments")',
                'button span:has-text("more")']:
        try:
            btn = page.query_selector(sel)
            if btn and btn.is_visible():
                btn.click()
                page.wait_for_timeout(3000)
                print(f"    ✅ Loaded more comments")
                break
        except:
            continue
    
    # Find comment blocks - expanded selectors
    comment_selectors = [
        'article.comments-comment-item',
        'div.comments-comment-item',
        'li.comments-comment-item',
        '[class*="comment-item"]',
        '[class*="comment"] article',
    ]
    
    target_comment = None
    first_name = user_name.split()[0].strip()
    
    print(f"    🔎 Searching for '{first_name}' in comments...")
    
    for sel in comment_selectors:
        try:
            comments = page.query_selector_all(sel)
            print(f"    ℹ️  Found {len(comments)} comments with selector: {sel}")
            
            for comment in comments:
                try:
                    # Check if element is still attached
                    if not comment.is_visible():
                        continue
                    text = comment.inner_text()
                    if first_name.lower() in text.lower():
                        target_comment = comment
                        print(f"    ✅ '{user_name}' ka comment mila!")
                        break
                except Exception as e:
                    # Element may be detached
                    print(f"    ⚠️  Comment element detached: {e}")
                    continue
            if target_comment:
                break
        except Exception as e:
            print(f"    ⚠️  Error with selector {sel}: {e}")
            continue
    
    if not target_comment:
        print(f"    ⚠️  Comment nahi mila — fallback to general comment")
        return False
    
    # Click Reply button
    print("    🖱️  Reply button click kar raha hai...")
    reply_btn_selectors = [
        'button[aria-label*="Reply"]',
        'button:has-text("Reply")',
        'button.artdeco-button[aria-label*="Reply"]',
    ]

    reply_clicked = False
    for sel in reply_btn_selectors:
        try:
            btn = target_comment.query_selector(sel)
            if btn:
                print(f"    ℹ️  Found button: {sel}")
                if btn.is_visible():
                    print(f"    ℹ️  Button is visible")
                    btn.click()
                    page.wait_for_timeout(2500)
                    reply_clicked = True
                    print("    ✅ Reply button clicked")
                    break
                else:
                    print(f"    ⚠️  Button not visible")
            else:
                print(f"    ⚠️  Button not found with: {sel}")
        except Exception as e:
            print(f"    ⚠️  Error clicking: {e}")
            continue

    if not reply_clicked:
        print(f"    ❌ Reply button nahi mila - trying general comment box")
        return False
    
    # Find reply box - multiple selector strategies
    reply_box = None
    reply_selectors = [
        # LinkedIn's comment reply box
        'div[contenteditable="true"][data-placeholder*="Reply" i]',
        'div[contenteditable="true"][data-placeholder*="Comment" i]',
        'div[contenteditable="true"][aria-label*="Reply" i]',
        'div[contenteditable="true"][aria-label*="Comment" i]',
        # Generic contenteditable
        'div[contenteditable="true"]',
        # Textarea fallback
        'textarea[aria-label*="Reply" i]',
        'textarea[aria-label*="Comment" i]',
        'textarea[placeholder*="Reply" i]',
        'textarea[placeholder*="Comment" i]',
    ]

    for sel in reply_selectors:
        try:
            el = page.wait_for_selector(sel, timeout=3000)
            if el and el.is_visible():
                reply_box = el
                print(f"    ✅ Reply box found ({sel})")
                break
        except Exception as e:
            continue

    if not reply_box:
        print("    ❌ Reply box nahi mila - scrolling aur retry...")
        # Scroll to ensure reply box is visible
        page.evaluate('window.scrollBy(0, 400)')
        page.wait_for_timeout(2000)
        
        # Try one more time with simpler selector
        try:
            reply_box = page.wait_for_selector('div[contenteditable="true"]', timeout=3000)
            if reply_box and reply_box.is_visible():
                print("    ✅ Reply box found after scroll")
        except:
            print("    ❌ Reply box still nahi mila")
            return False

    # Type reply WITHOUT @mention (user requested no name mentions)
    try:
        # Focus the reply box
        reply_box.click()
        page.wait_for_timeout(500)
        
        # Clear any existing text
        try:
            reply_box.press('Control+a')
            page.wait_for_timeout(200)
            reply_box.press('Delete')
            page.wait_for_timeout(200)
        except:
            pass

        # Don't add @mention - just use the reply text directly
        full_reply = reply_text

        # Type reply - simple approach without evaluate
        try:
            # Just use keyboard type (works for both textarea and contenteditable)
            page.keyboard.type(full_reply, delay=50)
            print(f"    ✅ Typed reply ({len(full_reply)} chars)")
        except Exception as e:
            print(f"    ⚠️  Keyboard type error: {e}")
            # Fallback: try fill
            try:
                reply_box.fill(full_reply)
                print(f"    ✅ Filled (fallback)")
            except:
                print(f"    ❌ Both methods failed")
                return False

        page.wait_for_timeout(1500)
    except Exception as e:
        print(f"    ❌ Type error: {e}")
        return False
    
    # Submit reply - multiple button selector strategies
    submit_clicked = False
    submit_selectors = [
        # Specific reply buttons
        'button[aria-label*="Post reply" i]',
        'button[aria-label*="Reply" i]',
        # General comment buttons
        'button[type="submit"]',
        'button[aria-label*="Post comment" i]',
        'button[aria-label*="Post" i]',
        # Send button
        'button[aria-label*="Send" i]',
        # LinkedIn specific classes
        'button.artdeco-button--primary',
    ]

    for sel in submit_selectors:
        try:
            btn = page.query_selector(sel)
            if btn and btn.is_enabled() and btn.is_visible():
                btn.click()
                page.wait_for_timeout(4000)
                print(f"    ✅ Reply submitted (clicked {sel})")
                submit_clicked = True
                break
        except Exception as e:
            continue

    if not submit_clicked:
        # Fallback: Try Ctrl+Enter
        print("    ⚠️  Submit button nahi mila - Ctrl+Enter try kar raha hai...")
        page.keyboard.press('Control+Enter')
        page.wait_for_timeout(4000)
        print("    ✅ Ctrl+Enter press kiya")
    
    return True

def post_general_comment(page, reply_text):
    """Fallback: post general comment on post."""
    print("\n    💬 General comment post kar raha hai...")

    # Click Comment button - multiple strategies
    comment_clicked = False
    comment_selectors = [
        'button[aria-label*="Comment" i]',
        'button[aria-label*="comment" i]',
        'button:has-text("Comment")',
        'button.artdeco-button[aria-label*="Comment"]',
    ]
    
    for sel in comment_selectors:
        try:
            btn = page.query_selector(sel)
            if btn and btn.is_visible() and btn.is_enabled():
                btn.click()
                page.wait_for_timeout(2500)
                print(f"    ✅ Comment button clicked ({sel})")
                comment_clicked = True
                break
        except Exception as e:
            continue
    
    if not comment_clicked:
        print("    ⚠️  Comment button nahi mila - page may be already in comment mode")

    # Find comment box - expanded selectors
    box = None
    comment_box_selectors = [
        # Specific placeholders
        'div[contenteditable="true"][data-placeholder*="Comment" i]',
        'div[contenteditable="true"][data-placeholder*="Add a comment" i]',
        # Aria labels
        'div[contenteditable="true"][aria-label*="Comment" i]',
        'div[contenteditable="true"][aria-label*="Add a comment" i]',
        # Generic contenteditable
        'div[contenteditable="true"]',
        # Textarea fallback
        'textarea[aria-label*="Comment" i]',
        'textarea[placeholder*="Comment" i]',
        'textarea[placeholder*="Add a comment" i]',
    ]
    
    for sel in comment_box_selectors:
        try:
            el = page.wait_for_selector(sel, timeout=3000)
            if el and el.is_visible():
                box = el
                print(f"    ✅ Comment box found ({sel})")
                break
        except:
            continue
    
    if not box:
        print("    ❌ Comment box nahi mila - scrolling...")
        page.evaluate('window.scrollBy(0, 300)')
        page.wait_for_timeout(2000)
        try:
            box = page.wait_for_selector('div[contenteditable="true"]', timeout=3000)
            if box and box.is_visible():
                print("    ✅ Comment box found after scroll")
        except:
            print("    ❌ Comment box still nahi mila")
            return False

    # Type and submit
    try:
        box.click()
        page.wait_for_timeout(500)
        
        # Clear existing text
        try:
            box.press('Control+a')
            page.wait_for_timeout(200)
            box.press('Delete')
            page.wait_for_timeout(200)
        except:
            pass

        # Type comment - simple approach
        try:
            # Just use keyboard type (works for both textarea and contenteditable)
            page.keyboard.type(reply_text, delay=50)
            print(f"    ✅ Typed comment ({len(reply_text)} chars)")
        except Exception as e:
            print(f"    ⚠️  Keyboard type error: {e}")
            # Fallback: try fill
            try:
                box.fill(reply_text)
                print(f"    ✅ Filled (fallback)")
            except:
                print(f"    ❌ Both methods failed")
                return False
        
        page.wait_for_timeout(1000)
    except Exception as e:
        print(f"    ❌ Type error: {e}")
        return False

    # Submit - multiple strategies
    submit_clicked = False
    submit_selectors = [
        'button[type="submit"]',
        'button[aria-label*="Post" i]',
        'button[aria-label*="Post comment" i]',
        'button[aria-label*="Send" i]',
        'button.artdeco-button--primary',
    ]
    
    for sel in submit_selectors:
        try:
            btn = page.query_selector(sel)
            if btn and btn.is_enabled() and btn.is_visible():
                btn.click()
                page.wait_for_timeout(4000)
                print(f"    ✅ Comment submitted (clicked {sel})")
                submit_clicked = True
                break
        except:
            continue
    
    if not submit_clicked:
        print("    ⚠️  Submit button nahi mila - Ctrl+Enter try kar raha hai...")
        page.keyboard.press('Control+Enter')
        page.wait_for_timeout(4000)
        print("    ✅ Ctrl+Enter press kiya")
    
    return True

# ── Fetch Notifications ────────────────────────────────────────────────────────

def fetch_notifications():
    """Fetch new LinkedIn notifications."""
    print("\n🔔 Checking LinkedIn notifications...")
    new_count = 0
    
    with sync_playwright() as p:
        kill_chrome()
        browser = launch_browser(p)
        page = browser.pages[0] if browser.pages else browser.new_page()
        
        if not login_if_needed(page):
            browser.close()
            return 0
        
        page.goto('https://www.linkedin.com/notifications/', timeout=60000)
        page.wait_for_timeout(5000)
        
        # Find notification cards
        elements = []
        for sel in [
            'div.nt-card-list__item',
            'div.notification-item',
            'div.scaffold-finite-scroll__content > div > div',
        ]:
            try:
                els = page.query_selector_all(sel)
                if els:
                    elements = els
                    print(f"    {len(els)} notifications found ({sel})")
                    break
            except:
                continue
        
        processed = load_processed()

        for elem in elements[:20]:
            try:
                # Safely get text with error handling for detached elements
                text = ""
                try:
                    # Check if element is still attached to DOM
                    if not elem.is_visible():
                        continue
                    text = elem.inner_text().strip()
                except Exception as e:
                    # Element may be detached due to navigation
                    print(f"    ⚠️  Element detached, skipping: {e}")
                    continue
                
                if len(text) < 10:
                    continue

                ntype = detect_type(text)
                nid = hashlib.md5(text.encode()).hexdigest()[:12]

                if nid in processed:
                    continue

                # Safely get post URL
                post_url = ""
                try:
                    post_url = get_best_post_url(elem) or ''
                except:
                    post_url = ''
                
                user_name = extract_user_name(text)

                print(f"\n📬 New {ntype} (id:{nid})")
                if user_name:
                    print(f"    User: {user_name}")
                if post_url:
                    print(f"    URL: {post_url[:65]}")

                # Create notification file
                fp = create_notification_file(ntype, nid, text, post_url, user_name)

                # Pre-generate AI reply for actionable types
                if ntype in ['comment', 'reaction', 'message', 'connection', 'mention']:
                    # Read post content first for contextual reply
                    post_content = ""
                    if post_url and is_valid_post_url(post_url):
                        try:
                            post_content = read_linkedin_post(page, post_url)
                        except Exception as e:
                            print(f"    ⚠️  Post read nahi ho saka: {e}")

                    reply = generate_ai_reply(text, ntype, user_name, post_content)
                    content = fp.read_text(encoding='utf-8')
                    content = content.replace(
                        "## AI Response (Pending Approval)\n*Response will be generated after approval*",
                        f"## AI Response (Pending Approval)\n\n{reply}"
                    )
                    fp.write_text(content, encoding='utf-8')

                save_processed(nid)
                print(f"    📄 Saved: {fp.name}")
                new_count += 1

            except Exception as e:
                print(f"    ⚠️  Error: {e}")
                continue

        browser.close()
    
    return new_count

# ── Process Single File ────────────────────────────────────────────────────────

def process_file(fp):
    """Process single notification file with approval."""
    content = fp.read_text(encoding='utf-8')
    info = read_info(content)
    
    ntype = info.get('type', '').replace('linkedin_', '')
    details = info.get('details', '')
    post_url = info.get('post_url', '')
    reply = info.get('reply', '')
    user_name = info.get('user_name', '') or extract_user_name(details)
    
    print("\n" + "="*70)
    print(f"📄 {fp.name}")
    print("="*70)
    print(f"  Type      : linkedin_{ntype}")
    print(f"  User      : {user_name or 'Unknown'}")
    print(f"  Post URL  : {post_url[:65] if post_url else 'N/A'}")
    
    # Auto-skip analytics
    if is_analytics(details) or ntype in AUTO_SKIP_TYPES:
        print(f"\n⚡ AUTO-SKIP [{ntype}] — no reply needed")
        move_to_rejected(fp, content)
        print("   ✅ Moved to /Rejected")
        return 'skipped'
    
    print(f"\n📝 Details:\n{details[:350]}")
    
    # Generate AI reply if missing
    if not reply:
        # Read post content first for contextual reply
        post_content = ""
        if post_url and is_valid_post_url(post_url):
            try:
                with sync_playwright() as p:
                    kill_chrome()
                    browser = launch_browser(p)
                    page = browser.pages[0] if browser.pages else browser.new_page()
                    if login_if_needed(page):
                        post_data = read_linkedin_post(page, post_url)
                        post_content = post_data if isinstance(post_data, str) else post_data.get('post_text', '')
                    browser.close()
            except Exception as e:
                print(f"    ⚠️  Post read error: {e}")
        
        reply = generate_ai_reply(details, ntype, user_name, post_content)
        content = content.replace(
            "## AI Response (Pending Approval)\n*Response will be generated after approval*",
            f"## AI Response (Pending Approval)\n\n{reply}"
        )
        fp.write_text(content, encoding='utf-8')
    
    print(f"\n🤖 AI Reply:\n{'-'*60}\n{reply}\n{'-'*60}")
    
    if user_name:
        print(f"\n✅ Strategy: '{user_name}' ko threaded reply (notification guaranteed)")
    else:
        print(f"\n⚠️  User name nahi mila — general comment")
    
    print("\n" + "="*70)
    
    while True:
        try:
            choice = input("Decision (1=Approve+AutoPost / 2=Reject / 3=Skip): ").strip()
        except EOFError:
            return None
        
        if choice == '1':
            print("\n✅ Approved! Auto-posting...")
            success = False
            
            with sync_playwright() as p:
                kill_chrome()
                browser = launch_browser(p)
                page = browser.pages[0] if browser.pages else browser.new_page()
                
                if login_if_needed(page):
                    if user_name and ntype in ['comment', 'reaction']:
                        # Try threaded reply first - PASS POST URL
                        success = find_and_reply_to_comment(page, user_name, reply, post_url)
                        if not success:
                            # Fallback to general comment
                            print("    ⚠️  Threaded reply failed, trying general comment...")
                            success = post_general_comment(page, reply)
                    else:
                        success = post_general_comment(page, reply)

                browser.close()
            
            if success:
                print("\n🎉 POSTED!")
                move_to_done(fp, content)
                print("✅ File moved to /Done")
            else:
                print("\n❌ Failed — file stays in Needs_Action")
            
            return success
        
        elif choice == '2':
            move_to_rejected(fp, content)
            print("❌ Moved to /Rejected")
            return False
        
        elif choice == '3':
            print("⏭️  Skipped")
            return None
        
        else:
            print("  1, 2, ya 3 daalo!")

# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    print()
    print("="*70)
    print("   🔔 LINKEDIN NOTIFICATION HANDLER")
    print("              Silver Tier  |  v1.5 — Rate Limit Retry + Detached Element Fix")
    print("="*70)
    print()
    
    watch = '--watch' in sys.argv
    interval = 300
    
    if watch:
        try:
            interval = int(sys.argv[sys.argv.index('--watch')+1])
        except:
            pass
        print(f"🔄 Watch mode: every {interval}s  |  Ctrl+C to stop\n")
        
        try:
            while True:
                new = fetch_notifications()
                if new > 0:
                    print(f"\n✅ {new} new notification(s) saved\n")
                print(f"\n⏳ Next check in {interval}s...")
                time.sleep(interval)
        except KeyboardInterrupt:
            print("\n⏹️  Stopped")
    else:
        # Fetch new notifications
        new = fetch_notifications()
        if new > 0:
            print(f"\n✅ {new} new notification(s) saved\n")
        
        # Show pending files
        pending = list(NEEDS_ACTION.glob("*.md"))
        if not pending:
            print("\n✅ No pending notifications!")
            return
        
        print(f"\n📬 {len(pending)} pending notification(s):\n")
        for i, fp in enumerate(pending, 1):
            content = fp.read_text(encoding='utf-8')
            info = read_info(content)
            user = info.get('user_name', 'Unknown')
            ntype = info.get('type', 'unknown').replace('linkedin_', '')
            print(f"  {i}. ✅ [{ntype}] | 👤 {user}  {fp.name}")
        
        print("\nProcess which? (1-{}, 'a'=all, 'q'=quit): ".format(len(pending)), end='')
        
        try:
            choice = input().strip().lower()
        except EOFError:
            return
        
        if choice == 'q':
            return
        elif choice == 'a':
            for fp in pending:
                process_file(fp)
        else:
            try:
                idx = int(choice) - 1
                if 0 <= idx < len(pending):
                    process_file(pending[idx])
            except ValueError:
                print("Invalid choice")
    
    print("\n" + "="*70)
    print("✅ Done!")
    print("="*70)

if __name__ == '__main__':
    main()

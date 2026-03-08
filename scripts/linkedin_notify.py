# -*- coding: utf-8 -*-
"""
LinkedIn Notification Processor - Simple & Clean
No browser automation, no captcha, no login issues
Just: Copy notification → Paste here → AI reply → File created
"""

import sys
import json
import hashlib
from pathlib import Path
from datetime import datetime
from google import genai
import os
from dotenv import load_dotenv

# Force reload environment
import importlib
import dotenv
importlib.reload(dotenv)
load_dotenv(override=True, verbose=True)

# Get and verify API key
api_key = os.getenv("GOOGLE_API_KEY")
print(f"\nUsing API Key: {api_key[:20]}...{api_key[-10:] if api_key else 'NONE'}")

if not api_key:
    print("ERROR: GOOGLE_API_KEY not found in .env!")
    sys.exit(1)

client = genai.Client(api_key=api_key)

# Paths
VAULT = Path("AI_Employee_Vault")
NEEDS_ACTION = VAULT / "Needs_Action" / "LinkedIn"
DONE = VAULT / "Done" / "LinkedIn"

for d in [NEEDS_ACTION, DONE]:
    d.mkdir(parents=True, exist_ok=True)

print("="*60)
print("LINKEDIN NOTIFICATION PROCESSOR")
print("="*60)
print("\n✅ Simple 3-Step Process:")
print("   1. Open LinkedIn in your browser")
print("   2. Copy any notification")
print("   3. Paste here → AI reply ready!\n")

print("STEP 1: Open LinkedIn")
print("   Press Enter to open LinkedIn in your browser...")
input()

# Open LinkedIn
import subprocess
subprocess.Popen(['start', 'https://www.linkedin.com/notifications/'], shell=True)

print("\n✅ LinkedIn opened!")
print("\nSTEP 2: Find & Copy Notification")
print("   - Go to Notifications (bell icon 🔔)")
print("   - Find a comment or reaction")
print("   - Copy the notification text (Ctrl+C)")
print("\nSTEP 3: Paste Here")
print("   Paste the notification text below:\n")

text = input("> ").strip()

if not text:
    print("\n❌ No text entered")
    print("   Run script again: python scripts/linkedin_notify.py")
    sys.exit(1)

# Extract URL if present
url = ""
if 'linkedin.com' in text:
    for word in text.split():
        if word.startswith('http'):
            url = word
            text = text.replace(word, '').strip()
            break

# AI generates contextual reply
print("\n🤖 AI analyzing notification...")
try:
    r = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"""Read this LinkedIn notification and write a natural reply.

NOTIFICATION:
{text}

INSTRUCTIONS:
- Read what they actually said
- Reference their specific points
- 1-2 sentences, conversational
- No names
- Respond to their content

REPLY:"""
    )
    reply = r.text.strip()[:150]
    print(f"\n✅ AI Reply:\n   {reply}")
except Exception as e:
    print(f"⚠️  AI error: {str(e)[:80]}")
    reply = "Thank you for your comment!"

# Create file
nid = hashlib.md5(text.encode()).hexdigest()[:12]
ts = datetime.now().strftime("%Y%m%d_%H%M%S")
fp = NEEDS_ACTION / f"LI_{nid}_{ts}.md"

content = f"""---
type: linkedin_notification
text: {text}
post_url: {url or 'N/A'}
time: {datetime.now().isoformat()}
status: ready
---

# LinkedIn Notification

## Original
{text}

---
## AI Reply
{reply}

---
## Action
[ ] Copy reply above
[ ] Paste on LinkedIn
[ ] Move to /Done

---
*Generated: {datetime.now().isoformat()}*
"""

fp.write_text(content, encoding='utf-8')

print("\n" + "="*60)
print("✅ COMPLETE!")
print("="*60)
print(f"\n📄 File: {fp.name}")
print(f"📍 Location: {NEEDS_ACTION}")
print(f"\n💡 Next Steps:")
print(f"   1. Open file in Obsidian")
print(f"   2. Copy AI reply")
print(f"   3. Go back to LinkedIn (still open)")
print(f"   4. Paste reply as comment")
print(f"   5. Move file to /Done")
print("\n" + "="*60)

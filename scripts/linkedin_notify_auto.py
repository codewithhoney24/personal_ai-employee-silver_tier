# -*- coding: utf-8 -*-
"""
LinkedIn Notification Processor - Stable API Key
"""

import sys
import json
import hashlib
from pathlib import Pat# linkedin_notify_auto.py
# Silver Tier LinkedIn Watcher (Notifications + Comments Only)

import sys
import hashlib
from datetime import datetime
from pathlib import Path

VAULT = Path("AI_Employee_Vault")
NEEDS_ACTION = VAULT / "Needs_Action" / "LinkedIn"

NEEDS_ACTION.mkdir(parents=True, exist_ok=True)


def create_notification_file(text: str):

    # Unique ID
    uid = hashlib.md5(text.encode()).hexdigest()[:12]

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    filename = f"LI_{uid}_{timestamp}.md"

    filepath = NEEDS_ACTION / filename

    content = f"""---
type: linkedin_notification
status: pending
created: {datetime.now().isoformat()}
source: linkedin
priority: normal
---

# LinkedIn Notification

{text}

---

## Human Action

Choose one:

- [ ] Reply
- [ ] Ignore
- [ ] Archive

Move file when done:

Needs_Action → Done
"""

    filepath.write_text(content, encoding="utf-8")

    print(f"\n📄 File Created: {filename}")
    print(f"📍 Location: {filepath}")


def main():

    if len(sys.argv) < 2:
        print("Usage:")
        print('python linkedin_notify_auto.py "notification text"')
        return

    notification = sys.argv[1]

    print("\n🔔 LinkedIn Notification Detected")

    create_notification_file(notification)

    print("\n✅ Saved to Obsidian Vault")


if __name__ == "__main__":
    main()
from datetime import datetime
from google import genai
import os

# Force reload environment variables
from dotenv import load_dotenv
import importlib
import dotenv
importlib.reload(dotenv)
load_dotenv(override=True, verbose=True)

# Get and verify API key
api_key = os.getenv("GOOGLE_API_KEY")
print(f"Using API Key: {api_key[:20]}...{api_key[-10:] if api_key else 'NONE'}")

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

# Get text from command line
if len(sys.argv) > 1:
    text = " ".join(sys.argv[1:])
else:
    print("No text provided")
    sys.exit(1)

# Extract URL if present
url = ""
if 'linkedin.com' in text:
    for word in text.split():
        if word.startswith('http'):
            url = word
            text = text.replace(word, '').strip()
            break

# AI generates reply
print("\n🤖 AI analyzing...")
try:
    r = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"Short LinkedIn reply (under 15 words):\n\n{text}"
    )
    reply = r.text.strip()[:150]
    print(f"✅ AI Reply: {reply}")
except Exception as e:
    print(f"⚠️  AI error")
    reply = "Thank you!"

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
[ ] Copy reply
[ ] Paste on LinkedIn
[ ] Move to /Done

---
*Generated: {datetime.now().isoformat()}*
"""

fp.write_text(content, encoding='utf-8')

print(f"\n📄 File: {fp.name}")
print(f"📍 Location: {NEEDS_ACTION}")
print(f"\n✅ Done! Check Obsidian vault")

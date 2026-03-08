# -*- coding: utf-8 -*-
"""
LinkedIn - Simple Working Version
No encoding issues, direct browser launch
"""

import sys
import time
import subprocess
from pathlib import Path
from datetime import datetime
from google import genai
import os
from dotenv import load_dotenv

# Load .env
load_dotenv(override=True)

# API Key
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    print("ERROR: GOOGLE_API_KEY not found!")
    sys.exit(1)

client = genai.Client(api_key=api_key)

# Paths
VAULT = Path("AI_Employee_Vault")
DONE = VAULT / "Done"
SESSION = Path("scripts/linkedin_session")
for d in [DONE, SESSION]:
    d.mkdir(parents=True, exist_ok=True)

print("="*70)
print("          LINKEDIN - SIMPLE WORKING VERSION")
print("="*70)
print()

# STEP 1: Get topic
print("STEP 1: Post Topic")
print("-"*70)
topic = input("Enter topic for LinkedIn post: ").strip()

if not topic:
    print("No topic entered. Exiting...")
    sys.exit(0)

# STEP 2: Generate AI post
print("\nSTEP 2: AI Generating Post...")
print("-"*70)
try:
    r = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"Write LinkedIn post about {topic}. 150 words, professional, with emojis and hashtags."
    )
    post = r.text.strip()
    print("OK - Post generated!\n")
except Exception as e:
    print(f"AI Error: {e}")
    post = f"Thoughts on {topic}...\n\n#{topic.replace(' ', '')}"

print("="*70)
print("AI POST:")
print("="*70)
print(post)
print("="*70)
print()

# STEP 3: Browser open karo
print("STEP 3: Opening Browser...")
print("-"*70)
print("Browser will open. Login if needed.")
print("Post type karne ke liye ready rehna.")
print()
input("Press Enter to open browser...")

# Open LinkedIn in browser
subprocess.Popen(['start', 'https://www.linkedin.com/feed/'], shell=True)

print("\nBrowser open ho gaya!")
print("Manual steps:")
print("  1. LinkedIn feed pe jao")
print("  2. 'Start a post' click karo")
print("  3. Upar wali post copy paste karo")
print("  4. Post button click karo")
print()

# STEP 4: Save to Done
print("STEP 4: Saving to Done folder...")
ts = datetime.now().strftime("%Y%m%d_%H%M%S")
fp = DONE / f"Post_{topic.replace(' ', '_')}_{ts}.md"
fp.write_text(post, encoding='utf-8')
print(f"OK - Saved to: {fp.name}")

print("\n" + "="*70)
print("DONE!")
print("="*70)
print("\nPost saved. Browser mein manually post kar do.")
print()

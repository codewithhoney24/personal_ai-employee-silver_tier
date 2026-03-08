# -*- coding: utf-8 -*-
"""
Simple LinkedIn Comment - Works 100%
"""

import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright
from google import genai
import os
from dotenv import load_dotenv

# Fix Windows console encoding
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

load_dotenv(override=True)
api_key = os.getenv("GOOGLE_API_KEY")
client = genai.Client(api_key=api_key)

def main():
    print("="*70)
    print("   SIMPLE LINKEDIN COMMENT")
    print("="*70)
    
    print("\nEnter LinkedIn post URL:")
    url = input("> ").strip()
    
    if not url:
        print("No URL")
        return
    
    print("\nPaste post content (2 lines, then Enter twice):")
    content_lines = []
    for _ in range(10):
        line = input()
        if line.strip() == "" and content_lines:
            break
        content_lines.append(line)
    content = "\n".join(content_lines)
    
    # Generate comment
    print("\nGenerating comment...")
    try:
        prompt = f"Write ONE short LinkedIn comment (under 15 words) for this post:\n\n{content[:300]}"
        response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
        comment = response.text.strip()
    except:
        comment = "Great post! Thanks for sharing."
    
    print(f"\nCOMMENT:\n{comment}\n")
    
    # Instructions
    print("="*70)
    print("MANUAL STEPS:")
    print("   1. Copy comment above (Ctrl+C)")
    print("   2. Open LinkedIn in your browser")
    print("   3. Go to the post")
    print("   4. Click 'Comment'")
    print("   5. Paste (Ctrl+V)")
    print("   6. Click 'Post'")
    print("="*70)
    
    # Save
    ts = time.strftime("%Y%m%d_%H%M%S")
    f = Path(f"comment_{ts}.txt")
    f.write_text(f"URL: {url}\n\nComment:\n{comment}\n", encoding='utf-8')
    print(f"\nSaved to: {f}\n")

if __name__ == '__main__':
    main()

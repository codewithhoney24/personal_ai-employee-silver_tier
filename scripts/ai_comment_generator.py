# -*- coding: utf-8 -*-
"""
AI Comment Generator - Simple Version
Generates AI comment, you paste manually
"""

import sys
import time
from pathlib import Path
from google import genai
import os
from dotenv import load_dotenv

# Fix Windows console
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

load_dotenv(override=True)
api_key = os.getenv("GOOGLE_API_KEY")
print(f"Using API Key: {api_key[:20]}...{api_key[-10:]}")
client = genai.Client(api_key=api_key)

def main():
    print("="*70)
    print("   AI LINKEDIN COMMENT GENERATOR")
    print("="*70)
    
    print("\nEnter LinkedIn post URL:")
    url = input("> ").strip()
    
    print("\nEnter post content (paste text, empty line to finish):")
    lines = []
    while True:
        try:
            line = input()
            if line.strip() == "" and len(lines) > 0:
                break
            lines.append(line)
        except:
            break
    
    content = "\n".join(lines).strip()
    
    if not content:
        print("\nNo content provided")
        return
    
    print(f"\nPost length: {len(content)} chars")
    
    # Generate
    print("\nGenerating AI comment...")
    prompt = f"Write ONE short LinkedIn comment (1 sentence, under 15 words):\n\n{content[:500]}"
    
    try:
        r = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
        comment = r.text.strip()
        if len(comment) > 150:
            comment = comment[:150]
    except Exception as e:
        print(f"AI error: {e}")
        comment = "Great post! Thanks for sharing."
    
    print("\n" + "="*70)
    print("GENERATED COMMENT:")
    print("="*70)
    print(comment)
    print("="*70)
    
    print("\nMANUAL STEPS:")
    print("  1. Copy comment above (Ctrl+C)")
    print("  2. Go to LinkedIn post")
    print("  3. Click Comment")
    print("  4. Paste (Ctrl+V)")
    print("  5. Click Post")
    
    # Save
    ts = time.strftime("%Y%m%d_%H%M%S")
    f = Path(f"comment_{ts}.txt")
    f.write_text(f"URL: {url}\n\nComment:\n{comment}\n", encoding='utf-8')
    print(f"\nSaved to: {f}")
    
    print("\n" + "="*70)
    print("DONE")
    print("="*70)

if __name__ == '__main__':
    main()

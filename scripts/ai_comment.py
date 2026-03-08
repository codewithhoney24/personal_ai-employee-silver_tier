# -*- coding: utf-8 -*-
"""
AI Comment Generator - Manual Post
100% Working - No Automation Issues
"""

import sys
import time
from pathlib import Path
from google import genai
import os
from dotenv import load_dotenv

if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

load_dotenv(override=True)
api_key = os.getenv("GOOGLE_API_KEY")
client = genai.Client(api_key=api_key)

def main():
    print("="*70)
    print("   AI COMMENT GENERATOR")
    print("="*70)
    
    print("\nPost URL:")
    url = input("> ").strip()
    
    print("\nPost content (copy from LinkedIn, paste here):")
    lines = []
    for _ in range(50):
        try:
            line = input()
            if line.strip() == "" and len(lines) > 0:
                break
            lines.append(line)
        except:
            break
    
    content = "\n".join(lines).strip()
    
    if not content:
        print("\nNo content")
        return
    
    print("\nGenerating AI comment...")
    
    try:
        r = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"Write ONE short LinkedIn comment (1 sentence, under 15 words):\n\n{content[:500]}"
        )
        comment = r.text.strip()
        if len(comment) > 150:
            comment = comment[:150]
    except Exception as e:
        print(f"Error: {e}")
        comment = "Great post! Thanks for sharing."
    
    print("\n" + "="*70)
    print("YOUR COMMENT:")
    print("="*70)
    print(comment)
    print("="*70)
    
    print("\nHOW TO POST:")
    print("  1. Copy comment above (Ctrl+C)")
    print("  2. LinkedIn post open karein")
    print("  3. Comment box mein click karein")
    print("  4. Paste karein (Ctrl+V)")
    print("  5. Post button click karein")
    print("\n  Yeh 100% kaam karega!")
    
    # Save
    ts = time.strftime("%Y%m%d_%H%M%S")
    f = Path(f"comment_{ts}.txt")
    f.write_text(f"URL: {url}\n\nComment:\n{comment}\n", encoding='utf-8')
    print(f"\nSaved: {f}")
    
    print("\n" + "="*70)
    print("DONE")
    print("="*70)

if __name__ == '__main__':
    main()

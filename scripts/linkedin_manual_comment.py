# -*- coding: utf-8 -*-
"""
LinkedIn AI Comment Generator - Manual Mode
Generates AI comments for you to paste manually (no automation)
"""

import sys
import time
from pathlib import Path
from google import genai
import os
from dotenv import load_dotenv

load_dotenv(override=True)
api_key = os.getenv("GOOGLE_API_KEY")
client = genai.Client(api_key=api_key)

def main():
    print("="*70)
    print("   🤖 LINKEDIN AI COMMENT GENERATOR (Manual Mode)")
    print("="*70)
    print("\n💡 AI generates comments, YOU paste them manually")
    print("   100% safe - LinkedIn can't detect!\n")
    
    print("📝 STEP 1: Paste the post content below")
    print("   (Go to LinkedIn, copy the post text, paste here)\n")
    print("Paste content (press Enter twice when done):")
    
    lines = []
    empty_lines = 0
    while True:
        try:
            line = input()
            if line.strip() == "":
                empty_lines += 1
                if empty_lines >= 2 and len(lines) > 0:
                    break
            else:
                empty_lines = 0
                lines.append(line)
        except EOFError:
            break
    
    content = "\n".join(lines).strip()
    
    if not content:
        print("\n❌ No content provided")
        return
    
    print(f"\n📝 Post length: {len(content)} chars")
    
    # Generate 5 different comment options
    print("\n🤖 Generating AI comments...\n")
    
    prompts = [
        f"Write ONE short LinkedIn comment (under 15 words) for this post. Ask a question:\n\n{content[:300]}",
        f"Write ONE short LinkedIn comment (under 15 words) for this post. Make an observation:\n\n{content[:300]}",
        f"Write ONE short LinkedIn comment (under 15 words) for this post. Share appreciation:\n\n{content[:300]}",
        f"Write ONE short LinkedIn comment (under 15 words) for this post. Add insight:\n\n{content[:300]}",
        f"Write ONE short LinkedIn comment (under 15 words) for this post. Relate personally:\n\n{content[:300]}",
    ]
    
    comments = []
    for i, prompt in enumerate(prompts, 1):
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
            comment = response.text.strip()
            if len(comment) > 150:
                comment = comment[:150]
            comments.append(comment)
            print(f"  {i}. {comment}")
        except Exception as e:
            print(f"  {i}. [AI error: {e}]")
            comments.append("Great post! Thanks for sharing.")
    
    # Display all options
    print("\n" + "="*70)
    print("💬 CHOOSE A COMMENT TO POST:")
    print("="*70)
    
    for i, comment in enumerate(comments, 1):
        print(f"\n  Option {i}:")
        print(f"  {comment}")
    
    print("\n" + "="*70)
    
    # Instructions
    print("\n📋 HOW TO POST:")
    print("   1. Copy your favorite comment above (Ctrl+C)")
    print("   2. Go to the LinkedIn post in your browser")
    print("   3. Click 'Comment' button")
    print("   4. Paste the comment (Ctrl+V)")
    print("   5. Click 'Post' button")
    print("\n✅ Done! Your comment will appear immediately.\n")
    
    # Save to file
    ts = time.strftime("%Y%m%d_%H%M%S")
    output_file = Path(f"linkedin_comments_{ts}.txt")
    
    content_text = f"""LinkedIn Comment Options
Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}

Post Content:
{content[:500]}

---
Comment Options:
"""
    for i, comment in enumerate(comments, 1):
        content_text += f"\n{i}. {comment}\n"
    
    output_file.write_text(content_text, encoding='utf-8')
    print(f"💾 Comments saved to: {output_file}\n")
    
    print("="*70)
    print("✅ Copy any comment and paste it on LinkedIn!")
    print("="*70)

if __name__ == '__main__':
    main()

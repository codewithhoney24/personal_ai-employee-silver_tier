# -*- coding: utf-8 -*-
"""
Manual Comment Helper - Semi-Automated
Opens post in your browser, you just paste the AI-generated comment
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

def read_post_manual():
    """User manually pastes post content."""
    print("\n📝 STEP 1: Copy post content from LinkedIn")
    print("   1. Open the post in your browser")
    print("   2. Copy the post text")
    print("   3. Paste it below (Ctrl+V, then Enter twice when done)\n")
    
    print("Paste post content (empty line to finish):")
    lines = []
    while True:
        try:
            line = input()
            if line.strip() == "" and len(lines) > 0:
                break
            lines.append(line)
        except EOFError:
            break
    
    content = "\n".join(lines).strip()
    return content

def generate_comment(post_content):
    """Generate AI comment."""
    print("\n🤖 Generating AI comment...")
    
    prompt = f"""Write a thoughtful LinkedIn comment (2-3 sentences) based on this post:

POST CONTENT:
{post_content[:500]}

GUIDELINES:
- Reference specific points from the post
- Add your insight
- Ask a relevant follow-up question
- Professional, friendly tone
- English only, no emojis

Comment:"""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        comment = response.text.strip()
        print(f"    ✅ AI comment generated!")
        return comment
    except Exception as e:
        print(f"    ❌ AI error: {e}")
        return "Great post! Thanks for sharing these insights."

def main():
    print("="*70)
    print("   🤖 LINKEDIN COMMENT HELPER (Manual Mode)")
    print("="*70)
    print("\n💡 This tool generates AI comments for you to paste manually")
    print("   No automation - LinkedIn won't detect anything!\n")
    
    # Get post content
    post_content = read_post_manual()
    
    if not post_content:
        print("\n❌ No content provided")
        return
    
    print(f"\n📝 Post length: {len(post_content)} chars")
    
    # Generate comment
    comment = generate_comment(post_content)
    
    # Display
    print("\n" + "="*70)
    print("💬 GENERATED COMMENT (Copy this):")
    print("="*70)
    print(comment)
    print("="*70)
    
    # Instructions
    print("\n📋 NEXT STEPS:")
    print("   1. Copy the comment above (Ctrl+C)")
    print("   2. Go to the LinkedIn post in your browser")
    print("   3. Click 'Comment'")
    print("   4. Paste the comment (Ctrl+V)")
    print("   5. Click 'Post'")
    print("\n✅ Done! Your comment is live.\n")
    
    # Save to file
    ts = time.strftime("%Y%m%d_%H%M%S")
    output_file = Path(f"scripts/comment_{ts}.txt")
    output_file.write_text(comment, encoding='utf-8')
    print(f"💾 Comment saved to: {output_file}\n")

if __name__ == '__main__':
    main()

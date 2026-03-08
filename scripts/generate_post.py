from pathlib import Path
from datetime import datetime

VAULT = Path("AI_Employee_Vault")
PENDING = VAULT / "Pending_Approval"
PENDING.mkdir(exist_ok=True)

# AI generated post about AI importance
post_content = """🤖 Why Artificial Intelligence is Changing Everything!

AI is no longer the future - it's TODAY's reality.

Here's why AI matters more than ever:

🧠 SMART DECISIONS - AI analyzes millions of data points in seconds that humans would take years to process

⚡ SPEED & EFFICIENCY - Tasks that took hours now take seconds. Our AI Employee handles emails, posts, and reports automatically!

💰 COST SAVINGS - Digital FTE costs $500-2000/month vs Human FTE $4000-8000/month. That's 85% savings!

🔄 24/7 AVAILABILITY - AI never sleeps, never takes holidays, works 168 hours/week vs human 40 hours

🎯 CONSISTENCY - 99% accuracy vs human 85-95% variability

The businesses that adopt AI today will lead tomorrow.

Are you ready for the AI revolution? 🚀

#ArtificialIntelligence #AI #Automation #FutureOfWork #DigitalTransformation #QwenCode"""

# Create approval file
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
filename = f"LINKEDIN_AI_Post_{timestamp}.md"

content = f"""---
type: approval_request
action: linkedin_post
created: {datetime.now().isoformat()}
status: pending
---

## Post Content

{post_content}

---

## ✅ APPROVE KARNE KE LIYE:
Run karo: python scripts\\approve_post.py {filename}

## ❌ REJECT KARNE KE LIYE:
Run karo: python scripts\\reject_post.py {filename}
"""

filepath = PENDING / filename
filepath.write_text(content, encoding='utf-8')

print("="*50)
print("✅ AI ne post draft kar di!")
print("="*50)
print(f"📄 File: {filename}")
print()
print("POST CONTENT:")
print("-"*40)
print(post_content[:200] + "...")
print("-"*40)
print()
print("AB AAPKE PAAS 2 OPTIONS HAIN:")
print()
print(f"✅ APPROVE: python scripts\\approve_post.py {filename}")
print(f"❌ REJECT:  python scripts\\reject_post.py {filename}")
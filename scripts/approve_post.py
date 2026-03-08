import sys, shutil
from pathlib import Path
from datetime import datetime

VAULT = Path("AI_Employee_Vault")
PENDING = VAULT / "Pending_Approval"
APPROVED = VAULT / "Approved"
LOGS = VAULT / "Logs"
APPROVED.mkdir(exist_ok=True)
LOGS.mkdir(exist_ok=True)

if len(sys.argv) < 2:
    print("❌ File name do! Example: python scripts\\approve_post.py FILENAME.md")
    sys.exit(1)

filename = sys.argv[1]
source = PENDING / filename

if not source.exists():
    print(f"❌ File nahi mili: {source}")
    sys.exit(1)

# Move to Approved
shutil.move(str(source), str(APPROVED / filename))

# Log karo
log_file = LOGS / f"{datetime.now().strftime('%Y-%m-%d')}.txt"
with open(log_file, "a") as f:
    f.write(f"[{datetime.now().isoformat()}] APPROVED: {filename}\n")

print("="*50)
print("✅ POST APPROVED!")
print("="*50)
print(f"📄 {filename}")
print("🚀 Auto-poster chalao: python scripts\\linkedin_simple.py")
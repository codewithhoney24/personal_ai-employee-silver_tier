import sys, shutil
from pathlib import Path
from datetime import datetime

VAULT = Path("AI_Employee_Vault")
PENDING = VAULT / "Pending_Approval"
REJECTED = VAULT / "Rejected"
LOGS = VAULT / "Logs"
REJECTED.mkdir(exist_ok=True)
LOGS.mkdir(exist_ok=True)

if len(sys.argv) < 2:
    print("❌ File name do! Example: python scripts\\reject_post.py FILENAME.md")
    sys.exit(1)

filename = sys.argv[1]
source = PENDING / filename

if not source.exists():
    print(f"❌ File nahi mili: {source}")
    sys.exit(1)

# Move to Rejected
shutil.move(str(source), str(REJECTED / filename))

# Log karo
log_file = LOGS / f"{datetime.now().strftime('%Y-%m-%d')}.txt"
with open(log_file, "a") as f:
    f.write(f"[{datetime.now().isoformat()}] REJECTED: {filename}\n")

print("="*50)
print("❌ POST REJECTED!")
print("="*50)
print(f"📄 {filename} → Rejected/ folder mein gaya")
print("Post publish NAHI hogi.")
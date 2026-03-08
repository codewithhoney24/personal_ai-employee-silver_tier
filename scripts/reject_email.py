"""
reject_email.py - Reject Email (Do NOT Send)

Move email from Pending_Approval to Rejected folder.

Usage:
    python scripts\reject_email.py FILENAME.md
"""

import sys
import shutil
from pathlib import Path
from datetime import datetime

VAULT = Path("AI_Employee_Vault")
PENDING = VAULT / "Pending_Approval"
REJECTED = VAULT / "Rejected"
LOGS = VAULT / "Logs"

# Ensure folders exist
REJECTED.mkdir(exist_ok=True)
LOGS.mkdir(exist_ok=True)


def reject_email(filename: str):
    """Reject email by moving to Rejected folder."""
    source = PENDING / filename

    if not source.exists():
        print(f"❌ File not found: {source}")
        print(f"\nCheck Pending_Approval folder:")
        print(f"  dir AI_Employee_Vault\\Pending_Approval\\*.md")
        return False

    # Read and update status
    content = source.read_text(encoding='utf-8')
    content = content.replace('status: pending', 'status: rejected')
    content = content.replace('approval_status: pending', 'approval_status: rejected')
    
    # Write updated content
    source.write_text(content, encoding='utf-8')

    # Move to Rejected
    destination = REJECTED / filename
    shutil.move(str(source), str(destination))

    # Log rejection
    log_rejection(filename)

    print("=" * 60)
    print("❌ EMAIL REJECTED - NOT SENT")
    print("=" * 60)
    print(f"📄 File: {filename}")
    print(f"📍 Moved to: {destination}")
    print()
    print("✅ Email will NOT be sent")
    print()
    print("📋 Check rejected emails:")
    print(f"   dir AI_Employee_Vault\\Rejected\\*.md")
    print("=" * 60)

    return True


def log_rejection(filename: str):
    """Log rejection action."""
    log_file = LOGS / f"{datetime.now().strftime('%Y-%m-%d')}.json"

    # Load existing logs
    logs = []
    if log_file.exists():
        import json
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                logs = json.load(f)
        except:
            logs = []

    # Add rejection log
    logs.append({
        'timestamp': datetime.now().isoformat(),
        'action_type': 'email_rejection',
        'actor': 'human',
        'source': filename,
        'approval_status': 'rejected',
        'status': 'moved_to_rejected'
    })

    # Save logs
    with open(log_file, 'w', encoding='utf-8') as f:
        import json
        json.dump(logs, f, indent=2, ensure_ascii=False)

    print(f"📝 Logged to: {log_file}")


def main():
    if len(sys.argv) < 2:
        print("=" * 60)
        print("Email Rejection - Silver Tier")
        print("=" * 60)
        print()
        print("Usage:")
        print(f"  python scripts\\reject_email.py FILENAME.md")
        print()
        print("Pending files:")
        for f in PENDING.glob("*.md"):
            print(f"  - {f.name}")
        print()
        print("Or simply move the file to:")
        print(f"  {REJECTED.absolute()}")
        print("=" * 60)
        sys.exit(1)

    filename = sys.argv[1]
    success = reject_email(filename)
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()

"""
approve_email.py - Approve Email for Sending (Silver Tier)

Move email from Pending_Approval to Approved folder.

Usage:
    python scripts\approve_email.py FILENAME.md
"""

import sys
import shutil
from pathlib import Path
from datetime import datetime

VAULT = Path("AI_Employee_Vault")
PENDING = VAULT / "Pending_Approval"
APPROVED = VAULT / "Approved"
LOGS = VAULT / "Logs"

# Ensure folders exist
APPROVED.mkdir(exist_ok=True)
LOGS.mkdir(exist_ok=True)


def approve_email(filename: str):
    """Approve email by moving to Approved folder."""
    source = PENDING / filename

    if not source.exists():
        print(f"❌ File not found: {source}")
        print(f"\nCheck Pending_Approval folder:")
        print(f"  dir AI_Employee_Vault\\Pending_Approval\\*.md")
        return False

    # Read and update status
    content = source.read_text(encoding='utf-8')
    content = content.replace('status: pending', 'status: approved')
    content = content.replace('approval_status: pending', 'approval_status: approved')
    
    # Write updated content
    source.write_text(content, encoding='utf-8')

    # Move to Approved
    destination = APPROVED / filename
    shutil.move(str(source), str(destination))

    # Log approval
    log_approval(filename)

    print("=" * 60)
    print("✅ EMAIL APPROVED FOR SENDING!")
    print("=" * 60)
    print(f"📄 File: {filename}")
    print(f"📍 Moved to: {destination}")
    print()
    print("📧 Gmail Orchestrator will send the email automatically")
    print("   (Checks every 10 seconds)")
    print()
    print("📋 Check status:")
    print(f"   dir AI_Employee_Vault\\Done\\EMAIL_*.md")
    print("=" * 60)

    return True


def log_approval(filename: str):
    """Log approval action."""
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

    # Add approval log
    logs.append({
        'timestamp': datetime.now().isoformat(),
        'action_type': 'email_approval',
        'actor': 'human',
        'source': filename,
        'approval_status': 'approved',
        'status': 'moved_to_approved'
    })

    # Save logs
    with open(log_file, 'w', encoding='utf-8') as f:
        import json
        json.dump(logs, f, indent=2, ensure_ascii=False)

    print(f"📝 Logged to: {log_file}")


def main():
    if len(sys.argv) < 2:
        print("=" * 60)
        print("Email Approval - Silver Tier")
        print("=" * 60)
        print()
        print("Usage:")
        print(f"  python scripts\\approve_email.py FILENAME.md")
        print()
        print("Pending files:")
        for f in PENDING.glob("*.md"):
            print(f"  - {f.name}")
        print()
        print("Or simply move the file to:")
        print(f"  {APPROVED.absolute()}")
        print("=" * 60)
        sys.exit(1)

    filename = sys.argv[1]
    success = approve_email(filename)
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()

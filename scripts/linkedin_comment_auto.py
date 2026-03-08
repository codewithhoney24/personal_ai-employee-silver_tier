# linkedin_comment_auto.py
# Silver Tier LinkedIn Comment Watcher

import sys
import hashlib
from datetime import datetime
from pathlib import Path

VAULT = Path("AI_Employee_Vault")
NEEDS_ACTION = VAULT / "Needs_Action" / "LinkedIn"

NEEDS_ACTION.mkdir(parents=True, exist_ok=True)


def create_comment_file(author, comment):

    raw = author + comment

    uid = hashlib.md5(raw.encode()).hexdigest()[:12]

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    filename = f"LI_COMMENT_{uid}_{timestamp}.md"

    filepath = NEEDS_ACTION / filename

    content = f"""---
type: linkedin_comment
status: pending
author: {author}
created: {datetime.now().isoformat()}
---

# LinkedIn Comment

**Author:** {author}

**Comment:**
{comment}

---

## Human Review

Options:

- [ ] Reply
- [ ] Ignore
- [ ] Save lead

Move file when processed:

Needs_Action → Done
"""

    filepath.write_text(content, encoding="utf-8")

    print(f"\n💬 Comment Saved: {filename}")


def main():

    if len(sys.argv) < 3:
        print("Usage:")
        print('python linkedin_comment_auto.py "author" "comment"')
        return

    author = sys.argv[1]
    comment = sys.argv[2]

    print("\n💬 LinkedIn Comment Detected")

    create_comment_file(author, comment)


if __name__ == "__main__":
    main()
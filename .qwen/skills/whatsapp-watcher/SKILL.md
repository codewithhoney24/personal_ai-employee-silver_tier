---
name: whatsapp-watcher
description: |
  Monitor WhatsApp Web for new messages with keyword detection.
  Uses Playwright browser automation to detect urgent messages containing
  keywords like "urgent", "invoice", "payment", "asap". Creates action files
  in Obsidian vault for Qwen Code to process.
---

# WhatsApp Watcher Skill

Monitor WhatsApp Web and create action files for urgent messages automatically.

## Prerequisites

### 1. Install Playwright

```bash
# Install Playwright
pip install playwright

# Install browser binaries
playwright install chromium
```

### 2. Verify Installation

```bash
python -c "from playwright.sync_api import sync_playwright; print('Playwright OK')"
```

## Server Lifecycle

### Start WhatsApp Watcher

```bash
# Basic usage
python scripts/whatsapp_watcher.py AI_Employee_Vault

# With custom keywords
python scripts/whatsapp_watcher.py AI_Employee_Vault "urgent,payment,invoice,help"

# With custom check interval (30 seconds)
python scripts/whatsapp_watcher.py AI_Employee_Vault "" 30
```

### Stop WhatsApp Watcher

Press `Ctrl+C` in the terminal.

### Session Management

WhatsApp Watcher uses persistent browser context to maintain login session:

```bash
# Session stored in: scripts/whatsapp_session/
# Don't delete this folder unless you want to re-login
```

## Configuration

### Keywords to Monitor

Default keywords that trigger action file creation:

| Keyword | Use Case |
|---------|----------|
| `urgent` | Urgent requests |
| `asap` | Time-sensitive |
| `invoice` | Billing requests |
| `payment` | Payment inquiries |
| `help` | Support requests |

Customize in code or via command line:

```bash
# Custom keywords for sales
python scripts/whatsapp_watcher.py AI_Employee_Vault "buy,price,order,purchase"
```

### Check Interval

| Value | Use Case |
|-------|----------|
| 30 | High priority - fast response |
| 60 | Normal - recommended |
| 120 | Low priority - save resources |

## How It Works

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  WhatsApp Web   │────▶│  WhatsApp       │────▶│  Needs_Action/  │
│  (Browser)      │     │  Watcher        │     │  (Action Files) │
└─────────────────┘     └─────────────────┘     └─────────────────┘
         ▲                      │
         │                      │
    (Persistent Session)   (Keyword Filter)
```

1. Launches Chromium with persistent session
2. Navigates to WhatsApp Web
3. Scans for unread messages
4. Filters by keywords
5. Creates action files for matches
6. Marks messages as processed

## Action File Format

Each urgent message creates a file like:

```markdown
---
type: whatsapp
from: +1234567890
chat: John Doe
received: 2026-03-01T10:30:00Z
priority: high
status: pending
keywords: invoice, urgent
---

# WhatsApp Message Received

## Message Information
- **From**: +1234567890
- **Chat**: John Doe
- **Received**: 2026-03-01 10:30:00
- **Keywords Detected**: invoice, urgent

## Message Content
Hi, I need the invoice urgently. Please send it ASAP.

## Suggested Actions
- [ ] Read the message
- [ ] Prepare invoice
- [ ] Send via email or WhatsApp
- [ ] Mark as read in WhatsApp
- [ ] Move to /Done when complete

## Response Draft
*Write your WhatsApp response here*

---
*Created by WhatsAppWatcher*
```

## Usage with Orchestrator

```bash
# Terminal 1: Start orchestrator
python scripts/orchestrator.py AI_Employee_Vault

# Terminal 2: Start WhatsApp watcher
python scripts/whatsapp_watcher.py AI_Employee_Vault

# Terminal 3: (Optional) Start Gmail watcher
python scripts/gmail_watcher.py AI_Employee_Vault

# All channels monitored simultaneously!
```

## First-Time Setup

### Step 1: Run the Watcher

```bash
python scripts/whatsapp_watcher.py AI_Employee_Vault
```

### Step 2: Scan QR Code

A browser window will open showing WhatsApp Web QR code.

1. Open WhatsApp on your phone
2. Go to Settings > Linked Devices
3. Tap "Link a Device"
4. Scan the QR code

### Step 3: Session Saved

After successful login, session is saved to:
```
scripts/whatsapp_session/
```

Next runs will auto-login without QR code.

## Verification

Check if WhatsApp Watcher is working:

```bash
# 1. Check logs
type AI_Employee_Vault\Logs\watcher_20260301.log

# 2. Check for action files
dir AI_Employee_Vault\Needs_Action\WHATSAPP_*.md

# 3. Check dashboard
type AI_Employee_Vault\Dashboard.md
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| QR code not showing | Wait 10 seconds, page may be loading |
| Session expired | Delete `whatsapp_session/` and re-login |
| No messages detected | Send a test message with keyword "urgent" |
| Browser won't close | Run: `taskkill /F /IM chrome.exe` |
| Playwright import error | Run: `pip install playwright && playwright install` |

## Security Notes

- WhatsApp session contains authentication tokens
- Never commit `whatsapp_session/` to Git
- Add to `.gitignore`:
  ```
  scripts/whatsapp_session/
  ```
- Use WhatsApp Business account for automation
- Respect WhatsApp's Terms of Service

## Example Workflow

### Client Requests Invoice

1. Client sends WhatsApp: "Need invoice urgently"
2. WhatsApp Watcher detects keywords: "invoice", "urgently"
3. Creates `WHATSAPP_invoice_request_20260301_103000.md`
4. Orchestrator processes the file
5. Qwen Code drafts response + generates invoice
6. Moves to `/Pending_Approval/` for review
7. You approve → Response sent!

## Advanced: Headless Mode

Run without browser UI (for servers):

```python
# In whatsapp_watcher.py, change:
browser = p.chromium.launch_persistent_context(
    self.session_path, 
    headless=True  # No browser window
)
```

## Performance Tips

- Keep check interval at 60s for balance
- Use specific keywords to reduce false positives
- Run on separate terminal from other watchers
- Close browser when not in use to save RAM

## Next Steps

After setting up WhatsApp Watcher:

1. ✅ Test with a real WhatsApp message
2. ✅ Verify action files are created
3. ✅ Check keyword detection works
4. ➡️ Set up Email MCP Server (send replies)
5. ➡️ Configure LinkedIn Auto-Poster

---

*WhatsApp Watcher v1.0 - Silver Tier Skill*
*Note: This skill uses the existing browsing-with-playwright skill for browser automation*

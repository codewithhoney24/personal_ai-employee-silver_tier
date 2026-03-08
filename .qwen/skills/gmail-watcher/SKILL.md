---
name: gmail-watcher
description: |
  Monitor Gmail for new unread messages and create action files in Obsidian vault.
  Automatically detects emails and creates markdown files for Qwen Code to process.
  Use when you need real-time email monitoring for your AI Employee.
---

# Gmail Watcher Skill

Monitor Gmail and create action files for new emails automatically.

## Prerequisites

### 1. Install Python Dependencies

```bash
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

### 2. Set Up Google Cloud Project

1. Go to https://console.cloud.google.com/
2. Create a new project (e.g., "AI Employee")
3. Enable Gmail API:
   - Go to "APIs & Services" > "Library"
   - Search for "Gmail API"
   - Click "Enable"

### 3. Create OAuth Credentials

1. Go to "APIs & Services" > "Credentials"
2. Click "Create Credentials" > "OAuth client ID"
3. Application type: **Other**
4. Download the JSON file
5. Save as `credentials.json` in `scripts/` folder

### 4. First-Time Authorization

```bash
# Run once to authorize
python scripts/gmail_watcher.py AI_Employee_Vault

# This will open a browser window
# Sign in with your Google account
# Grant permissions
# token.json will be created automatically
```

## Server Lifecycle

### Start Gmail Watcher

```bash
# Using Python directly
python scripts/gmail_watcher.py AI_Employee_Vault

# With custom check interval (60 seconds instead of 120)
python scripts/gmail_watcher.py AI_Employee_Vault 60

# With custom credentials path
python scripts/gmail_watcher.py AI_Employee_Vault path/to/credentials.json
```

### Stop Gmail Watcher

Press `Ctrl+C` in the terminal where it's running.

### Run in Background (Windows)

```bash
# Using start (opens new window)
start python scripts/gmail_watcher.py AI_Employee_Vault

# Using PowerShell Start-Process
Start-Process python -ArgumentList "scripts/gmail_watcher.py AI_Employee_Vault"
```

## Configuration

### Environment Variables (Optional)

Create `.env` file in project root:

```bash
# Gmail Watcher Configuration
GMAIL_CHECK_INTERVAL=120
GMAIL_CREDENTIALS_PATH=scripts/credentials.json
VAULT_PATH=AI_Employee_Vault
```

### Check Interval

| Value | Use Case |
|-------|----------|
| 60 | High priority - urgent emails |
| 120 | Normal - recommended default |
| 300 | Low priority - save API calls |

## How It Works

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Gmail API     │────▶│  Gmail Watcher  │────▶│  Needs_Action/  │
│   (Unread)      │     │  (Python)       │     │  (Action Files) │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

1. Watcher polls Gmail API every N seconds
2. Finds unread messages
3. Creates markdown action file in `/Needs_Action/`
4. Orchestrator picks up and processes
5. Dashboard updates automatically

## Action File Format

Each email creates a file like:

```markdown
---
type: email
from: client@example.com
subject: Invoice Request
received: 2026-03-01T10:30:00Z
message_id: 18e4c5b2a9f12345
priority: medium
status: pending
---

# Email Received

## Header Information
- **From**: client@example.com
- **Subject**: Invoice Request
- **Received**: 2026-03-01 10:30:00

## Email Content
Hi, could you send me the invoice for January?

## Suggested Actions
- [ ] Read and understand the email
- [ ] Draft a response if needed
- [ ] Take any required action
- [ ] Move to /Done when complete
```

## Usage with Orchestrator

```bash
# Terminal 1: Start orchestrator
python scripts/orchestrator.py AI_Employee_Vault

# Terminal 2: Start Gmail watcher
python scripts/gmail_watcher.py AI_Employee_Vault

# New emails will be automatically processed!
```

## Verification

Check if Gmail Watcher is working:

```bash
# 1. Check logs
type AI_Employee_Vault\Logs\watcher_20260301.log

# 2. Check for action files
dir AI_Employee_Vault\Needs_Action\EMAIL_*.md

# 3. Check dashboard
type AI_Employee_Vault\Dashboard.md
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `credentials.json not found` | Download from Google Cloud Console |
| `Token expired` | Delete `token.json` and re-authorize |
| `No emails detected` | Check if emails are marked as unread in Gmail |
| `API quota exceeded` | Increase check interval to 300 seconds |
| `ImportError: google` | Run: `pip install google-api-python-client` |

## Security Notes

- Never commit `credentials.json` or `token.json` to Git
- Add to `.gitignore`:
  ```
  scripts/credentials.json
  scripts/token.json
  ```
- Use a dedicated Google account for automation
- Review granted permissions regularly

## Example Workflow

### Receive Invoice Request

1. Client sends email: "Please send invoice"
2. Gmail Watcher detects unread email
3. Creates `EMAIL_Invoice_Request_20260301_103000.md`
4. Orchestrator processes the file
5. Qwen Code drafts response
6. Moves to `/Pending_Approval/` for your review
7. You approve → Email sent!

## API Reference

### GmailWatcher Class

```python
watcher = GmailWatcher(
    vault_path='AI_Employee_Vault',
    credentials_path='scripts/credentials.json',
    check_interval=120
)
watcher.run()
```

### Methods

- `check_for_updates()` - Returns list of new messages
- `create_action_file(message)` - Creates markdown file
- `run()` - Main loop (blocking)

## Next Steps

After setting up Gmail Watcher:

1. ✅ Test with a real email
2. ✅ Verify action files are created
3. ✅ Check orchestrator processes them
4. ➡️ Set up WhatsApp Watcher (next skill)
5. ➡️ Configure Email MCP Server (send replies)

---

*Gmail Watcher v1.0 - Silver Tier Skill*

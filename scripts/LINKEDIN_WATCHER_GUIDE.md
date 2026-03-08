# LinkedIn Notification Watcher - Silver Tier Skill

Monitor LinkedIn notifications and create action files in Obsidian vault for Qwen Code to process.

## Overview

This watcher follows the same pattern as `gmail-watcher`:
- Polls LinkedIn every N seconds
- Detects new notifications (comments, reactions, connections)
- Creates markdown action files in `/Needs_Action/`
- Qwen Code processes these files and generates AI responses
- Human-in-the-loop approval before posting

## Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   LinkedIn      │────▶│  LinkedIn       │────▶│  Needs_Action/  │
│   Notifications │     │  Watcher        │     │  (Action Files) │
└─────────────────┘     └─────────────────┘     └─────────────────┘
                                                      │
                                                      ▼
                                              ┌─────────────────┐
                                              │   Qwen Code     │
                                              │   (Processing)  │
                                              └─────────────────┘
```

## Prerequisites

### 1. Install Python Dependencies

```bash
pip install playwright google-genai python-dotenv
playwright install chromium
```

### 2. Setup Obsidian Vault

```bash
# Create vault structure
mkdir -p AI_Employee_Vault/Needs_Action/LinkedIn_Notifications
mkdir -p AI_Employee_Vault/Done/LinkedIn
mkdir -p AI_Employee_Vault/Logs
```

## Usage

### Start LinkedIn Watcher

```bash
# Default: Check every 120 seconds
python scripts/linkedin_watcher.py

# Custom interval (e.g., 60 seconds)
python scripts/linkedin_watcher.py 60

# Long interval (e.g., 300 seconds)
python scripts/linkedin_watcher.py 300
```

### Run in Background (Windows)

```bash
# Using start (opens new window)
start python scripts/linkedin_watcher.py

# Using PowerShell
Start-Process python -ArgumentList "scripts/linkedin_watcher.py"
```

### Stop Watcher

Press `Ctrl+C` in the terminal where it's running.

## Configuration

### Check Interval

| Value | Use Case |
|-------|----------|
| 60 | High priority - active engagement |
| 120 | Normal - recommended default |
| 300 | Low priority - save API calls |

### Environment Variables

Create `.env` file in project root:

```bash
# LinkedIn Watcher Configuration
LINKEDIN_CHECK_INTERVAL=120
VAULT_PATH=AI_Employee_Vault

# AI Configuration
GOOGLE_API_KEY=your_api_key_here
```

## How It Works

### 1. Browser Launch

- Opens Chrome with persistent session
- Uses saved LinkedIn login
- No need to login every time

### 2. Notification Check

- Navigates to `/notifications/`
- Extracts notification cards
- Filters for comments and reactions

### 3. Action File Creation

For each new notification, creates a file like:

```markdown
---
type: linkedin_comment
notification_id: abc123
post_url: https://www.linkedin.com/feed/update/...
received: 2026-03-05T18:30:00
status: pending
priority: normal
---

# LinkedIn Comment Notification

## Notification Details
Nousheen Atif commented on your post.
"Great insights on AI automation!"

---
## AI Response (Pending Approval)
*Response will be generated after approval*

---
## Actions
- [ ] Review notification
- [ ] Generate AI response
- [ ] Approve and post response
- [ ] Move to /Done when complete
```

### 4. Qwen Code Processing

Qwen Code (via orchestrator) picks up these files and:
- Reads the notification details
- Generates AI response using Gemini
- Creates approval file in `/Pending_Approval/`
- Waits for human approval

### 5. Approval & Posting

- User reviews AI response
- Approves or rejects
- If approved: Posts to LinkedIn
- Moves to `/Done/`

## File Structure

```
AI_Employee_Vault/
├── Needs_Action/
│   └── LinkedIn_Notifications/
│       ├── LI_COMMENT_abc123_20260305_183000.md
│       └── LI_REACTION_def456_20260305_183500.md
├── Pending_Approval/
│   └── LinkedIn/
│       └── (files awaiting approval)
├── Done/
│   └── LinkedIn/
│       └── (completed notifications)
└── Logs/
    └── linkedin_watcher_2026-03-05.log
```

## Logs

Logs are saved to:
```
AI_Employee_Vault/Logs/linkedin_watcher_YYYY-MM-DD.log
```

Example log output:
```
[2026-03-05 18:30:00] ======================================================================
[2026-03-05 18:30:00]    LINKEDIN NOTIFICATION WATCHER
[2026-03-05 18:30:00]    Check interval: 120 seconds
[2026-03-05 18:30:00] ======================================================================
[2026-03-05 18:30:00] 
[2026-03-05 18:30:00] 🔔 Checking LinkedIn notifications...
[2026-03-05 18:30:05]     📝 Login check...
[2026-03-05 18:30:06]     ✅ Already logged in!
[2026-03-05 18:30:10]     Found 10 notifications (div.nt-card-list__item)
[2026-03-05 18:30:11]     New notifications: 2
[2026-03-05 18:30:11]     📄 Created: LI_COMMENT_abc123_20260305_183011.md
[2026-03-05 18:30:11]     📄 Created: LI_REACTION_def456_20260305_183011.md
[2026-03-05 18:30:11] 
[2026-03-05 18:30:11] ✅ 2 new notification(s) saved to Needs_Action/
```

## Integration with Orchestrator

Run alongside orchestrator for automatic processing:

```bash
# Terminal 1: Start orchestrator
python scripts/orchestrator.py AI_Employee_Vault

# Terminal 2: Start LinkedIn watcher
python scripts/linkedin_watcher.py 120
```

New notifications will be automatically:
1. Detected by watcher
2. Processed by orchestrator
3. AI response generated
4. Ready for your approval

## Verification

Check if watcher is working:

```bash
# 1. Check logs
type AI_Employee_Vault\Logs\linkedin_watcher_2026-03-05.log

# 2. Check for action files
dir AI_Employee_Vault\Needs_Action\LinkedIn_Notifications\LI_*.md

# 3. Check dashboard
type AI_Employee_Vault\Dashboard.md
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `No notifications found` | Check if you have unread notifications on LinkedIn |
| `Login timeout` | Manually login in the browser window |
| `ModuleNotFoundError: playwright` | Run: `pip install playwright && playwright install chromium` |
| `API quota exceeded` | Increase check interval to 300 seconds |
| `Browser won't open` | Close all Chrome windows and try again |

## Security Notes

- Never commit session data to Git
- Add to `.gitignore`:
  ```
  scripts/linkedin_session/
  ```
- Use separate LinkedIn account for automation if possible
- Review posted responses before approving

## Notification Types

The watcher detects:

| Type | Description | Action |
|------|-------------|--------|
| `comment` | Someone commented on your post | Generate reply |
| `reaction` | Someone liked/reacted to your post | Optional thank you |
| `connection` | New connection request | Optional welcome message |
| `mention` | Someone mentioned you | Review and respond |

## Example Workflow

### Receive Comment on Post

1. **Notification arrives**
   - "Nousheen Atif commented on your post"

2. **Watcher detects it**
   - Creates `LI_COMMENT_abc123_20260305_183000.md`
   - Saves to `/Needs_Action/LinkedIn_Notifications/`

3. **Orchestrator processes**
   - Reads notification file
   - Generates AI reply: "Thank you Nousheen! Glad you found it valuable."
   - Creates approval file

4. **You approve**
   - Review AI response
   - Click approve
   - Response posted to LinkedIn

5. **File moved to Done**
   - Notification archived
   - Dashboard updated

## Next Steps

After setting up LinkedIn Watcher:

1. ✅ Test with a real notification
2. ✅ Verify action files are created
3. ✅ Check orchestrator processes them
4. ➡️ Set up LinkedIn Auto-Commenter (comment on others' posts)
5. ➡️ Configure LinkedIn Auto-Poster (publish your own posts)

---

*LinkedIn Notification Watcher v1.0 - Silver Tier Skill*

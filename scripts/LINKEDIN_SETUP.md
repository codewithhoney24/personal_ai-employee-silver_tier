# LinkedIn Notification System - Complete Setup

Watcher + Orchestrator pattern from Employee.md

## Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   LinkedIn      │────▶│   Watcher       │────▶│  Needs_Action/  │
│   Notifications │     │  (Every 2 min)  │     │  (Action Files) │
└─────────────────┘     └─────────────────┘     └────────┬────────┘
                                                         │
                                                         ▼
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Posted        │◀────│   Approval      │◀────│  Orchestrator   │
│   to LinkedIn   │     │   (You)         │     │  (Every 30s)    │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

## Setup

### 1. Install Dependencies

```bash
pip install playwright google-genai python-dotenv
playwright install chromium
```

### 2. Setup .env

```bash
GOOGLE_API_KEY=your_api_key_here
```

### 3. Create Vault Structure

```bash
mkdir -p AI_Employee_Vault/Needs_Action/LinkedIn_Notifications
mkdir -p AI_Employee_Vault/Pending_Approval/LinkedIn
mkdir -p AI_Employee_Vault/Done/LinkedIn
mkdir -p AI_Employee_Vault/Logs
```

## Usage

### Terminal 1: Start Watcher

```bash
# Check every 120 seconds (default)
python scripts/linkedin_watcher.py

# Custom interval (e.g., 60 seconds)
python scripts/linkedin_watcher.py 60
```

### Terminal 2: Start Orchestrator

```bash
# Process every 30 seconds (default)
python scripts/linkedin_orchestrator.py

# Custom interval (e.g., 60 seconds)
python scripts/linkedin_orchestrator.py 60
```

### Run in Background (Windows)

```bash
# Terminal 1 - Watcher
start python scripts/linkedin_watcher.py 120

# Terminal 2 - Orchestrator
start python scripts/linkedin_orchestrator.py 30
```

## How It Works

### Step 1: Watcher Detects Notification

- Checks LinkedIn every 2 minutes
- Extracts new notifications
- Creates action file in `Needs_Action/`

Example file:
```markdown
---
type: linkedin_comment
notification_id: abc123
post_url: https://www.linkedin.com/posts/...
received: 2026-03-06T19:30:00
status: pending
---

# LinkedIn Comment Notification

## Notification Details
Nousheen Atif commented on your post

---
## AI Response
*Orchestrator will generate response*
```

### Step 2: Orchestrator Processes

- Checks `Needs_Action/` every 30 seconds
- Reads notification details
- Generates AI response based on content
- Moves file to `Pending_Approval/`

Updated file:
```markdown
---
type: linkedin_comment
status: pending_approval
---

## AI Generated Response:

> Thank you Nousheen! Glad you found the insights on AI automation valuable. 
> What part are you planning to implement first?

**Ready for approval**
```

### Step 3: You Approve

1. Open file in Obsidian
2. Review AI response
3. Copy response
4. Go to LinkedIn post
5. Paste as comment
6. Move file to `/Done/`

## File Flow

```
Needs_Action/LinkedIn_Notifications/
  ↓ (Orchestrator processes)
Pending_Approval/LinkedIn/
  ↓ (You approve and post)
Done/LinkedIn/
```

## Logs

Check logs in:
```
AI_Employee_Vault/Logs/
  - linkedin_watcher_2026-03-06.log
  - linkedin_orchestrator_2026-03-06.log
```

## Verification

### Check Watcher is Running

```bash
# Check logs
type AI_Employee_Vault\Logs\linkedin_watcher_*.log

# Check for new files
dir AI_Employee_Vault\Needs_Action\LinkedIn_Notifications\
```

### Check Orchestrator is Running

```bash
# Check logs
type AI_Employee_Vault\Logs\linkedin_orchestrator_*.log

# Check pending files
dir AI_Employee_Vault\Pending_Approval\LinkedIn\
```

## Troubleshooting

### Watcher Issues

| Issue | Solution |
|-------|----------|
| No notifications found | Check if logged in when browser opens |
| Login timeout | Manually login in the browser window |
| Chrome not opening | Close all Chrome windows and retry |

### Orchestrator Issues

| Issue | Solution |
|-------|----------|
| AI error | Check GOOGLE_API_KEY in .env |
| Files not processing | Check if files are in correct folder |
| Quota exceeded | Wait 24 hours or use different API key |

## Configuration

### Watcher Interval

| Value | Use Case |
|-------|----------|
| 60s | High priority - active engagement |
| 120s | Normal - recommended |
| 300s | Low priority - save API calls |

### Orchestrator Interval

| Value | Use Case |
|-------|----------|
| 30s | Fast processing - recommended |
| 60s | Normal |
| 120s | Save API calls |

## Example Workflow

### 1. Notification Arrives

"Nousheen Atif commented: Great breakdown of AI automation!"

### 2. Watcher Creates File

`Needs_Action/LinkedIn_Notifications/LI_COMMENT_abc123_20260306_193000.md`

### 3. Orchestrator Processes

- Reads notification
- Generates: "Thank you! Glad the AI automation breakdown helped. What's your first automation priority?"
- Moves to `Pending_Approval/`

### 4. You Approve

- Open Obsidian
- Copy AI response
- Paste on LinkedIn
- Move file to `Done/`

## Security Notes

- Never commit `.env` file
- Add to `.gitignore`:
  ```
  .env
  scripts/linkedin_session/
  scripts/linkedin_processed.json
  ```
- Use separate LinkedIn account for automation if possible

## Next Steps

After setup:

1. ✅ Start Watcher in Terminal 1
2. ✅ Start Orchestrator in Terminal 2
3. ✅ Wait for notifications
4. ✅ Review and approve AI responses
5. ➡️ Check logs regularly
6. ➡️ Move completed files to Done

---

*LinkedIn Notification System v1.0 - Silver Tier*

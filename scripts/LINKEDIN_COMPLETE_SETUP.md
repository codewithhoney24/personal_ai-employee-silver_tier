# LinkedIn Notification System - Employee.md Compliant

Complete Watcher + Orchestrator + HITL implementation following the exact pattern from Employee.md

## Architecture (from Employee.md)

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Perception    │     │   Reasoning     │     │    Action       │
│   (Watchers)    │────▶│   (Qwen Code)   │────▶│   (HITL)        │
│   LinkedIn      │     │   Orchestrator  │     │   You Approve   │
└─────────────────┘     └─────────────────┘     └─────────────────┘
                               │
                               ▼
                        ┌─────────────────┐
                        │   Memory/GUI    │
                        │   (Obsidian)    │
                        │ - Dashboard.md  │
                        │ - Logs/         │
                        └─────────────────┘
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

### Terminal 1: Start Watcher (Perception Layer)

```bash
# Check every 120 seconds (default)
python scripts/linkedin_watcher.py

# Custom interval
python scripts/linkedin_watcher.py 60
```

### Terminal 2: Start Orchestrator (Reasoning Layer)

```bash
# Process every 30 seconds (default)
python scripts/linkedin_orchestrator.py

# Custom interval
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

### Step 1: Watcher Detects (Perception)

Watcher polls LinkedIn every 2 minutes:

```python
# linkedin_watcher.py
def check_notifications():
    # 1. Go to LinkedIn
    # 2. Extract notifications
    # 3. Create action files in Needs_Action/
```

Creates file like:

```markdown
---
type: linkedin_comment
notification_id: abc123
post_url: https://www.linkedin.com/posts/...
received: 2026-03-06T20:00:00
status: pending
---

# LinkedIn Comment Notification

## Notification Details
Nousheen Atif commented on your post

---
## Suggested Actions
- [ ] Read and understand
- [ ] Generate AI response
- [ ] Approve and post
- [ ] Move to /Done
```

### Step 2: Orchestrator Processes (Reasoning)

Orchestrator checks Needs_Action/ every 30 seconds:

```python
# linkedin_orchestrator.py
def process_file(fp):
    # 1. Read notification
    # 2. Generate AI response
    # 3. Move to Pending_Approval/
```

Updates file to:

```markdown
---
status: pending_approval
---

## AI Generated Response

> Thank you Nousheen! Glad you found the insights on AI automation valuable. 
> What's your first automation priority?

**Ready for human approval**

---
## Suggested Actions
- [ ] Review AI response
- [ ] Edit if needed
- [ ] Post to LinkedIn
- [ ] Move to /Done
```

### Step 3: Human Approval (HITL)

You review in Obsidian:

1. Open `Pending_Approval/LinkedIn/Pending_*.md`
2. Review AI response
3. Edit if needed
4. Copy response
5. Go to LinkedIn post
6. Paste as comment
7. Move file to `/Done/`

### Step 4: Completion

File moved to Done/ with completion timestamp:

```markdown
---
status: completed
---

## Completed
2026-03-06T20:15:00
```

## File Flow

```
Needs_Action/LinkedIn_Notifications/
  ↓ (Orchestrator detects)
Pending_Approval/LinkedIn/
  ↓ (You approve and post)
Done/LinkedIn/
```

## Logs

All actions logged to:
```
AI_Employee_Vault/Logs/
  - linkedin_watcher_2026-03-06.log
  - linkedin_orchestrator_2026-03-06.log
```

Example log:
```
[2026-03-06 20:00:00] 🔔 Checking LinkedIn notifications...
[2026-03-06 20:00:05]     Found 10 notifications
[2026-03-06 20:00:06]     📄 Created action file: LI_COMMENT_abc123_20260306_200006.md
[2026-03-06 20:00:06]     New notifications: 1

[2026-03-06 20:00:30] 📬 Found 1 file(s) to process
[2026-03-06 20:00:30] 📄 Processing: LI_COMMENT_abc123_20260306_200006.md
[2026-03-06 20:00:31]     🤖 Generating AI response...
[2026-03-06 20:00:32]     ✅ Thank you Nousheen! Glad you found it valuable.
[2026-03-06 20:00:32]     📄 Moved to Pending_Approval: Pending_LI_COMMENT_abc123...
```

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

## Verification

### Check Watcher

```bash
# Check logs
type AI_Employee_Vault\Logs\linkedin_watcher_*.log

# Check for new files
dir AI_Employee_Vault\Needs_Action\LinkedIn_Notifications\
```

### Check Orchestrator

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
| No notifications | Check if logged in when browser opens |
| Login timeout | Manually login in browser window |
| Chrome not opening | Close all Chrome and retry |

### Orchestrator Issues

| Issue | Solution |
|-------|----------|
| AI error | Check GOOGLE_API_KEY in .env |
| Files not processing | Verify files in correct folder |
| Quota exceeded | Wait 24h or use different key |

## Security (from Employee.md)

### Credential Management

```bash
# .env - NEVER commit
GOOGLE_API_KEY=your_key_here
```

Add to `.gitignore`:
```
.env
scripts/linkedin_session/
scripts/linkedin_processed.json
AI_Employee_Vault/Logs/
```

### Audit Logging

All actions logged with:
- Timestamp
- Action type
- Target
- Result

### Human-in-the-Loop

**Critical:** All AI responses require human approval before posting:

1. AI generates response → `Pending_Approval/`
2. You review and edit
3. You manually post to LinkedIn
4. You move file to `Done/`

**Never auto-post without approval!**

## Example Workflow (from Employee.md)

### Scenario: Comment on Your Post

**1. Notification Arrives**

"Nousheen Atif commented: Great breakdown of AI automation!"

**2. Watcher Creates File**

`Needs_Action/LinkedIn_Notifications/LI_COMMENT_abc123_20260306_200000.md`

**3. Orchestrator Processes**

- Reads notification
- Generates: "Thank you! Glad the AI automation breakdown helped. What's your first automation target?"
- Moves to `Pending_Approval/`

**4. You Approve**

- Open in Obsidian
- Review AI response
- Copy
- Paste on LinkedIn
- Move to `Done/`

**5. Audit Trail**

All steps logged in `Logs/`

## Silver Tier Compliance

✅ **Watcher Pattern** - LinkedIn Notification Watcher  
✅ **Qwen Code Integration** - Orchestrator generates AI responses  
✅ **HITL Approval** - All responses require approval  
✅ **Obsidian Vault** - All files in proper structure  
✅ **Audit Logging** - Complete audit trail  
✅ **Agent Skills** - Modular, reusable code  

## Next Steps

1. ✅ Start Watcher
2. ✅ Start Orchestrator
3. ✅ Wait for notifications
4. ✅ Review and approve AI responses
5. ➡️ Check logs daily
6. ➡️ Move completed files to Done
7. ➡️ Weekly review of all actions

---

*LinkedIn Notification System v1.0 - Silver Tier Compliant*

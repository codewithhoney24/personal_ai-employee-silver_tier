# LinkedIn AI Employee - Complete Setup Guide

Silver Tier Implementation following Employee.md Architecture

## 📋 What You Get

**Single Script - 5 Modules:**
1. **Notifications Watcher** - Detects mentions, reactions, connections
2. **Comments Watcher** - Detects comments on your posts
3. **Post Publisher** - Publishes business posts to LinkedIn
4. **Approved Files Executor** - Auto-replies/posts approved content
5. **Scheduled Post Generator** - Creates Mon/Wed/Fri post drafts

**Plus Orchestrator** - Coordinates all modules every 3 minutes

## 🚀 Quick Start (5 Minutes)

### Step 1: Install Dependencies

```bash
pip install playwright google-genai python-dotenv schedule
playwright install chromium
```

### Step 2: Setup .env File

```bash
# Copy example
copy .env.example .env

# Edit .env with your details
notepad .env
```

**Fill in:**
```bash
GOOGLE_API_KEY=AIzaSyBRUUa7xBwXGJAbEl0APD9CRMSOV1sq6iU
LINKEDIN_EMAIL=your.email@example.com
LINKEDIN_PASSWORD=your_password
DRY_RUN=true  # Keep true for testing!
```

### Step 3: Run Script

```bash
python linkedin_ai_employee.py
```

**First Run:**
- Browser will open
- LinkedIn login page will appear
- Login manually (one time only)
- Session saved for future runs

## 📁 Vault Structure (Auto-Created)

```
AI_Employee_Vault/
├── Needs_Action/LinkedIn/       # New notifications/comments
├── Pending_Approval/LinkedIn/   # AI drafts awaiting approval
├── Approved/LinkedIn/           # Ready to post
├── Done/LinkedIn/               # Completed actions
└── Logs/                        # Activity logs
```

## 🔄 How It Works

### Every 3 Minutes (Automatic)

```
┌─────────────────────────────────────┐
│         ORCHESTRATOR LOOP           │
│                                     │
│  1. Check notifications             │
│  2. Check comments                  │
│  3. Execute approved files          │
│  4. Save state                      │
│                                     │
│  ⏳ Wait 3 minutes → Repeat         │
└─────────────────────────────────────┘
```

### Flow 1: Comment Detected

```
Someone comments on your post
           ↓
Script detects it (Module 2)
           ↓
Creates file in Needs_Action/
           ↓
AI generates reply draft
           ↓
Creates file in Pending_Approval/
           ↓
YOU review in Obsidian
           ↓
Move file to Approved/
           ↓
Script auto-posts reply ✅
```

### Flow 2: Scheduled Post

```
Monday 9:00 AM
     ↓
Script generates post draft (Module 5)
     ↓
Creates file in Pending_Approval/
     ↓
YOU review and edit (optional)
     ↓
Move to Approved/
     ↓
Script publishes to LinkedIn 📢
```

## 💡 Daily Routine (10 Minutes)

**Morning:**
1. Open Obsidian vault
2. Check `/Pending_Approval/LinkedIn/`
3. Review AI drafts (replies/posts)
4. Move files to `/Approved/LinkedIn/`
5. Script does the rest!

**Example:**
```
Pending_Approval/
    LI_REPLY_John_0900.md    → drag to →    Approved/
    LI_POST_Monday.md        → drag to →    Approved/
```

**File move = Approval** (no buttons, no forms)

## 🧪 DRY_RUN Mode

**Default: `DRY_RUN=true`**

- Script does everything EXCEPT actual posting
- Logs show: `[DRY RUN] Would post...`
- Perfect for testing
- No LinkedIn posts/replies sent

**When Ready: `DRY_RUN=false`**

- Live mode
- Actually posts to LinkedIn
- Only after testing!

## 📊 Module Details

### Module 1: Notifications Watcher

**Detects:**
- Mentions ("X mentioned you")
- Reactions ("X liked your post")
- Connections ("X wants to connect")
- Messages ("X sent you a message")

**Creates:** `Needs_Action/LI_NOTIF_{type}_{id}.md`

### Module 2: Comments Watcher

**Detects:**
- Comments on your posts
- Replies to your comments

**Creates:**
- `Needs_Action/LI_COMMENT_{id}.md` (notification)
- `Pending_Approval/LI_REPLY_{id}.md` (AI draft)

### Module 3: Post Publisher

**Publishes:**
- Approved replies
- Approved posts
- Scheduled content

**DRY_RUN:** Logs only, no actual post

### Module 4: Approved Files Executor

**Checks:** `/Approved/` folder every 3 minutes

**Actions:**
- Posts replies to comments
- Publishes scheduled posts
- Moves to `/Done/` after posting

### Module 5: Scheduled Post Generator

**Schedule:**
- Monday 9:00 AM
- Wednesday 9:00 AM
- Friday 9:00 AM

**Topics:**
- AI automation
- Business growth
- Digital transformation
- Productivity tips
- Industry insights

## 🔧 Configuration

### .env Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GOOGLE_API_KEY` | ✅ | - | Google AI API key |
| `LINKEDIN_EMAIL` | ✅ | - | LinkedIn email |
| `LINKEDIN_PASSWORD` | ✅ | - | LinkedIn password |
| `DRY_RUN` | ❌ | `true` | Test mode flag |

### Check Interval

Default: 180 seconds (3 minutes)

To change, edit script:
```python
time.sleep(180)  # Change to 300 for 5 minutes
```

## 📝 Example Files

### Notification File
```markdown
---
type: linkedin_comment
notification_id: abc123
post_url: https://linkedin.com/posts/...
received: 2026-03-07T09:00:00
status: pending
---

# LinkedIn Comment Notification

## Details
John Smith commented on your post

---
## Suggested Actions
- [ ] Review notification
- [ ] Generate AI response
- [ ] Approve and respond
- [ ] Move to /Done
```

### Approval File
```markdown
---
type: reply_approval
comment: John Smith commented...
created: 2026-03-07T09:00:00
status: pending_approval
---

# Reply Approval Required

## Original Comment
John Smith: "Great post! What's your pricing?"

---
## AI Generated Reply
Thank you John! Our pricing starts from $500/month. 
DM me for a custom quote!

---
## To Approve
Move this file to /Approved/ folder
```

## 🛠️ Troubleshooting

### Login Issues

**Problem:** Script asks for login every time

**Solution:**
```bash
# Close all Chrome windows
taskkill /F /IM chrome.exe

# Delete session folder
rmdir /s scripts\linkedin_session

# Run script again - login once
python linkedin_ai_employee.py
```

### API Errors

**Problem:** AI error in logs

**Solution:**
1. Check API key: https://aistudio.google.com/app/apikey
2. Verify .env file has correct key
3. Check quota (20 requests/day free)

### No Files Created

**Problem:** Needs_Action folder empty

**Solution:**
1. Check LinkedIn has notifications
2. Verify login credentials in .env
3. Check logs: `AI_Employee_Vault/Logs/`

### Posts Not Publishing

**Problem:** Files stuck in Approved/

**Solution:**
1. Check DRY_RUN=true (change to false)
2. Check logs for errors
3. Verify LinkedIn session active

## 📊 Logs

All activity logged to:
```
AI_Employee_Vault/Logs/linkedin_2026-03-07.log
```

**Example:**
```
[2026-03-07 09:00:00] 📬 Module 1: Checking notifications...
[2026-03-07 09:00:05]   ✅ Logged in
[2026-03-07 09:00:10]   New notifications: 2
[2026-03-07 09:00:10]   📄 Created: LI_COMMENT_abc123_20260307_090010.md
[2026-03-07 09:00:11]   📄 Approval file: LI_REPLY_20260307_090011.md
```

## ✅ Silver Tier Compliance

✅ **Watcher Pattern** - Modules 1 & 2  
✅ **Qwen Code Integration** - AI via Google Gemini  
✅ **HITL Approval** - All posts require approval  
✅ **Obsidian Vault** - File-based workflow  
✅ **Audit Logging** - Complete activity logs  
✅ **Scheduled Operations** - Module 5 (Mon/Wed/Fri)  
✅ **DRY_RUN Mode** - Safe testing  

## 🎯 Next Steps

1. ✅ Install dependencies
2. ✅ Setup .env file
3. ✅ Run with DRY_RUN=true
4. ✅ Test for 2-3 days
5. ✅ Review logs daily
6. ✅ Set DRY_RUN=false
7. ✅ Go live!

## 📚 Resources

- **Employee.md**: Full architecture blueprint
- **.env.example**: Template configuration
- **AI_Employee_Vault/**: Your Obsidian workspace

---

*LinkedIn AI Employee v1.0 - Silver Tier Complete*

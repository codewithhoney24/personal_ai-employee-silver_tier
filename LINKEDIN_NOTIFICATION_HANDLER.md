# LinkedIn Notification Handler — Silver Tier v1.0

## Overview

Comprehensive LinkedIn notification handler that detects **comments**, **reactions**, **messages**, and **connections**, generates AI replies, and posts responses with **human-in-the-loop approval**.

## Features

✅ **Comment Detection** — Detects when someone comments on your posts  
✅ **Reaction Detection** — Detects likes, loves, celebrates, etc.  
✅ **Message Detection** — Detects new LinkedIn messages  
✅ **Connection Detection** — Detects new connection requests  
✅ **AI Reply Generation** — Generates contextual replies using Gemini AI  
✅ **Threaded Replies** — Replies directly to user's comment (notification guaranteed!)  
✅ **HITL Approval** — Human approves before posting  
✅ **Auto-Skip** — Skips analytics/follower notifications  
✅ **Obsidian Vault** — All notifications saved as Markdown files  

## Silver Tier Compliance

| Requirement | Status | Implementation |
|-------------|--------|----------------|
| Watcher Pattern | ✅ | Monitors LinkedIn notifications every 5 min |
| Qwen Code Integration | ✅ | AI reasoning for reply generation |
| HITL Approval | ✅ | Files in `Needs_Action` → `Approved` → `Done` |
| Browser Automation | ✅ | Playwright for posting comments |
| Obsidian Vault | ✅ | Markdown files with frontmatter |

## Installation

### Prerequisites

```bash
# Install Python dependencies
pip install playwright google-generativeai python-dotenv

# Install Playwright browsers
playwright install chromium
```

### Environment Setup

Create `.env` file in project root:

```bash
# Google AI API Key (for Gemini)
GOOGLE_API_KEY=your_api_key_here

# Optional: Customize paths
VAULT_PATH=AI_Employee_Vault
```

## Usage

### Basic Usage

```bash
# Run once (check notifications + process pending)
python scripts/linkedin_notification_handler.py

# Watch mode (check every 5 minutes)
python scripts/linkedin_notification_handler.py --watch 300
```

### Workflow

1. **Fetch Notifications** — Script checks LinkedIn for new notifications
2. **Create Files** — Each notification saved to `Needs_Action/LinkedIn_Notifications/`
3. **Generate AI Reply** — Pre-generates reply based on notification type
4. **Human Review** — You review and approve/reject each notification
5. **Auto-Post** — Script posts reply to LinkedIn
6. **Move to Done** — File moved to `Done/LinkedIn/`

## Notification Types

### 1. Comments
**Trigger**: Someone comments on your post  
**Action**: Reply to their comment (threaded reply)  
**Example**:
```
Nousheen Atif commented on your post.
"Great insights on AI!"
```
**AI Reply**:
```
Thanks Nousheen! I'm glad you found these insights valuable. 
What aspect of AI implementation do you think is most challenging today?
```

### 2. Reactions
**Trigger**: Someone reacts (like, love, celebrate, etc.)  
**Action**: Thank them in comments  
**Example**:
```
John Smith liked your post.
```
**AI Reply**:
```
Thank you John! I appreciate you engaging with my content.
```

### 3. Messages
**Trigger**: Someone sends you a message  
**Action**: Generate reply suggestion  
**Example**:
```
Ali sent you a message.
"Hi, I'm interested in your services."
```
**AI Reply**:
```
Hi Ali! Thanks for reaching out. I'd be happy to discuss how we can help. 
When would be a good time for a quick call?
```

### 4. Connections
**Trigger**: Someone connects with you  
**Action**: Generate welcome message  
**Example**:
```
Sarah Ahmed connected with you.
```
**AI Reply**:
```
Great to connect Sarah! I see we're both interested in AI automation. 
Feel free to reach out if you'd like to collaborate!
```

### 5. Mentions
**Trigger**: Someone mentions you in a post/comment  
**Action**: Generate acknowledgment reply  
**Example**:
```
Usman Khan mentioned you in a comment.
```
**AI Reply**:
```
Thanks for the mention Usman! Happy to contribute to the discussion.
```

## File Structure

```
AI_Employee_Vault/
├── Needs_Action/
│   └── LinkedIn_Notifications/
│       ├── LI_COMMENT_abc123_20260305_160000.md
│       ├── LI_REACTION_def456_20260305_160100.md
│       └── LI_MESSAGE_ghi789_20260305_160200.md
├── Pending_Approval/
│   └── LinkedIn/
├── Approved/
│   └── LinkedIn/
├── Done/
│   └── LinkedIn/
│       └── Done_LI_COMMENT_abc123_...md
├── Rejected/
│   └── LinkedIn/
│       └── Rejected_LI_ANALYTICS_...md
└── Logs/
    └── 2026-03-05.json
```

## Example Notification File

```markdown
---
type: linkedin_comment
notification_id: abc123
received: 2026-03-05T16:00:00
post_url: https://www.linkedin.com/feed/update/urn:li:activity:7434386076611534848/
user_name: Nousheen Atif
status: pending
priority: normal
---

# LinkedIn Comment Notification

## Notification Details
Nousheen Atif commented on your post.
"Great insights on AI! This is exactly what businesses need."

---
## AI Response (Pending Approval)

Thanks Nousheen! I'm glad you found these insights valuable. 
What aspect of AI implementation do you think is most challenging today?

---
*Created: 2026-03-05T16:00:00*
```

## Approval Workflow

### Step 1: Review Notification

Script shows you:
- Notification type
- User name
- Post URL
- Notification details
- AI-generated reply

### Step 2: Make Decision

```
Decision (1=Approve+AutoPost / 2=Reject / 3=Skip):
```

- **1** — Approve and post reply automatically
- **2** — Reject (move to Rejected folder)
- **3** — Skip (keep in Needs_Action for later)

### Step 3: Auto-Post

If approved:
1. Browser opens
2. Navigates to post
3. Finds user's comment
4. Clicks "Reply" button
5. Types reply with @mention
6. Submits
7. **User gets notification!** ✅

### Step 4: File Moved

- **Success** → `Done/LinkedIn/`
- **Failed** → Stays in `Needs_Action/` (check debug screenshots)

## Debug Screenshots

Script automatically saves screenshots for debugging:

| File | Purpose |
|------|---------|
| `debug_post_loaded.png` | Post page loaded successfully |
| `debug_reply_success.png` | Threaded reply posted |
| `debug_reply_failed.png` | Threaded reply failed |
| `debug_comment_posted.png` | General comment posted |
| `debug_typing_fail.png` | Typing error occurred |

## Configuration

### Check Interval (Watch Mode)

```bash
# Check every 5 minutes
python scripts/linkedin_notification_handler.py --watch 300

# Check every 10 minutes
python scripts/linkedin_notification_handler.py --watch 600
```

### Auto-Skip Types

Edit `AUTO_SKIP_TYPES` in script to customize:

```python
AUTO_SKIP_TYPES = {'analytics', 'follower'}  # No reply needed
```

### AI Model

Change AI model in `generate_ai_reply()`:

```python
r = client.models.generate_content(
    model="gemini-2.5-flash",  # Change model here
    contents=prompt
)
```

## Troubleshooting

### Issue: Login Timeout

**Solution**: Delete session folder and re-login

```bash
rmdir /Q scripts\linkedin_session
python scripts/linkedin_notification_handler.py
```

### Issue: Comment Box Not Found

**Solution**: LinkedIn UI may have changed. Check `debug_comment_fail.png`

### Issue: AI Rate Limit (429 Error)

**Solution**: Wait ~40 seconds or use watch mode

```bash
python scripts/linkedin_notification_handler.py --watch 60
```

### Issue: No Notifications Found

**Solution**: Check if you're logged in to LinkedIn in browser

## Best Practices

### Posting Frequency

| Type | Frequency | Reason |
|------|-----------|--------|
| Comments | Every reply | Engage with audience |
| Reactions | 5-10/day | Thank engaged users |
| Messages | Within 24h | Professional courtesy |
| Connections | Within 48h | Network building |

### Reply Quality

- ✅ Personalize with @mention
- ✅ Ask follow-up questions
- ✅ Keep it professional
- ✅ Add value to conversation
- ❌ Don't spam
- ❌ Don't use generic replies

### Security

- ✅ Use session-based auth (no password in script)
- ✅ Never commit credentials to Git
- ✅ Review AI replies before posting
- ✅ Monitor rate limits
- ❌ Don't share session files

## Integration with Other Skills

### Works With:

- **browsing-with-playwright** — Browser automation
- **email-mcp-server** — Email notifications
- **hitl-approval-workflow** — Approval patterns
- **plan-generator** — Task planning

### Example: Full Workflow

```
1. Gmail Watcher detects important email
   ↓
2. Creates file in Needs_Action/Email/
   ↓
3. Qwen Code generates reply draft
   ↓
4. Human approves via HITL workflow
   ↓
5. Email MCP sends reply
   ↓
6. File moved to Done/Email/
```

## Metrics & Logging

All actions logged to `Logs/YYYY-MM-DD.json`:

```json
{
  "timestamp": "2026-03-05T16:00:00",
  "action": "notification_processed",
  "file": "LI_COMMENT_abc123_20260305_160000.md",
  "result": "success"
}
```

## Next Steps

After setting up:

1. ✅ Test with real LinkedIn notifications
2. ✅ Customize AI reply templates
3. ✅ Set up watch mode for auto-monitoring
4. ✅ Integrate with other watchers (Gmail, WhatsApp)
5. ➡️ Build dashboard for notification analytics

---

**Version**: v1.0  
**Tier**: Silver  
**Last Updated**: 2026-03-05  
**Status**: ✅ Production Ready

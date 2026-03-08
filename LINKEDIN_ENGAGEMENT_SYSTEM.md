# 🤖 Personal AI Employee - LinkedIn Engagement System

Complete LinkedIn automation for autonomous engagement, comment management, and relationship building.

## 📋 Overview

This system provides **two complementary LinkedIn automation tools**:

| Tool | Purpose | Use Case |
|------|---------|----------|
| **LinkedIn Notification Handler** | Reply to comments on YOUR posts | When someone comments on your post, AI generates and posts a reply |
| **LinkedIn Auto-Commenter** | Comment on OTHERS' posts | Find relevant posts by topic and engage with AI-generated comments |

## 🚀 Quick Start

### 1. Configure Topics (Auto-Commenter Only)

Edit `config/linkedin_topics.json`:

```json
{
  "topics": {
    "primary": [
      "AI automation",
      "business automation",
      "your topic here"
    ]
  }
}
```

### 2. Run the Scripts

#### Reply to Comments (Your Posts)
```bash
python scripts/linkedin_notification_handler.py
```

#### Comment on Others' Posts
```bash
python scripts/linkedin_auto_commenter.py
```

#### Or Use Batch Files
```bash
linkedin_auto_comment.bat    # Auto-commenter
```

## 📁 File Structure

```
Personal_AI_Employee/
├── scripts/
│   ├── linkedin_notification_handler.py    # Reply to comments
│   └── linkedin_auto_commenter.py          # Comment on posts
├── config/
│   └── linkedin_topics.json                # Topic configuration
├── AI_Employee_Vault/
│   ├── Needs_Action/
│   │   ├── LinkedIn_Notifications/         # Pending replies
│   │   └── LinkedIn_Comments/              # Pending comments
│   ├── Done/
│   │   ├── LinkedIn/                       # Posted replies
│   │   └── LinkedIn_Comments/              # Posted comments
│   └── Logs/                               # Activity logs
├── linkedin_auto_comment.bat               # Windows launcher
├── LINKEDIN_AUTO_COMMENT_GUIDE.md          # Full documentation
└── QUICK_START_LINKEDIN.md                 # Quick start guide
```

## 🎯 Features

### LinkedIn Notification Handler
✅ Detect comments on your posts
✅ Detect reactions (likes, loves, reposts)
✅ Detect new connections
✅ Generate AI-powered replies
✅ Read post content for contextual replies
✅ Threaded replies (commenter gets notification)
✅ Human-in-the-loop approval
✅ Rate limit retry logic
✅ Fallback replies if AI fails

### LinkedIn Auto-Commenter
✅ Search posts by keywords/topics
✅ Filter by engagement (likes, comments)
✅ Read existing comments before commenting
✅ Generate contextual AI comments
✅ Avoid duplicate comments
✅ Professional, non-promotional tone
✅ Human-in-the-loop approval
✅ Daily limit enforcement

## ⚙️ Configuration

### Topics Configuration (`config/linkedin_topics.json`)

```json
{
  "topics": {
    "primary": [
      "AI automation",
      "AI employees",
      "business automation",
      "workflow automation",
      "digital transformation"
    ],
    "secondary": [
      "productivity tools",
      "artificial intelligence",
      "process automation",
      "AI agents"
    ]
  },
  "post_filters": {
    "time_range_hours": 48,
    "min_likes": 5,
    "min_comments": 2,
    "max_comments_to_make": 10
  },
  "comment_style": {
    "type": "helpful_engaging",
    "length": "2-4 sentences",
    "include_question": true,
    "include_emoji": false,
    "tone": "professional_friendly"
  },
  "auto_approve": {
    "enabled": false,
    "daily_limit": 15,
    "require_human_review": true
  }
}
```

### Environment Variables (`.env`)

```bash
GOOGLE_API_KEY=your_gemini_api_key_here
```

## 📖 Usage Examples

### Scenario 1: Morning Engagement (15 min)

```bash
# 1. Check overnight notifications
python scripts/linkedin_notification_handler.py

# 2. Find new posts to comment on
python scripts/linkedin_auto_commenter.py --topics "AI,automation"

# 3. Approve all pending actions
# (Type 'a' when prompted)
```

### Scenario 2: All-Day Monitoring

```bash
# Run in watch mode (checks every 10 minutes)
python scripts/linkedin_auto_commenter.py --watch 600
```

### Scenario 3: Custom Topics

```bash
# One-time search with specific topics
python scripts/linkedin_auto_commenter.py --topics "startup,funding,venture capital"
```

## 🔍 How It Works

### Notification Handler Flow

```
1. Login to LinkedIn
2. Go to Notifications page
3. Extract notification cards
4. Detect type (comment, reaction, connection, etc.)
5. Read post content (for context)
6. Generate AI reply
7. Create approval file in Needs_Action/
8. User approves/rejects
9. Post reply (threaded comment)
10. Move to Done/
```

### Auto-Commenter Flow

```
1. Login to LinkedIn
2. Search posts by topic
3. Filter by engagement (likes, comments)
4. Read post content + existing comments
5. Generate contextual AI comment
6. Create approval file in Needs_Action/
7. User approves/rejects
8. Post comment
9. Save post ID (prevent duplicates)
10. Move to Done/
```

## 🛡️ Safety & Best Practices

### Daily Limits

| Account Type | Comments/Day | Replies/Day |
|--------------|--------------|-------------|
| Free LinkedIn | 10-15 | 20-25 |
| Sales Navigator | 25-30 | 40-50 |
| Recruiter | 20-25 | 30-40 |

### Comment Guidelines

✅ **DO:**
- Add value to the conversation
- Ask thoughtful follow-up questions
- Share relevant insights
- Be professional and friendly
- Review before posting (first week)

❌ **DON'T:**
- Be promotional or salesy
- Post generic "Great post!" comments
- Spam the same comment
- Comment on controversial topics
- Exceed daily limits

### Rate Limiting

- **Gemini API**: 20 requests/day (free tier)
- Script includes auto-retry with 25s delay
- Fallback comments if AI unavailable

## 📊 Monitoring & Logs

### Activity Logs

Location: `AI_Employee_Vault/Logs/YYYY-MM-DD.json`

Each entry includes:
```json
{
  "timestamp": "2026-03-05T10:30:00",
  "action": "comment_posted",
  "post_url": "https://linkedin.com/feed/update/...",
  "author": "John Doe",
  "comment": "Great insights on AI automation...",
  "result": "success"
}
```

### Vault Structure

```
AI_Employee_Vault/
├── Needs_Action/          # Pending approval
│   ├── LinkedIn_Notifications/
│   └── LinkedIn_Comments/
├── Done/                  # Completed actions
│   ├── LinkedIn/
│   └── LinkedIn_Comments/
├── Rejected/              # Skipped/rejected
│   └── LinkedIn/
└── Logs/                  # Activity logs
    └── YYYY-MM-DD.json
```

## 🔧 Troubleshooting

### Login Issues
- Browser opens automatically
- Login manually if prompted
- Session saved for next run
- Wait time: 60 seconds

### Comment Not Posting
- Verify you're logged in
- Check post URL is valid
- Ensure comment box accessible
- Check for LinkedIn rate limits

### AI Not Generating
- Check `GOOGLE_API_KEY` in `.env`
- Free tier: 20 requests/day
- Script uses fallback if AI fails
- Wait 25s between requests

### No Posts Found
- Try broader topics
- Check LinkedIn login
- Increase `time_range_hours` in config
- Verify search is working manually

## 📚 Documentation

| File | Purpose |
|------|---------|
| `LINKEDIN_AUTO_COMMENT_GUIDE.md` | Complete system documentation |
| `QUICK_START_LINKEDIN.md` | Quick start guide |
| `Employee.md` | Overall AI Employee architecture |
| `config/linkedin_topics.json` | Topic configuration |

## 🔗 Integration

### With Other Systems

This LinkedIn system integrates with:

- **Gmail Watcher**: Cross-reference email conversations
- **WhatsApp Watcher**: Coordinate messaging
- **Obsidian Vault**: Central knowledge base
- **Qwen Code**: AI reasoning engine
- **MCP Servers**: External actions

### Part of Larger System

This is one component of the **Personal AI Employee** system:

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Perception    │     │   Reasoning     │     │    Action       │
│   (Watchers)    │────▶│   (Qwen Code)   │────▶│   (MCP Servers) │
│ - Gmail         │     │ - File System   │     │ - Email         │
│ - WhatsApp      │     │ - Task Planning │     │ - Browser       │
│ - LinkedIn      │     │ - Ralph Loop    │     │ - Payments      │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

## 🎓 Learning Resources

- **Employee.md**: Full architecture blueprint
- **COMPLETE_INTEGRATION_GUIDE.md**: System integration
- **INSTALLATION_COMPLETE.md**: Setup guide
- **GMAIL_WATCHER_SETUP.md**: Gmail integration

## 📈 Next Steps

### Week 1: Foundation
- [ ] Configure topics
- [ ] Run both scripts daily
- [ ] Review all comments before posting
- [ ] Monitor engagement

### Week 2: Optimization
- [ ] Adjust topics based on results
- [ ] Enable auto-approve for trusted topics
- [ ] Increase daily limits gradually
- [ ] Track which comments get most engagement

### Week 3: Automation
- [ ] Set up scheduled runs (Task Scheduler/cron)
- [ ] Enable watch mode for continuous monitoring
- [ ] Integrate with other watchers
- [ ] Build engagement analytics

### Week 4: Scale
- [ ] Add more topics
- [ ] Increase daily comment limit
- [ ] A/B test comment styles
- [ ] Measure ROI (leads, connections, engagement)

## 🆘 Support

### Common Issues

See **Troubleshooting** section above.

### Documentation

- Full guide: `LINKEDIN_AUTO_COMMENT_GUIDE.md`
- Quick start: `QUICK_START_LINKEDIN.md`
- Architecture: `Employee.md`

### Community

- Wednesday Research Meetings: 10:00 PM PKT on Zoom
- YouTube: https://www.youtube.com/@panaversity

## 📄 License

Part of the Personal AI Employee Hackathon project.

---

**Version:** 1.0  
**Tier:** Silver  
**Status:** Production Ready  
**Last Updated:** March 5, 2026

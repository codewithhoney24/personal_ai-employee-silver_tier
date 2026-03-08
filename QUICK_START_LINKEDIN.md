# 🚀 Quick Start: LinkedIn Auto-Comment

## Step 1: Configure Your Topics

Open `config/linkedin_topics.json` and edit the topics:

```json
{
  "topics": {
    "primary": [
      "AI automation",        // Change to YOUR topics
      "business automation",
      "your keyword here"
    ]
  }
}
```

**Example Topics by Category:**

### Business & Tech
```json
"primary": [
  "digital transformation",
  "business automation",
  "AI in business",
  "startup technology",
  "SaaS solutions"
]
```

### Marketing & Growth
```json
"primary": [
  "digital marketing",
  "content marketing",
  "social media strategy",
  "growth hacking",
  "brand building"
]
```

### Leadership & Management
```json
"primary": [
  "leadership development",
  "team management",
  "workplace culture",
  "employee engagement",
  "remote work"
]
```

## Step 2: Run the Script

### Option A: Double-click Batch File
```
linkedin_auto_comment.bat
```

### Option B: Command Line
```bash
# Basic run
python scripts/linkedin_auto_commenter.py

# With custom topics
python scripts/linkedin_auto_commenter.py --topics "AI,business,automation"

# Watch mode (continuous monitoring)
python scripts/linkedin_auto_commenter.py --watch 600
```

## Step 3: Review & Approve

Script will:
1. 🔍 Search LinkedIn for posts on your topics
2. 📖 Read post content and existing comments
3. 🤖 Generate AI-powered comments
4. 📝 Create approval files

Then you choose:
```
Process which? (1-5, 'a'=all, 'q'=quit): 
```

- Type `1`, `2`, `3`... to approve specific comments
- Type `a` to approve all
- Type `q` to quit

## Step 4: Monitor Results

Check your vault:
```
AI_Employee_Vault/
├── Needs_Action/LinkedIn_Comments/    # Pending
├── Done/LinkedIn_Comments/            # Posted
└── Logs/                              # Activity
```

## Tips for Best Results

### ✅ DO:
- Start with 5-7 primary topics
- Review comments before posting (first few days)
- Add your personal touch to AI comments
- Comment on posts with 10+ likes (more visibility)
- Space out comments (don't post 10 in 1 minute)

### ❌ DON'T:
- Use too many topics (looks like spam)
- Post without reviewing
- Comment on controversial posts
- Exceed 15-20 comments/day (LinkedIn limit)

## Sample Workflow

### Morning (10 minutes)
```bash
# 1. Check overnight notifications
python scripts/linkedin_notification_handler.py

# 2. Find new posts to comment on
python scripts/linkedin_auto_commenter.py

# 3. Approve 5-7 comments
# (Type 'a' or select individually)
```

### Evening (5 minutes)
```bash
# Quick check for new notifications
python scripts/linkedin_notification_handler.py
```

## Troubleshooting

### "No posts found"
- Try broader topics (e.g., "AI" instead of "AI automation")
- Check if logged into LinkedIn
- Increase `time_range_hours` in config

### "Comment not posting"
- Manually login when browser opens
- Wait for page to fully load
- Check LinkedIn for rate limit messages

### "AI not generating"
- Check `GOOGLE_API_KEY` in `.env`
- Free tier has 20 requests/day limit
- Script uses fallback if AI fails

## Next Steps

1. **Week 1**: Run daily, review all comments
2. **Week 2**: Enable auto-approve for trusted topics
3. **Week 3**: Increase daily limit gradually
4. **Ongoing**: Monitor engagement and adjust topics

---

**Need Help?**
- See `LINKEDIN_AUTO_COMMENT_GUIDE.md` for full documentation
- Check logs in `AI_Employee_Vault/Logs/`
- Edit config in `config/linkedin_topics.json`

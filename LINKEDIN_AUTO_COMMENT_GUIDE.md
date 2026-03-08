# LinkedIn Auto-Comment System

## Overview
Automatically find relevant LinkedIn posts by topic and post engaging comments with AI-generated content.

## Features
✅ Search posts by keywords/topics
✅ Filter by engagement (likes, comments)
✅ Read existing comments before commenting
✅ AI-generated contextual comments
✅ Human-in-the-loop approval workflow
✅ Avoid duplicate comments
✅ Professional, non-promotional tone

## Setup

### 1. Configure Topics
Edit `config/linkedin_topics.json`:

```json
{
  "topics": {
    "primary": [
      "AI automation",
      "business automation",
      "your topic here"
    ],
    "secondary": [
      "productivity",
      "artificial intelligence"
    ]
  }
}
```

### 2. Run Auto-Commenter

```bash
# Basic run
python scripts/linkedin_auto_commenter.py

# Custom topics
python scripts/linkedin_auto_commenter.py --topics "AI,automation,business"

# Watch mode (check every 10 minutes)
python scripts/linkedin_auto_commenter.py --watch 600
```

## Workflow

1. **Search** → Finds posts matching your topics
2. **Filter** → Skips low-engagement posts
3. **Read** → Reads post content + existing comments
4. **Generate** → AI creates contextual comment
5. **Approve** → You review before posting
6. **Post** → Comment is posted with threaded reply

## Configuration Options

### Topics
- `primary`: Main keywords to search (highest priority)
- `secondary`: Backup keywords if primary doesn't find enough posts

### Post Filters
```json
{
  "time_range_hours": 48,    // Only recent posts
  "min_likes": 5,            // Minimum engagement
  "min_comments": 2,         // Skip posts with no discussion
  "max_comments_to_make": 10 // Limit per session
}
```

### Comment Style
```json
{
  "type": "helpful_engaging",  // helpful, engaging, supportive, educational
  "length": "2-4 sentences",
  "include_question": true,    // End with follow-up question
  "include_emoji": false,      // Professional tone
  "tone": "professional_friendly"
}
```

## File Structure

```
AI_Employee_Vault/
├── Needs_Action/LinkedIn_Comments/    # Pending approval
├── Done/LinkedIn_Comments/            # Posted comments
└── Logs/                              # Activity logs
```

## Approval Process

When you run the script:
1. It finds posts and generates comments
2. Creates `.md` files in `Needs_Action/LinkedIn_Comments/`
3. Shows you list of pending comments
4. You choose:
   - `1, 2, 3...` → Approve specific comment
   - `a` → Approve all
   - `q` → Quit without posting

## Best Practices

✅ **DO:**
- Add value to the conversation
- Ask thoughtful questions
- Share relevant insights
- Be professional and friendly

❌ **DON'T:**
- Be promotional or salesy
- Post generic "Great post!" comments
- Spam the same comment
- Comment on controversial topics

## Daily Limits

Recommended limits to avoid looking like spam:
- **Free LinkedIn**: 10-15 comments/day
- **Sales Navigator**: 25-30 comments/day
- **Recruiter**: 20-25 comments/day

Script includes built-in rate limiting.

## Troubleshooting

### Login Issues
- Browser will open, login manually if needed
- Script waits 60 seconds for login
- Session is saved for next run

### Comment Not Posting
- Check if you're logged in
- Ensure post URL is valid
- Verify comment box is accessible
- Check for LinkedIn rate limits

### AI Not Generating
- Check `GOOGLE_API_KEY` in `.env`
- Gemini API may have rate limits (20 requests/day free)
- Script has fallback comments if AI fails

## Integration with Notification Handler

This auto-commenter works alongside `linkedin_notification_handler.py`:

| Script | Purpose |
|--------|---------|
| `linkedin_notification_handler.py` | Reply to comments on YOUR posts |
| `linkedin_auto_commenter.py` | Comment on OTHERS' posts |

Run both for complete LinkedIn engagement!

## Example Usage

### Morning Routine (15 min)
```bash
# Check notifications first
python scripts/linkedin_notification_handler.py

# Then find new posts to comment on
python scripts/linkedin_auto_commenter.py --topics "AI automation,business"
```

### All-Day Watch Mode
```bash
# Run in background, check every 10 minutes
python scripts/linkedin_auto_commenter.py --watch 600
```

## Logs

Activity logs saved to:
```
AI_Employee_Vault/Logs/YYYY-MM-DD.json
```

Each entry includes:
- Timestamp
- Post URL
- Author name
- Comment text
- Status (posted/skipped)

## Security Notes

⚠️ **Never commit credentials:**
- `.env` file with API keys
- Browser session data
- LinkedIn cookies

⚠️ **Use responsibly:**
- Don't spam
- Add genuine value
- Follow LinkedIn ToS
- Monitor for rate limits

---

**Version:** 1.0  
**Tier:** Silver  
**Status:** Production Ready

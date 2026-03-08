---
name: linkedin-auto-poster
description: |
  Automatically post updates to LinkedIn for business promotion and sales.
  Uses Playwright browser automation to log in and create posts. Supports
  text posts, images, and scheduled posting with human-in-the-loop approval.
---

# LinkedIn Auto-Poster Skill

Automatically create LinkedIn posts for business promotion and sales leads.

## Prerequisites

### 1. Install Playwright

```bash
pip install playwright
playwright install chromium
```

### 2. LinkedIn Account

- Personal LinkedIn account (for login)
- Company page access (optional, for company posts)

## Server Lifecycle

### Start LinkedIn Auto-Poster

```bash
# Post immediately
python scripts/linkedin_poster.py post "Your post text here"

# Post with image
python scripts/linkedin_poster.py post "Your post text here" --image path/to/image.jpg

# Schedule post (creates approval file)
python scripts/linkedin_poster.py schedule "Your post text here" --time "2026-03-02 09:00"
```

### First-Time Setup

```bash
# Run interactive login
python scripts/linkedin_poster.py login

# Browser opens, log in to LinkedIn
# Session saved for future use
```

## Usage Examples

### Post Business Update

```bash
python scripts/linkedin_poster.py post "Excited to announce our new AI Employee product! #AI #Automation"
```

### Post with Image

```bash
python scripts/linkedin_poster.py post "Check out our office setup!" --image office.jpg
```

### Schedule Post for Later

```bash
python scripts/linkedin_poster.py schedule "Monday motivation: Automate your workflow!" --time "2026-03-04 09:00"
```

### Generate Sales Post

```bash
python scripts/linkedin_poster.py generate --topic "AI automation for businesses" --tone professional
```

## Content Templates

### Sales Post Template

```markdown
🚀 [Hook: Problem statement]

Are you tired of [pain point]?

[Solution: Your product/service]

✅ Benefit 1
✅ Benefit 2
✅ Benefit 3

[Call to action]

#Hashtag1 #Hashtag2 #Hashtag3
```

### Business Update Template

```markdown
📈 Company Update

[What you built/achieved]

Key highlights:
• Point 1
• Point 2
• Point 3

[Thank you/acknowledgment]

#Business #Growth #Innovation
```

## How It Works

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  Post Request   │────▶│  LinkedIn       │────▶│  LinkedIn       │
│  (Text/Image)   │     │  Auto-Poster    │     │  (Browser)      │
└─────────────────┘     └─────────────────┘     └─────────────────┘
         │                      │
         │                      ▼
         │            ┌─────────────────┐
         │            │  Approval File  │
         │            │  (if scheduled) │
         │            └─────────────────┘
         ▼
  ┌─────────────────┐
  │  Content Gen    │
  │  (Qwen Code)    │
  └─────────────────┘
```

## Approval Workflow

For scheduled posts, approval is required:

### Step 1: Create Approval File

```markdown
---
type: approval_request
action: linkedin_post
content: "Excited to announce..."
scheduled_time: 2026-03-02T09:00:00Z
status: pending
---

## Post Details
- **Content**: Excited to announce...
- **Scheduled**: March 2, 2026 at 9:00 AM
- **Image**: (optional)

## To Approve
Move this file to /Approved folder.
```

### Step 2: Human Reviews

Check the post content and timing.

### Step 3: Approve

Move file to `Approved/` folder.

### Step 4: Post Published

Auto-poster detects approval and publishes at scheduled time.

## Configuration

### Environment Variables

```bash
# LinkedIn Auto-Poster Configuration
LINKEDIN_EMAIL=your@email.com
LINKEDIN_PASSWORD=your_password  # Or use session
POST_INTERVAL_MIN=30  # Minutes between posts
POST_INTERVAL_MAX=120
```

## Best Practices

### Posting Frequency

| Frequency | Posts/Day | Use Case |
|-----------|-----------|----------|
| Light | 1-2 | Personal brand |
| Normal | 3-5 | Business page |
| Aggressive | 5-10 | Marketing campaign |

### Content Mix

- 40% Educational/Value content
- 30% Engagement/Questions
- 20% Promotional/Sales
- 10% Personal/Behind-the-scenes

### Hashtag Strategy

- Use 3-5 relevant hashtags
- Mix popular and niche tags
- Create branded hashtag

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Login failed | Delete `linkedin_session/` and re-login |
| Post not appearing | Check if LinkedIn UI changed, update selectors |
| Image upload fails | Use absolute file paths, check file size < 5MB |
| Rate limited | Wait 24 hours, reduce posting frequency |

## Security Notes

- Never commit LinkedIn credentials to Git
- Use session-based authentication
- Don't post too frequently (avoid spam flags)
- Follow LinkedIn's Terms of Service

## Example Workflow

### Auto-Post Business Update

1. Qwen Code generates post from template
2. Creates approval file in `Pending_Approval/`
3. Human reviews and approves
4. LinkedIn Auto-Poster:
   - Launches browser with session
   - Navigates to LinkedIn
   - Clicks "Start a post"
   - Types content
   - Uploads image (if any)
   - Clicks "Post"
5. Logs success, moves to `Done/`

## API Reference

### LinkedInPoster Class

```python
poster = LinkedInPoster(
    vault_path='AI_Employee_Vault',
    session_path='scripts/linkedin_session'
)

# Post immediately
poster.post("Hello LinkedIn!")

# Post with image
poster.post("Check this out!", image_path="image.jpg")

# Schedule post
poster.schedule("Future post", scheduled_time="2026-03-02 09:00")
```

## Next Steps

After setting up LinkedIn Auto-Poster:

1. ✅ Test login and session save
2. ✅ Test simple text post
3. ✅ Test post with image
4. ✅ Test approval workflow
5. ➡️ Set up Plan Generator skill

---

*LinkedIn Auto-Poster v1.0 - Silver Tier Skill*
*Uses browsing-with-playwright skill for browser automation*

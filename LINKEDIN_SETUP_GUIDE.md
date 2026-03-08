# LinkedIn Auto-Poster - Setup Guide

## Account Details

**Email:** digitaldreamers18@gmail.com
**LinkedIn:** https://www.linkedin.com/feed/

---

## Step 1: First-Time Login

```bash
cd "C:\Users\SYED COMPUTERS\Documents\GitHub\Personal_AI_Employee"
python scripts/linkedin_auto_post.py login
```

**What happens:**
1. Browser opens
2. Login page appears
3. Sign in with: `digitaldreamers18@gmail.com`
4. Navigate to: https://www.linkedin.com/feed/
5. Session saved to: `scripts/linkedin_session/`

---

## Step 2: Test Post

```bash
python scripts/linkedin_auto_post.py post "Testing LinkedIn automation from AI Employee Silver Tier! #AI #Automation"
```

**What happens:**
1. Browser opens (with saved session)
2. Navigates to LinkedIn feed
3. Clicks "Start a post"
4. Types content
5. Clicks "Post"
6. Post published!

---

## Step 3: Post from Approval File

```bash
python scripts/linkedin_auto_post.py post_from_file "AI_Employee_Vault\Done\APPROVAL_LinkedIn_SilverTier_Launch.md"
```

**What happens:**
1. Reads approval file
2. Extracts post content
3. Posts to LinkedIn automatically

---

## Integration with Approval Workflow

```
1. Create approval file → Pending_Approval/
2. Human reviews & approves
3. Move to Approved/
4. Approval Executor processes
5. Calls linkedin_auto_post.py
6. Post published to LinkedIn
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Not logged in | Run `python scripts/linkedin_auto_post.py login` |
| Session expired | Delete `scripts/linkedin_session/` and re-login |
| Post button not found | Wait longer for page load (increase wait_time) |
| Content not entering | Check LinkedIn UI hasn't changed |

---

## Security Notes

- Session stored locally in `scripts/linkedin_session/`
- Never commit session folder to Git
- Use for business account only
- Follow LinkedIn's Terms of Service

---

*Silver Tier - LinkedIn Automation*

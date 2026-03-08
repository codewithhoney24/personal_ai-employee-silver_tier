# Gmail Watcher - Complete Setup Guide

## Status: ✅ Ready (Test Mode)

The Gmail Watcher is installed and working. For full Gmail API integration, you need valid Google Cloud credentials.

---

## Current Setup

| Component | Status | Notes |
|-----------|--------|-------|
| Python Dependencies | ✅ Installed | google-api-python-client, etc. |
| credentials.json | ❌ Empty | Need to download from Google Cloud |
| token.json | ⏳ Pending | Created after first auth |
| Gmail Watcher Script | ✅ Ready | `scripts/gmail_watcher.py` |
| Test Mode | ✅ Working | Manual action files processed |

---

## Option 1: Use Test Mode (Now)

You can test the AI Employee workflow without Gmail API by creating manual action files:

### Create Test Email Action File

```bash
# Create file in Needs_Action folder
notepad AI_Employee_Vault\Needs_Action\EMAIL_test_001.md
```

**Content:**
```markdown
---
type: email
from: client@example.com
subject: Test Email
received: 2026-03-01T23:00:00Z
priority: high
status: pending
---

# Test Email

## Content
This is a test email.

## Actions
- [ ] Process this email
- [ ] Send response
- [ ] Move to Done
```

### Watch Orchestrator Process It

```bash
# Start orchestrator
python scripts/orchestrator.py AI_Employee_Vault

# Check Dashboard after 10 seconds
type AI_Employee_Vault\Dashboard.md
```

---

## Option 2: Full Gmail API Integration

### Step 1: Download Valid credentials.json

**The current `credentials.json` is empty.** Follow these steps:

#### 1.1 Go to Google Cloud Console

https://console.cloud.google.com/

#### 1.2 Create New Project

1. Click project dropdown at top
2. Click "NEW PROJECT"
3. Name: "AI Employee"
4. Click "CREATE"

#### 1.3 Enable Gmail API

1. Go to "APIs & Services" > "Library"
2. Search for "Gmail API"
3. Click "Gmail API"
4. Click "ENABLE"

#### 1.4 Configure OAuth Consent Screen

1. Go to "APIs & Services" > "OAuth consent screen"
2. Select "External" > Click "CREATE"
3. Fill in:
   - App name: AI Employee
   - User support email: Your email
   - Developer contact: Your email
4. Click "SAVE AND CONTINUE"
5. Scopes: Skip (click "SAVE AND CONTINUE")
6. Test users: Click "ADD USERS" > Add your Gmail address
7. Click "SAVE AND CONTINUE"

#### 1.5 Create OAuth Credentials

1. Go to "APIs & Services" > "Credentials"
2. Click "CREATE CREDENTIALS" > "OAuth client ID"
3. Application type: **Desktop app** (or "Other")
4. Name: "AI Employee Gmail Watcher"
5. Click "CREATE"

#### 1.6 Download credentials.json

1. Click the download icon (↓) next to your credentials
2. Save the file
3. Replace the empty file:
   ```
   C:\Users\SYED COMPUTERS\Documents\GitHub\Personal_AI_Employee\credentials.json
   ```

**Valid credentials.json looks like:**
```json
{
  "installed": {
    "client_id": "123456789-abcdefg.apps.googleusercontent.com",
    "project_id": "ai-employee-12345",
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    "token_uri": "https://oauth2.googleapis.com/token",
    "client_secret": "GOCSPX-your-secret-here",
    "redirect_uris": ["urn:ietf:wg:oauth:2.0:oob"]
  }
}
```

### Step 2: First-Time Authorization

```bash
cd "C:\Users\SYED COMPUTERS\Documents\GitHub\Personal_AI_Employee"
python scripts/gmail_watcher.py AI_Employee_Vault
```

**What happens:**
1. Browser window opens
2. Sign in with your Google account
3. See "AI Employee wants access to your Gmail"
4. Click "Allow"
5. Browser shows "Success!" or "You can close this window"
6. `scripts/token.json` is created automatically

**Token saved:** `scripts/token.json` (don't delete this!)

### Step 3: Start Gmail Watcher

```bash
# Start Gmail Watcher (checks every 120 seconds)
python scripts/gmail_watcher.py AI_Employee_Vault

# Or with custom interval (60 seconds)
python scripts/gmail_watcher.py AI_Employee_Vault "" 60

# Or with verbose logging
python scripts/gmail_watcher.py AI_Employee_Vault 30
```

### Step 4: Test Gmail Watcher

1. **Keep Gmail Watcher running** in Terminal 1
2. **Send email** to yourself from another account
3. **Wait 1-2 minutes**
4. **Check for action file:**
   ```bash
   dir AI_Employee_Vault\Needs_Action\EMAIL_*.md
   ```
5. **Check Dashboard:**
   ```bash
   type AI_Employee_Vault\Dashboard.md
   ```

---

## Running Gmail Watcher with Full System

### Terminal Setup

**Terminal 1 - Orchestrator:**
```bash
python scripts/orchestrator.py AI_Employee_Vault 10
```

**Terminal 2 - Gmail Watcher:**
```bash
python scripts/gmail_watcher.py AI_Employee_Vault 120
```

**Terminal 3 - WhatsApp Watcher (optional):**
```bash
python scripts/whatsapp_watcher.py AI_Employee_Vault 60
```

---

## Troubleshooting

### Error: "Credentials not found"

**Solution:** Download credentials.json from Google Cloud Console (see Step 1)

### Error: "Token expired"

**Solution:** Delete `scripts/token.json` and re-run authorization

### Error: "Gmail API not enabled"

**Solution:** 
1. Go to Google Cloud Console
2. APIs & Services > Library
3. Search "Gmail API" > Enable

### Error: "No unread emails detected"

**Solution:**
- Send yourself a test email
- Check if emails are marked as unread in Gmail
- Wait for next check interval

### Gmail Watcher stops working

**Solution:**
```bash
# Check logs
type AI_Employee_Vault\Logs\watcher_*.log

# Restart Gmail Watcher
taskkill /F /IM python.exe
python scripts/gmail_watcher.py AI_Employee_Vault
```

---

## Configuration Options

### Check Interval

| Value | Use Case | API Calls/Hour |
|-------|----------|----------------|
| 60 | High priority | 60 |
| 120 | Normal (recommended) | 30 |
| 300 | Low priority | 12 |

### Keywords Filter (for future implementation)

Currently processes ALL unread emails. Keyword filtering can be added:

```python
# In gmail_watcher.py, modify check_for_updates()
keywords = ['urgent', 'invoice', 'payment', 'asap']
# Only process emails containing these keywords
```

---

## Security Best Practices

1. **Never commit credentials:**
   ```bash
   # Add to .gitignore
   scripts/credentials.json
   scripts/token.json
   ```

2. **Use dedicated Google account** for automation

3. **Review granted permissions:**
   - Go to: https://myaccount.google.com/permissions
   - Revoke "AI Employee" if needed

4. **Rotate credentials** every 90 days

5. **Monitor API usage:**
   - Gmail API has quota limits
   - Check: Google Cloud Console > APIs & Services > Dashboard

---

## Gmail API Quota

| Limit | Value | Notes |
|-------|-------|-------|
| Requests/day | 1,000,000,000 | Very generous |
| Requests/second | 250 | Per user |
| Check interval 120s | ~720 calls/day | Well within limits |

---

## Next Steps

After Gmail Watcher is working:

1. ✅ Test with real emails
2. ✅ Verify action files created
3. ✅ Check orchestrator processes them
4. ➡️ Set up WhatsApp Watcher
5. ➡️ Configure Email MCP Server (send replies)
6. ➡️ Set up Windows Task Scheduler

---

## Quick Reference

```bash
# First-time auth
python scripts/gmail_watcher.py AI_Employee_Vault

# Start watcher
python scripts/gmail_watcher.py AI_Employee_Vault 120

# Check logs
type AI_Employee_Vault\Logs\watcher_*.log

# Check action files
dir AI_Employee_Vault\Needs_Action\EMAIL_*.md

# Stop watcher
Ctrl+C in terminal
```

---

*Gmail Watcher v1.0 - Silver Tier Skill*
*For support, refer to README_SILVER_TIER.md*

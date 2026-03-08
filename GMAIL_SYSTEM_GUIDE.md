# Gmail System - Complete Guide

## ✅ Quick Start

### **One-Command Start:**
```bash
start_gmail_system.bat
```

This single command starts:
1. **Gmail Watcher** - Checks email every 2 minutes
2. **Dashboard Auto-Updater** - Updates Dashboard.md every 10 seconds
3. **Orchestrator** - Processes tasks from Needs_Action folder

---

## 📁 Folder Structure

```
Personal_AI_Employee/
├── scripts/
│   ├── gmail_watcher.py          # Main Gmail monitoring script
│   ├── auto_update_dashboard.py  # Dashboard auto-updater
│   ├── orchestrator.py           # Task processor
│   ├── credentials.json          # Google API credentials
│   └── token.json                # Auth token (auto-generated)
├── AI_Employee_Vault/
│   ├── Dashboard.md              # Live dashboard (auto-updated)
│   ├── Needs_Action/             # New emails appear here
│   ├── In_Progress/              # Currently processing
│   ├── Pending_Approval/         # Awaiting human approval
│   ├── Approved/                 # Ready to execute
│   ├── Done/                     # Completed tasks
│   └── Logs/                     # Activity logs (JSON)
└── start_gmail_system.bat        # One-command starter
```

---

## 🚀 Usage

### **First-Time Setup**

1. **Authorize Gmail:**
   ```bash
   authorize_gmail.bat
   ```
   - Browser opens automatically
   - Sign in with Google account
   - Click "Allow"
   - `token.json` created in `scripts/` folder

2. **Start System:**
   ```bash
   start_gmail_system.bat
   ```

3. **Test:**
   - Send email to yourself from another account
   - Wait 1-2 minutes
   - Check `AI_Employee_Vault\Needs_Action\` for new `.md` file
   - View `AI_Employee_Vault\Dashboard.md` for live stats

---

## 📊 Dashboard Auto-Update

The dashboard updates automatically every 10 seconds with:

| Section | Information |
|---------|-------------|
| **Quick Stats** | Pending, In Progress, Approval, Completed Today |
| **Gmail Status** | Pending emails, Auto-replied count, Last email |
| **LinkedIn Status** | Posts today, Last post time, Status |
| **Recent Activity** | Live activity feed from logs |
| **Bank Balance** | Current balance (manual update) |
| **Active Projects** | Project tracking |

**Dashboard Location:** `AI_Employee_Vault\Dashboard.md`

---

## 🔧 Manual Commands

### **Start Individual Components**

```bash
# Gmail Watcher only (checks every 120 seconds)
python scripts/gmail_watcher.py AI_Employee_Vault 120

# Dashboard Updater only (updates every 10 seconds)
python scripts/auto_update_dashboard.py

# Orchestrator only (processes every 10 seconds)
python scripts/orchestrator.py AI_Employee_Vault 10
```

### **Custom Intervals**

```bash
# Gmail Watcher - Check every 60 seconds (faster)
python scripts/gmail_watcher.py AI_Employee_Vault 60

# Gmail Watcher - Check every 5 minutes (slower)
python scripts/gmail_watcher.py AI_Employee_Vault 300

# Orchestrator - Process every 5 seconds (faster)
python scripts/orchestrator.py AI_Employee_Vault 5
```

---

## 📧 How Gmail Watcher Works

### **Workflow:**

```
1. New email arrives in Gmail (unread)
   ↓
2. Gmail Watcher detects it (every 120 seconds)
   ↓
3. Creates action file in Needs_Action/
   Format: EMAIL_[subject]_[timestamp].md
   ↓
4. Orchestrator picks up the file
   ↓
5. Processes with Qwen Code
   ↓
6. Moves through workflow:
   Needs_Action → In_Progress → Pending_Approval → Approved → Done
   ↓
7. Dashboard updates automatically
```

### **Action File Format:**

```markdown
---
type: email
from: client@example.com
subject: Project Inquiry
received: 2026-03-08T10:30:00
priority: medium
status: pending
---

# Email Received

## Header Information
- **From**: client@example.com
- **Subject**: Project Inquiry
- **Received**: 2026-03-08 10:30:00

## Email Content
[Email body here...]

## Suggested Actions
- [ ] Read and understand the email
- [ ] Draft a response if needed
- [ ] Take any required action
- [ ] Mark email as read in Gmail
- [ ] Move to /Done when complete
```

---

## 🔍 Monitoring & Logs

### **Check Dashboard:**
```bash
type AI_Employee_Vault\Dashboard.md
```

### **Check Action Files:**
```bash
# Pending emails
dir AI_Employee_Vault\Needs_Action\EMAIL_*.md

# In progress
dir AI_Employee_Vault\In_Progress\*.md

# Completed today
dir AI_Employee_Vault\Done\*.md
```

### **Check Logs:**
```bash
# Today's log file
type AI_Employee_Vault\Logs\2026-03-08.json

# All logs
dir AI_Employee_Vault\Logs\
```

### **Watch Gmail Watcher Logs:**
```bash
type AI_Employee_Vault\Logs\watcher_*.log
```

---

## 🛑 Stop Services

### **Stop All Python Processes:**
```bash
taskkill /F /IM python.exe
```

### **Close Individual Windows:**
- Close the 3 command windows opened by `start_gmail_system.bat`

---

## ⚠️ Troubleshooting

### **Error: "Credentials not found"**

**Solution:**
```bash
# Run authorization
authorize_gmail.bat

# Or manually download credentials.json from:
# https://console.cloud.google.com/
```

### **Error: "Token expired"**

**Solution:**
```bash
# Delete old token
del scripts\token.json

# Re-authorize
authorize_gmail.bat
```

### **No emails detected**

**Solution:**
- Send test email to yourself
- Ensure email is marked as **unread** in Gmail
- Wait for next check interval (120 seconds)
- Check logs: `type AI_Employee_Vault\Logs\watcher_*.log`

### **Dashboard not updating**

**Solution:**
- Ensure `auto_update_dashboard.py` is running
- Check vault path is correct
- Verify `AI_Employee_Vault\Logs\` folder exists

### **Orchestrator not processing**

**Solution:**
- Check if orchestrator is running
- Verify action files are in `Needs_Action/` folder
- Check logs for errors

---

## 🔐 Security

### **Never commit these files:**
```bash
# Add to .gitignore
scripts/credentials.json
scripts/token.json
AI_Employee_Vault/Logs/*.json
```

### **Use dedicated Google account**
- Create separate Gmail account for automation
- Don't use personal primary account

### **Review permissions:**
- https://myaccount.google.com/permissions
- Revoke "AI Employee" access if needed

---

## 📊 API Quota

| Limit | Value | Your Usage |
|-------|-------|------------|
| Requests/day | 1 billion | ~720 (120s interval) |
| Requests/second | 250 | Well within limit |
| Check interval | Recommended: 120s | ✅ Safe |

---

## 🎯 Next Steps

After Gmail system is working:

1. ✅ Test with real emails
2. ✅ Verify action files created
3. ✅ Check dashboard updates
4. ➡️ Set up WhatsApp Watcher
5. ➡️ Configure Email MCP Server (send replies)
6. ➡️ Set up Windows Task Scheduler (auto-start)

---

## 📝 Quick Reference

```bash
# First-time auth
authorize_gmail.bat

# Start all services
start_gmail_system.bat

# Stop all services
taskkill /F /IM python.exe

# Check dashboard
type AI_Employee_Vault\Dashboard.md

# Check action files
dir AI_Employee_Vault\Needs_Action\*.md

# Check logs
type AI_Employee_Vault\Logs\*.json
```

---

*Gmail System v1.0 - Silver Tier*
*For support, refer to README_SILVER_TIER.md*

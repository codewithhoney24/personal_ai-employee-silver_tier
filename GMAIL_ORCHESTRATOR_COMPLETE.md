# Gmail Orchestrator - Complete Guide

## ✅ Overview

**Gmail Orchestrator** ek complete system hai jo:
1. Emails receive karta hai
2. Draft responses create karta hai
3. **Human approval** leta hai (HITL)
4. Approved emails **automatically send** karta hai
5. Rejected emails ko archive karta hai

---

## 🚀 Quick Start

### **One Command:**
```bash
start_gmail_orchestrator.bat
```

**Ya manually:**
```bash
python scripts\gmail_orchestrator.py AI_Employee_Vault 10
```

---

## 📊 Complete Workflow

```
┌─────────────────┐
│  Email Received │
│  (Gmail Watcher)│
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Needs_Action/  │ ← Gmail Watcher creates action file
└────────┬────────┘
         │
         ▼ (Orchestrator detects)
┌─────────────────┐
│  In_Progress/   │ ← Move here for processing
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Draft Response  │ ← Auto-created with draft email
│ Pending_Approval│    "Move to Approved to send"
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
┌─────────┐ ┌──────────┐
│Approved │ │ Rejected │
└────┬────┘ └────┬─────┘
     │           │
     ▼           ▼
┌─────────┐ ┌──────────┐
│SEND     │ │Archive   │
│Email ✅ │ │NOT Sent ❌│
└────┬────┘ └────┬─────┘
     │           │
     ▼           ▼
┌─────────┐ ┌──────────┐
│ Done/   │ │ Rejected/│
└─────────┘ └──────────┘
```

---

## 📁 File Structure

```
AI_Employee_Vault/
├── Needs_Action/
│   └── EMAIL_Client_Inquiry_20260308_120000.md
├── In_Progress/
│   └── (processing files)
├── Pending_Approval/
│   └── EMAIL_DRAFT_Client_Inquiry.md  ← Draft response
├── Approved/
│   └── (ready to send)
├── Rejected/
│   └── (rejected emails)
├── Done/
│   └── (sent emails)
└── Logs/
    └── 2026-03-08.json
```

---

## 📧 Email Action File Format

### **Created by Gmail Watcher:**
```markdown
---
type: email
from: client@example.com
subject: Project Inquiry
received: 2026-03-08T12:00:00
priority: medium
status: pending
---

# Email Received

## Header Information
- **From**: client@example.com
- **Subject**: Project Inquiry
- **Received**: 2026-03-08 12:00:00

## Email Content
Hi, I need help with AI automation...

## Suggested Actions
- [ ] Read and understand
- [ ] Draft response
- [ ] Send reply
```

---

### **Draft Response (Auto-Created by Orchestrator):**
```markdown
---
type: email_approval
action: send_email
to: client@example.com
subject: Re: Project Inquiry
created: 2026-03-08 12:00:10
status: pending
---

# Email Response for Approval

## Email Details
- **To**: client@example.com
- **Subject**: Re: Project Inquiry

## Original Email
Hi, I need help with AI automation...

## Draft Response

Dear client,

Thank you for your email. We will respond shortly.

Best regards,
AI Employee Team

---

## Instructions

### To Approve and Send:
1. Edit the draft response if needed
2. Move this file to **/Approved** folder
3. Email will be sent automatically

### To Reject:
1. Move this file to **/Rejected** folder
2. Email will NOT be sent
```

---

## 🏃 Usage Examples

### **Example 1: Auto-Reply to Client**

**Step 1: Email Received**
```
Gmail Watcher detects new email
Creates: Needs_Action/EMAIL_Client_Inquiry.md
```

**Step 2: Orchestrator Processes**
```
Moves to: In_Progress/
Creates: Pending_Approval/EMAIL_DRAFT_Client_Inquiry.md
```

**Step 3: Human Reviews**
```
Opens draft file
Edits response if needed
Moves to: Approved/
```

**Step 4: Email Sent**
```
Orchestrator detects approval
Sends email via Gmail API
Moves to: Done/
Logs action
```

---

### **Example 2: Reject Email**

**Scenario:** Spam or unwanted email

**Step 1: Review Draft**
```
Human opens Pending_Approval file
Decides NOT to respond
```

**Step 2: Reject**
```
Moves file to: Rejected/
Orchestrator archives without sending
```

---

## ⚙️ Configuration

### **Dry Run Mode (Testing)**

For testing without sending real emails:

**Create `.env` file:**
```bash
DRY_RUN=true
```

**Or set environment variable:**
```bash
set DRY_RUN=true
start_gmail_orchestrator.bat
```

**Output:**
```
[DRY RUN] Would send email to client@example.com
```

---

### **Check Interval**

Default: **10 seconds**

To change:
```bash
# Check every 5 seconds (faster)
python scripts\gmail_orchestrator.py AI_Employee_Vault 5

# Check every 30 seconds (slower)
python scripts\gmail_orchestrator.py AI_Employee_Vault 30
```

---

## 📝 Log Format

**Location:** `AI_Employee_Vault/Logs/2026-03-08.json`

**Example:**
```json
[
  {
    "timestamp": "2026-03-08T12:00:10",
    "action_type": "email_draft_created",
    "actor": "gmail_orchestrator",
    "source": "EMAIL_Client_Inquiry.md",
    "target": "client@example.com",
    "approval_status": "pending",
    "status": "pending_approval"
  },
  {
    "timestamp": "2026-03-08T12:05:00",
    "action_type": "email_send",
    "actor": "gmail_orchestrator",
    "source": "EMAIL_DRAFT_Client_Inquiry.md",
    "target": "client@example.com",
    "approval_status": "approved",
    "status": "sent"
  }
]
```

---

## 🔍 Troubleshooting

### **Error: "Gmail service not connected"**

**Solution:**
```bash
# Check credentials
dir scripts\credentials.json
dir scripts\token.json

# Re-authorize
authorize_gmail.bat

# Restart orchestrator
start_gmail_orchestrator.bat
```

---

### **Email not sending**

**Check:**
1. Is file in `Approved/` folder?
2. Is Gmail API connected?
3. Check logs for errors

**Solution:**
```bash
# Check logs
type AI_Employee_Vault\Logs\2026-03-08.json

# Test Gmail connection
python -c "from scripts.gmail_watcher import GmailWatcher; g = GmailWatcher('AI_Employee_Vault')"
```

---

### **Draft not created**

**Check:**
1. Is orchestrator running?
2. Is file in `Needs_Action/`?
3. Check file format (must have frontmatter)

**Solution:**
```bash
# Restart orchestrator
taskkill /F /IM python.exe
start_gmail_orchestrator.bat
```

---

## 🎯 Key Features

### ✅ **Approval Workflow (HITL)**
- Human reviews every email before sending
- Edit draft responses
- Approve or reject with folder movement

### ✅ **Auto-Logging**
- Every action logged to JSON
- Audit trail for compliance
- Daily log files

### ✅ **Dry Run Mode**
- Test without sending real emails
- Safe development environment
- Toggle with `.env` file

### ✅ **Error Handling**
- Graceful failures
- Retry logic for transient errors
- Detailed error messages

---

## 🔐 Security

### **Credentials:**
- Never commit `credentials.json` or `token.json`
- Use environment variables
- Separate Gmail account for automation

### **Approval Required:**
- All emails require human approval
- No auto-send without review
- Rejected emails archived safely

### **Audit Trail:**
- Every action logged
- Timestamp, actor, target recorded
- 90+ day retention

---

## 📋 Quick Reference

```bash
# Start Gmail Orchestrator
start_gmail_orchestrator.bat

# Or manually
python scripts\gmail_orchestrator.py AI_Employee_Vault 10

# Dry run mode
set DRY_RUN=true && python scripts\gmail_orchestrator.py AI_Employee_Vault 10

# Stop
Ctrl+C or close window

# Stop all Python
taskkill /F /IM python.exe

# Check logs
type AI_Employee_Vault\Logs\*.json

# Check pending approvals
dir AI_Employee_Vault\Pending_Approval\*.md

# Check sent emails
dir AI_Employee_Vault\Done\EMAIL_*.md
```

---

## ✅ Success Checklist

- [ ] Gmail Orchestrator running
- [ ] Credentials valid (token.json exists)
- [ ] Needs_Action folder monitored
- [ ] Draft responses auto-created
- [ ] Approval workflow working
- [ ] Emails sending on approval
- [ ] Logs being created
- [ ] Dashboard updating

---

## 🔄 Integration with Other Services

### **With Gmail Watcher:**
```bash
# Terminal 1: Gmail Watcher
python scripts\gmail_watcher.py AI_Employee_Vault 120

# Terminal 2: Gmail Orchestrator
python scripts\gmail_orchestrator.py AI_Employee_Vault 10
```

### **With Complete System:**
```bash
start_complete_system.bat
```

---

## 📈 Performance

| Metric | Value |
|--------|-------|
| Check Interval | 10 seconds |
| Email Processing | < 2 seconds |
| Send Time | < 5 seconds |
| CPU Usage | < 2% |
| Memory | ~50MB |

---

## 🆘 Support

**Documentation:**
- `Employee.md` - Full architecture
- `GMAIL_SYSTEM_GUIDE.md` - Gmail setup
- `GMAIL_ORCHESTRATOR_SETUP.md` - Complete guide

**Logs:**
- `AI_Employee_Vault/Logs/` - Activity logs

**Contact:**
- Email: digitaldreamers18@gmail.com

---

*Gmail Orchestrator v1.0 - Silver Tier*
*Complete Email Automation with Approval Workflow*

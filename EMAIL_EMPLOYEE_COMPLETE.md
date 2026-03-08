# Email Employee - Complete All-in-One Guide

## ✅ Overview

**Email Employee** ek **SINGLE SCRIPT** hai jo complete email automation karta hai:

1. ✅ Gmail Watcher - Checks email every 2 minutes
2. ✅ Auto Action Files - Creates in Needs_Action/
3. ✅ Auto Draft Responses - Creates in Pending_Approval/
4. ✅ Strict HITL Approval - Waits for human
5. ✅ Auto Send - When approved (move to Approved/)
6. ✅ Auto Archive - When rejected (move to Rejected/)
7. ✅ Complete Logging - All actions logged

---

## 🚀 Quick Start

### **One Command:**
```bash
start_email_employee.bat
```

**Ya manually:**
```bash
python scripts\email_employee.py AI_Employee_Vault 120
```

---

## 📊 Complete Workflow (Single Script)

```
┌─────────────────┐
│   Gmail Server  │
│   (New Email)   │
└────────┬────────┘
         │
         ▼ (Check every 2 min)
┌─────────────────┐
│  Email Employee │
│  Detects Email  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Needs_Action/   │ ← Creates action file
│ EMAIL_*.md      │
└────────┬────────┘
         │
         ▼ (Auto process)
┌─────────────────┐
│ In_Progress/    │ ← Moves here
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Pending_Approval│ ← Creates draft response
│ EMAIL_DRAFT_*.md│   with approval instructions
└────────┬────────┘
         │
    ┌────┴────┐
    │  HUMAN  │
    │  REVIEW │
    └────┬────┘
         │
    ┌────┴────────┐
    │             │
    ▼             ▼
┌─────────┐   ┌──────────┐
│Approved │   │ Rejected │
└────┬────┘   └────┬─────┘
     │             │
     ▼             ▼
┌─────────┐   ┌──────────┐
│ SEND    │   │ NOT Sent │
│ Email ✅│   │ ❌       │
└────┬────┘   └────┬─────┘
     │             │
     ▼             ▼
┌─────────┐   ┌──────────┐
│ Done/   │   │ Rejected/│
│ (Sent)  │   │(Archive) │
└─────────┘   └──────────┘
```

---

## 📁 Your Existing Files (6 Days Old)

Aapne **March 2, 2026** (6 days ago) yeh files banayi thin:

### **In Needs_Action/:**
- `EMAIL_Test_-_Approval_Workflow_Silver_Tier_20260302_040550.md`
- `EMAIL_Urgent_Project_Proposal.md`
- `EMAIL_Meeting_Reminder.md`

### **In Pending_Approval/:**
- `EMAIL_DRAFT_EMAIL_Claude_Developer_Platform_*.md`
- `EMAIL_DRAFT_EMAIL_Digital_add_DUA_KAMRAN_QURESHI_*.md`
- `EMAIL_DRAFT_EMAIL_New_device_registration_*.md`

**Email Employee in sab ko process karega!**

---

## 🏃 Usage Examples

### **Example 1: Start Email Employee**

```bash
start_email_employee.bat
```

**Output:**
```
======================================================================
Email Employee - Complete System (Silver Tier)
======================================================================
Vault: C:\...\AI_Employee_Vault
Check Interval: 120 seconds
Dry Run: False
Gmail Connected: True
======================================================================

Workflow:
  Gmail → Needs_Action → In_Progress → Pending_Approval
                                          ↓
                        ┌───────────────┴───────────────┐
                        ↓                               ↓
                  Approved/ → SEND ✅            Rejected/ → NO ❌
                        ↓                               ↓
                    Done/                          Archived
======================================================================
```

---

### **Example 2: New Email Received**

**Step 1: Gmail Check (Every 2 min)**
```
Gmail Watcher detects new email
Creates: Needs_Action/EMAIL_Test_Strict_Human_Loop_20260308_220000.md
```

**Step 2: Auto Process (Immediately)**
```
Moves to: In_Progress/
Creates: Pending_Approval/EMAIL_DRAFT_EMAIL_Test_Strict_Human_Loop_*.md
```

**Step 3: Human Review**
```
Open: Pending_Approval/EMAIL_DRAFT_*.md
Review draft response
Edit if needed
```

**Step 4: Approve**
```
Move file to: AI_Employee_Vault\Approved\

OR run:
python scripts\approve_email.py EMAIL_DRAFT_*.md
```

**Step 5: Auto Send**
```
Email Employee detects approval
Sends email via Gmail API
Moves to: Done/
Logs action
```

---

## 📋 Approval Commands

### **List Pending Approvals:**
```bash
python scripts\approve_email.py
```

### **Approve Email:**
```bash
python scripts\approve_email.py EMAIL_DRAFT_FILENAME.md
```

### **Reject Email:**
```bash
python scripts\reject_email.py EMAIL_DRAFT_FILENAME.md
```

### **Or Simply Move Files:**
```
Drag to Approved/ → Send ✅
Drag to Rejected/ → Don't Send ❌
```

---

## ⚙️ Configuration

### **Check Interval:**

Default: **120 seconds** (2 minutes)

To change:
```bash
# Check every 60 seconds (faster)
python scripts\email_employee.py AI_Employee_Vault 60

# Check every 5 minutes (slower)
python scripts\email_employee.py AI_Employee_Vault 300
```

### **Dry Run Mode:**

For testing without sending real emails:

**Create `.env` file:**
```bash
DRY_RUN=true
```

**Or set environment variable:**
```bash
set DRY_RUN=true
start_email_employee.bat
```

---

## 📝 Log Format

**Location:** `AI_Employee_Vault\Logs\YYYY-MM-DD.json`

**Example:**
```json
[
  {
    "timestamp": "2026-03-08T22:00:00",
    "action_type": "email_received",
    "actor": "email_employee",
    "source": "EMAIL_Test_*.md",
    "target": "test@example.com",
    "approval_status": "pending",
    "status": "received"
  },
  {
    "timestamp": "2026-03-08T22:00:10",
    "action_type": "draft_created",
    "actor": "email_employee",
    "source": "EMAIL_DRAFT_EMAIL_Test_*.md",
    "target": "test@example.com",
    "approval_status": "pending",
    "status": "pending_approval"
  },
  {
    "timestamp": "2026-03-08T22:05:00",
    "action_type": "email_approval",
    "actor": "human",
    "source": "EMAIL_DRAFT_EMAIL_Test_*.md",
    "target": "test@example.com",
    "approval_status": "approved",
    "status": "moved_to_approved"
  },
  {
    "timestamp": "2026-03-08T22:05:10",
    "action_type": "email_sent",
    "actor": "email_employee",
    "source": "EMAIL_DRAFT_EMAIL_Test_*.md",
    "target": "test@example.com",
    "approval_status": "approved",
    "status": "sent"
  }
]
```

---

## 🔍 Check Status

### **Pending Approvals:**
```bash
dir AI_Employee_Vault\Pending_Approval\EMAIL_DRAFT_*.md
```

### **Sent Emails:**
```bash
dir AI_Employee_Vault\Done\EMAIL_*.md
```

### **Rejected Emails:**
```bash
dir AI_Employee_Vault\Rejected\*.md
```

### **Logs:**
```bash
type AI_Employee_Vault\Logs\*.json
```

### **Processed Cache:**
```bash
type AI_Employee_Vault\.processed_emails.json
```

---

## 🎯 Key Features

### ✅ **All-in-One Script**
- Gmail Watcher + Orchestrator + Email Sending
- Single script, single command
- No multiple processes needed

### ✅ **Strict HITL Approval**
- No automatic sending
- Human must approve explicitly
- Folder-based approval workflow

### ✅ **Auto Processing**
- Creates action files automatically
- Creates draft responses automatically
- Moves through workflow automatically

### ✅ **Complete Logging**
- Every action logged to JSON
- Timestamp, actor, status recorded
- 90+ day retention

### ✅ **Processed Cache**
- Tracks processed emails
- Prevents duplicates
- Auto-saves to `.processed_emails.json`

---

## 🔐 Security

### **No Auto-Send:**
- Emails ONLY send when human approves
- Approved folder movement required
- Double-check: status must be "approved"

### **Credentials:**
- Never commit `credentials.json` or `token.json`
- Use environment variables
- Separate Gmail account for automation

### **Audit Trail:**
- Every action logged
- Complete history
- Review anytime

---

## 🛑 Stop Email Employee

```bash
# Press Ctrl+C in terminal
# OR
taskkill /F /IM python.exe
```

---

## 📊 Comparison: Old vs New

### **Old System (Multiple Scripts):**
```
gmail_watcher.py       → Creates action files
orchestrator.py        → Processes files
approve_email.py       → Approves emails
send_email.py          → Sends emails
```

### **New System (Single Script):**
```
email_employee.py      → Does EVERYTHING!
```

---

## ✅ Success Checklist

- [ ] Email Employee running
- [ ] Gmail connected (check console)
- [ ] New emails detected
- [ ] Action files created
- [ ] Draft responses auto-created
- [ ] Human review in Pending_Approval/
- [ ] Approvals moved to Approved/
- [ ] Emails sent automatically
- [ ] Files moved to Done/
- [ ] Logs created

---

## 🆘 Troubleshooting

### **Gmail not connected:**

**Solution:**
```bash
# Check credentials
dir scripts\credentials.json
dir scripts\token.json

# Re-authorize
authorize_gmail.bat

# Restart
start_email_employee.bat
```

---

### **Emails not processing:**

**Check:**
1. Is script running?
2. Are files in Needs_Action/?
3. Check console for errors

**Solution:**
```bash
# Restart script
taskkill /F /IM python.exe
start_email_employee.bat
```

---

### **Drafts not created:**

**Check:**
1. Is Gmail connected?
2. Are emails in Needs_Action/?
3. Check logs

**Solution:**
```bash
# Check logs
type AI_Employee_Vault\Logs\*.json
```

---

## 📞 Support

**Documentation:**
- `Employee.md` - Full architecture
- `STRICT_HITL_APPROVAL_GUIDE.md` - Approval workflow
- `QUICK_START.md` - Quick reference

**Logs:**
- `AI_Employee_Vault/Logs/` - Activity logs

---

*Email Employee v1.0 - Complete All-in-One System*
*One Script - Complete Email Automation!*

# Strict Human-in-the-Loop Approval - Complete Guide

## ✅ Overview

**STRICT HITL Approval** ka matlab hai:
- ❌ **Koi bhi email AUTOMATICALLY send NAHI hogi**
- ✅ **Human ko EXPLICITLY approve karna hoga**
- ✅ **Approved folder mein move karna hoga**
- ✅ **Tab ja kar email send hogi**

---

## 🚀 Complete Workflow

```
┌─────────────────────────────────────────────────────────────┐
│                    EMAIL RECEIVED                           │
│              (Gmail Watcher detects unread)                 │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              Needs_Action/EMAIL_*.md                        │
│         Gmail Watcher creates action file                   │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼ (Orchestrator checks every 10s)
┌─────────────────────────────────────────────────────────────┐
│              In_Progress/                                   │
│         Orchestrator moves file here                        │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│         Pending_Approval/EMAIL_DRAFT_*.md                   │
│    Draft response auto-created with approval instructions   │
│                                                             │
│    ⚠️ EMAIL WILL NOT BE SENT UNTIL APPROVED!                │
└────────────────────┬────────────────────────────────────────┘
                     │
            ┌────────┴────────┐
            │  HUMAN REVIEW   │
            └────────┬────────┘
                     │
        ┌────────────┴────────────┐
        │                         │
        ▼                         ▼
┌──────────────┐         ┌──────────────┐
│   APPROVE    │         │   REJECT     │
│              │         │              │
│ Move to      │         │ Move to      │
│ Approved/    │         │ Rejected/    │
└──────┬───────┘         └──────┬───────┘
       │                        │
       ▼                        ▼
┌──────────────┐         ┌──────────────┐
│ Orchestrator │         │   Archived   │
│ detects      │         │   NOT Sent   │
│              │         │              │
│ Sends Email  │         │ ❌ Email     │
│ ✅           │         │   NOT sent   │
└──────┬───────┘         └──────┬───────┘
       │                        │
       ▼                        ▼
┌──────────────┐         ┌──────────────┐
│   Done/      │         │  Rejected/   │
│   (Sent)     │         │  (Archive)   │
└──────────────┘         └──────────────┘
```

---

## 📧 Test Email Example

### **Email Received (Gmail Watcher):**
```markdown
---
type: email
from: digitaldreamers18@gmail.com
subject: Test - Strict Human Loop Approval
received: 2026-03-08T21:30:00
priority: medium
status: pending
---

# Email Received

## Header Information
- **From**: digitaldreamers18@gmail.com
- **Subject**: Test - Strict Human Loop Approval
- **Received**: 2026-03-08 21:30:00

## Email Content
Yeh test email hai strict human-in-the-loop approval workflow se.

Agar aapko yeh email dikhai de, iska matlab human approval properly kaam kar raha hai!

Best regards,
AI Employee (Silver Tier)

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
to: digitaldreamers18@gmail.com
subject: Re: Test - Strict Human Loop Approval
created: 2026-03-08 21:30:10
status: pending
approval_status: pending
priority: medium
---

# 📧 Email Response for Approval - STRICT HUMAN-IN-THE-LOOP

> ⚠️ **IMPORTANT**: This email will **NOT** be sent until you explicitly approve it.

## Email Details
- **To**: digitaldreamers18@gmail.com
- **Subject**: Re: Test - Strict Human Loop Approval
- **Created**: 2026-03-08 21:30:10

---

## Original Email
```
Yeh test email hai strict human-in-the-loop approval workflow se.

Agar aapko yeh email dikhai de, iska matlab human approval properly kaam kar raha hai!

Best regards,
AI Employee (Silver Tier)
```

---

## Draft Response (Editable)

```
Dear digitaldreamers18,

Thank you for your email. We have received your message and will respond shortly.

Best regards,
AI Employee Team
```

---

## ✅ APPROVAL REQUIRED - Strict Human-in-the-Loop

### To APPROVE and Send Email:

**Option 1: Move to Approved Folder**
1. Move this file to **`AI_Employee_Vault/Approved/`** folder
2. Orchestrator will detect and send the email automatically
3. File will be moved to **`Done/`** after sending

**Option 2: Run Approve Command**
```bash
python scripts\approve_email.py FILENAME.md
```

---

### To REJECT (Do NOT Send):

**Option 1: Move to Rejected Folder**
1. Move this file to **`AI_Employee_Vault/Rejected/`** folder
2. Email will **NOT** be sent
3. File will be archived

**Option 2: Delete File**
1. Simply delete this file
2. Email will **NOT** be sent

---

## 📋 Workflow Status

```
Pending_Approval/ → You Review → Move to Approved/ → Email SENT ✅
                      ↓
                  Move to Rejected/ → Email NOT Sent ❌
```

---

### Created by: Gmail Orchestrator (Silver Tier)
### Approval Deadline: 2026-03-08 11:59 PM
```

---

## 🏃 How to Use

### **Step 1: Start Gmail Orchestrator**
```bash
start_gmail_orchestrator.bat
```

**Or manually:**
```bash
python scripts\gmail_orchestrator.py AI_Employee_Vault 10
```

---

### **Step 2: Email Received**

Gmail Watcher detects new email and creates:
```
Needs_Action/EMAIL_Test_Strict_Human_Loop_Approval_20260308_213000.md
```

---

### **Step 3: Orchestrator Processes (10 seconds)**

Orchestrator automatically:
1. Moves file to `In_Progress/`
2. Creates draft response
3. Saves to `Pending_Approval/`

```
Pending_Approval/EMAIL_DRAFT_EMAIL_Test_Strict_Human_Loop_Approval_20260308_213010.md
```

---

### **Step 4: Human Reviews**

**Open the draft file** and review:
- Original email
- Draft response
- Approval instructions

**Edit draft if needed**

---

### **Step 5: Approve or Reject**

#### **To APPROVE:**

**Option A - Move File:**
```
Drag file to: AI_Employee_Vault\Approved\
```

**Option B - Command:**
```bash
python scripts\approve_email.py EMAIL_DRAFT_EMAIL_Test_Strict_Human_Loop_Approval_20260308_213010.md
```

**Result:**
```
✅ Email will be sent automatically
✅ File moves to Done/ after sending
✅ Logged to Logs/YYYY-MM-DD.json
```

---

#### **To REJECT:**

**Option A - Move File:**
```
Drag file to: AI_Employee_Vault\Rejected\
```

**Option B - Command:**
```bash
python scripts\reject_email.py EMAIL_DRAFT_EMAIL_Test_Strict_Human_Loop_Approval_20260308_213010.md
```

**Result:**
```
❌ Email will NOT be sent
❌ File archived in Rejected/
✅ Logged to Logs/YYYY-MM-DD.json
```

---

## 🔍 Check Status

### **Pending Approvals:**
```bash
dir AI_Employee_Vault\Pending_Approval\*.md
```

### **Approved (Waiting to Send):**
```bash
dir AI_Employee_Vault\Approved\*.md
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

---

## 📋 Commands

### **List Pending Approvals:**
```bash
python scripts\approve_email.py
```

### **Approve Email:**
```bash
python scripts\approve_email.py FILENAME.md
```

### **Reject Email:**
```bash
python scripts\reject_email.py FILENAME.md
```

### **Start Orchestrator:**
```bash
start_gmail_orchestrator.bat
```

### **Stop All:**
```bash
taskkill /F /IM python.exe
```

---

## 🎯 Key Features

### ✅ **Strict HITL (Human-in-the-Loop)**
- No automatic sending
- Explicit human approval required
- Folder-based approval workflow

### ✅ **Safe Testing**
- Dry run mode available
- No emails sent without approval
- All actions logged

### ✅ **Clear Instructions**
- Every draft file has approval instructions
- Approve and reject options clearly stated
- Workflow status shown

### ✅ **Audit Trail**
- Every action logged to JSON
- Timestamp, actor, status recorded
- 90+ day retention

---

## 🔐 Security

### **No Auto-Send:**
- Emails ONLY send when human approves
- Approved folder movement required
- Double-check: status must be "approved"

### **Approval Verification:**
```python
# Orchestrator checks before sending
if 'approval_status: approved' in content or 'status: approved' in content:
    send_email()
else:
    # Do NOT send
```

### **Logging:**
```json
{
  "timestamp": "2026-03-08T21:30:10",
  "action_type": "email_approval",
  "actor": "human",
  "source": "EMAIL_DRAFT_*.md",
  "approval_status": "approved",
  "status": "moved_to_approved"
}
```

---

## 📊 Workflow Diagram

```
┌─────────────┐
│   Gmail     │
│   Watcher   │
└──────┬──────┘
       │
       ▼
┌─────────────────┐
│ Needs_Action/   │ ← Email received
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│ In_Progress/    │ ← Processing
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│ Pending_Approval│ ← Draft created
└──────┬──────────┘
       │
   ┌───┴───┐
   │HUMAN  │
   │REVIEW │
   └───┬───┘
       │
   ┌───┴────┐
   │        │
   ▼        ▼
┌──────┐ ┌──────┐
│Approve│ │Reject│
└──┬───┘ └──┬───┘
   │        │
   ▼        ▼
┌──────┐ ┌──────┐
│Approved│ │Rejected│
└──┬───┘ └──┬───┘
   │        │
   ▼        ▼
┌──────┐ ┌──────┐
│SEND  │ │NOT   │
│Email │ │Sent  │
└──┬───┘ └──┬───┘
   │        │
   ▼        ▼
┌──────┐ ┌──────┐
│Done/ │ │Rejct/│
└──────┘ └──────┘
```

---

## ✅ Test Checklist

- [ ] Gmail Orchestrator running
- [ ] Email received in Needs_Action/
- [ ] Draft created in Pending_Approval/
- [ ] Human reviewed draft
- [ ] File moved to Approved/ (to send)
- [ ] OR File moved to Rejected/ (to reject)
- [ ] Email sent (if approved)
- [ ] File moved to Done/
- [ ] Action logged to Logs/

---

## 🆘 Troubleshooting

### **Email not sending after approval:**

**Check:**
1. Is file in `Approved/` folder?
2. Does file have `status: approved`?
3. Is orchestrator running?

**Solution:**
```bash
# Check orchestrator
tasklist | findstr python

# Restart orchestrator
start_gmail_orchestrator.bat

# Check logs
type AI_Employee_Vault\Logs\*.json
```

---

### **Draft not created:**

**Check:**
1. Is orchestrator running?
2. Is file in `Needs_Action/`?
3. Check file format

**Solution:**
```bash
# Restart orchestrator
taskkill /F /IM python.exe
start_gmail_orchestrator.bat
```

---

## 📞 Support

**Documentation:**
- `Employee.md` - Full architecture
- `GMAIL_ORCHESTRATOR_COMPLETE.md` - Complete guide
- `QUICK_START.md` - Quick reference

**Logs:**
- `AI_Employee_Vault/Logs/` - Activity logs

---

*Strict HITL Approval v1.0 - Silver Tier*
*No Email Sent Without Human Approval!*

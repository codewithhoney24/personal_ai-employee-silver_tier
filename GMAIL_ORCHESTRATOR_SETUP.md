# Gmail Watcher + Orchestrator - Complete Setup Guide

## ✅ Overview

**Complete AI Employee System** ab ready hai! Yeh guide Gmail Watcher aur Orchestrator ko run karne ka complete tarika batati hai.

---

## 🚀 Quick Start

### **Option 1: Start Complete System (Recommended)**
```bash
start_complete_system.bat
```
**Starts 4 services:**
1. Gmail Watcher
2. Orchestrator
3. Dashboard Updater
4. LinkedIn Watcher

---

### **Option 2: Start Individual Services**

#### **1. Gmail Watcher Only:**
```bash
start_gmail_watcher.bat
```
**Ya manually:**
```bash
python scripts\gmail_watcher.py AI_Employee_Vault 120
```

#### **2. Orchestrator Only:**
```bash
start_orchestrator.bat
```
**Ya manually:**
```bash
python scripts\orchestrator.py AI_Employee_Vault 10
```

#### **3. Dashboard Updater Only:**
```bash
start_dashboard_updates.bat
```
**Ya manually:**
```bash
python scripts\auto_update_dashboard.py
```

#### **4. LinkedIn + Gmail Watcher:**
```bash
start_linkedin_gmail_watcher.bat
```
**Ya manually:**
```bash
python scripts\linkedin_notifications_watcher.py
```

---

## 📁 Complete File Structure

```
Personal_AI_Employee/
├── scripts/
│   ├── gmail_watcher.py              # Gmail monitoring
│   ├── orchestrator.py               # Task processor
│   ├── auto_update_dashboard.py      # Dashboard updater
│   ├── linkedin_notifications_watcher.py  # LinkedIn watcher
│   ├── credentials.json              # Google API credentials
│   └── token.json                    # Auth token (auto-generated)
│
├── AI_Employee_Vault/
│   ├── Dashboard.md                  # Live dashboard (auto-updated)
│   ├── Business_Goals.md             # Business metrics source
│   ├── Needs_Action/                 # New tasks/emails
│   ├── In_Progress/                  # Currently processing
│   ├── Pending_Approval/             # Awaiting approval
│   ├── Approved/                     # Ready to execute
│   ├── Done/                         # Completed tasks
│   └── Logs/                         # Activity logs
│
└── Batch Files:
    ├── start_complete_system.bat     # Start ALL services
    ├── start_gmail_watcher.bat       # Gmail only
    ├── start_orchestrator.bat        # Orchestrator only
    ├── start_dashboard_updates.bat   # Dashboard only
    └── start_linkedin_gmail_watcher.bat  # LinkedIn + Gmail
```

---

## 🔧 Gmail Watcher Setup

### **Step 1: Install Dependencies**
```bash
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

### **Step 2: Download Google Credentials**

1. Go to: https://console.cloud.google.com/
2. Create new project: "AI Employee"
3. Enable Gmail API
4. Create OAuth 2.0 credentials (Desktop app)
5. Download `credentials.json`
6. Save to: `scripts/credentials.json`

### **Step 3: First-Time Authorization**
```bash
authorize_gmail.bat
```

**Process:**
1. Browser opens automatically
2. Sign in with Google account
3. Click "Allow"
4. `token.json` created in `scripts/` folder

### **Step 4: Start Gmail Watcher**
```bash
start_gmail_watcher.bat
```

**What it does:**
- Checks Gmail every 120 seconds
- Detects unread emails
- Creates action files in `Needs_Action/`
- Format: `EMAIL_[subject]_[timestamp].md`

---

## 🔄 Orchestrator Workflow

### **Folder Workflow:**
```
Inbox
  ↓
Needs_Action     ← New emails/tasks appear here
  ↓
In_Progress      ← Currently being processed
  ↓
Pending_Approval ← Awaiting human approval (HITL)
  ↓
Approved         ← Ready to execute
  ↓
Done             ← Completed tasks
```

### **What Orchestrator Does:**

1. **Watches Folders:**
   - `Needs_Action/` - New tasks
   - `Approved/` - Ready to execute
   - `Pending_Approval/` - Awaiting review

2. **Processes Tasks:**
   - Email responses
   - LinkedIn posts
   - Action execution

3. **Updates Dashboard:**
   - Recent activity log
   - Task counts
   - Status updates

4. **Logs Everything:**
   - Daily JSON logs
   - Activity tracking
   - Audit trail

---

## 📊 Dashboard Sections

### **1. Quick Stats**
```markdown
| Metric            | Value |
| ----------------- | ----- |
| Pending Tasks     | 4 |
| In Progress       | 1 |
| Awaiting Approval | 4 |
| Completed Today   | 9 |
```

### **2. 📧 Gmail Status**
```markdown
| Status | Count | Details |
|--------|-------|---------|
| **Pending** | 4 | Emails needing action |
| **In Progress** | 1 | Currently processing |
| **Awaiting Approval** | 4 | Waiting for review |
| **Auto-Replied Today** | 0 | Automatic responses |
| **Last Email** | No emails today | Received: N/A |
```

### **3. 💼 LinkedIn Status**
```markdown
| Status | Details |
|--------|---------|
| **Posts Today** | 0 |
| **Last Post** | No posts today |
| **Posted At** | N/A |
| **Status** | Ready |
| **Approval** | HITL Enabled |
```

### **4. 🎯 Business Overview** (from Business_Goals.md)
```markdown
| Metric | Target | Current | Status |
|--------|--------|---------|--------|
| **Monthly Revenue** | $10,000 | $4,500 | 45% |
| **AI Contribution** | 80% | 80% | ✅ On Track |
| **Client Response** | < 24 hours | 2 hours | ✅ Excellent |
| **Tasks/Week** | 20+ | 35 | ✅ Exceeded |
| **LinkedIn Posts/Week** | 3+ | 4 | ✅ On Track |
| **Subscriptions** | < $500 | $20/month | ✅ Under Budget |
```

---

## 🏃 Usage Examples

### **Start Complete System:**
```bash
start_complete_system.bat
```

**Opens 4 Windows:**
1. **Gmail Watcher** - Email monitoring
2. **Orchestrator** - Task processing
3. **Dashboard Updater** - Live stats
4. **LinkedIn Watcher** - Social media

**After 5 seconds:** Dashboard.md auto-opens

---

### **Test Gmail Watcher:**

1. **Start Gmail Watcher:**
   ```bash
   start_gmail_watcher.bat
   ```

2. **Send test email** to yourself from another account

3. **Wait 2 minutes**

4. **Check for action file:**
   ```bash
   dir AI_Employee_Vault\Needs_Action\EMAIL_*.md
   ```

5. **View dashboard:**
   ```bash
   type AI_Employee_Vault\Dashboard.md
   ```

---

### **Test Orchestrator:**

1. **Create test action file:**
   ```bash
   notepad AI_Employee_Vault\Needs_Action\TEST_001.md
   ```

2. **Add content:**
   ```markdown
   ---
   type: test
   priority: low
   status: pending
   ---

   # Test Task

   This is a test task for orchestrator.

   ## Actions
   - [ ] Process this task
   - [ ] Move to Done
   ```

3. **Save and wait 10 seconds**

4. **Check if moved to In_Progress/:**
   ```bash
   dir AI_Employee_Vault\In_Progress\TEST_*.md
   ```

---

## ⏰ Update Intervals

| Service | Interval | Purpose |
|---------|----------|---------|
| Gmail Watcher | 120 seconds | Check new emails |
| Orchestrator | 10 seconds | Process tasks |
| Dashboard Updater | 10 seconds | Update stats |
| LinkedIn Watcher | 300 seconds | Check notifications |

---

## 🛑 Stop Services

### **Stop All:**
```bash
taskkill /F /IM python.exe
```

### **Stop Individual:**
- Close the specific command window
- Or press `Ctrl+C` in that window

---

## 🔍 Troubleshooting

### **Error: "Credentials not found"**

**Solution:**
```bash
# Run authorization
authorize_gmail.bat

# Or manually download credentials.json
# from Google Cloud Console
```

---

### **Error: "Token expired"**

**Solution:**
```bash
# Delete old token
del scripts\token.json

# Re-authorize
authorize_gmail.bat
```

---

### **Gmail Watcher not detecting emails**

**Check:**
1. Are emails marked as **unread**?
2. Is Gmail API enabled?
3. Check logs: `AI_Employee_Vault\Logs\watcher_*.log`

**Solution:**
```bash
# Restart Gmail Watcher
taskkill /F /IM python.exe
start_gmail_watcher.bat
```

---

### **Orchestrator not processing tasks**

**Check:**
1. Is orchestrator running?
2. Are files in `Needs_Action/` folder?
3. Check file format (must have frontmatter)

**Solution:**
```bash
# Restart orchestrator
taskkill /F /IM python.exe
start_orchestrator.bat
```

---

### **Dashboard not updating**

**Check:**
1. Is `auto_update_dashboard.py` running?
2. Does `AI_Employee_Vault/` folder exist?
3. Is `Business_Goals.md` in correct location?

**Solution:**
```bash
# Restart dashboard updater
taskkill /F /IM python.exe
start_dashboard_updates.bat
```

---

## 📝 Logs Format

### **Location:**
```
AI_Employee_Vault/Logs/
├── 2026-03-08.json          # Daily activity log
├── watcher_2026-03-08.log   # Watcher logs
└── linkedin_notifications_2026-03-08.md
```

### **Example JSON Log:**
```json
[
  {
    "timestamp": "2026-03-08T10:30:00",
    "action_type": "email",
    "subject": "Client Inquiry",
    "from": "client@example.com",
    "status": "received"
  },
  {
    "timestamp": "2026-03-08T10:25:00",
    "action_type": "task_complete",
    "source": "TEST_001.md",
    "status": "done"
  }
]
```

---

## 🎯 Key Features

### ✅ **Gmail Watcher**
- Auto-detect unread emails
- Create action files
- Sanitize filenames (Windows-safe)
- Decode email bodies
- Log all activity

### ✅ **Orchestrator**
- Multi-folder monitoring
- Task workflow management
- Approval workflow (HITL)
- Auto-execute approved actions
- Dashboard updates
- Comprehensive logging

### ✅ **Dashboard Updater**
- Real-time stats (10s interval)
- Gmail status integration
- LinkedIn status integration
- Business metrics from Business_Goals.md
- Recent activity feed
- Auto-create log files

### ✅ **LinkedIn Watcher**
- Notification monitoring
- Gmail status integration
- Auto-update dashboard
- Activity logging

---

## 📈 Performance

| Metric | Value |
|--------|-------|
| Gmail Check | Every 120s |
| Orchestrator | Every 10s |
| Dashboard | Every 10s |
| LinkedIn | Every 300s |
| CPU Usage | < 5% total |
| Memory | ~200MB total |

---

## 🔐 Security

### **Credentials:**
- Never commit `credentials.json` or `token.json`
- Use environment variables for API keys
- Separate Google account for automation

### **Actions:**
- HITL (Human-in-the-loop) for sensitive actions
- Audit logging for all actions
- Dry-run mode available

---

## 📋 Quick Reference

```bash
# Start complete system
start_complete_system.bat

# Start individual services
start_gmail_watcher.bat
start_orchestrator.bat
start_dashboard_updates.bat
start_linkedin_gmail_watcher.bat

# Stop all services
taskkill /F /IM python.exe

# Check dashboard
type AI_Employee_Vault\Dashboard.md

# Check action files
dir AI_Employee_Vault\Needs_Action\*.md
dir AI_Employee_Vault\Approved\*.md
dir AI_Employee_Vault\Done\*.md

# Check logs
type AI_Employee_Vault\Logs\*.json
```

---

## ✅ Success Checklist

- [ ] Gmail Watcher running (checking every 2 min)
- [ ] Orchestrator running (processing every 10s)
- [ ] Dashboard updating (stats every 10s)
- [ ] LinkedIn Watcher running (every 5 min)
- [ ] Action files created in Needs_Action/
- [ ] Tasks moving through workflow
- [ ] Dashboard shows Gmail + LinkedIn + Business
- [ ] Logs being created in Logs/

---

## 🆘 Support

**Documentation:**
- `README_SILVER_TIER.md` - Silver Tier overview
- `GMAIL_SYSTEM_GUIDE.md` - Gmail setup
- `DASHBOARD_AUTO_UPDATE_GUIDE.md` - Dashboard guide
- `LINKEDIN_GMAIL_WATCHER_GUIDE.md` - LinkedIn watcher

**Logs:**
- `AI_Employee_Vault/Logs/` - Activity logs
- `AI_Employee_Vault/Dashboard.md` - Live status

**Contact:**
- Email: digitaldreamers18@gmail.com
- Vault: `AI_Employee_Vault/`

---

*Gmail Watcher + Orchestrator v2.0 - Silver Tier*
*Complete AI Employee System*
*For support, refer to README_SILVER_TIER.md*

# Dashboard Auto-Update System - Complete Guide

## ✅ Overview

Dashboard ab **automatically update** hota rahega har **10 seconds** mein with:
- 📧 **Gmail Status** - Emails pending, approval, auto-replied
- 💼 **LinkedIn Status** - Posts today, last post, status
- 🎯 **Business Metrics** - Revenue, tasks, response time (from Business_Goals.md)

---

## 🚀 Quick Start

### **Option 1: Start Dashboard Only**
```bash
start_dashboard_updates.bat
```
**What it does:**
- Updates Dashboard.md every 10 seconds
- Shows Gmail + LinkedIn + Business status
- Runs continuously until you close the window

---

### **Option 2: Start Complete System**
```bash
start_all_services.bat
```
**What it does:**
1. **Gmail Watcher** - Checks email every 2 minutes
2. **Dashboard Updater** - Updates every 10 seconds
3. **Orchestrator** - Processes tasks every 10 seconds

---

## 📊 Dashboard Sections

### **1. Quick Stats**
| Metric | Value |
|--------|-------|
| Pending Tasks | Real-time count from Needs_Action/ |
| In Progress | Real-time count from In_Progress/ |
| Awaiting Approval | Real-time count from Pending_Approval/ |
| Completed Today | Files moved to Done/ today |

---

### **2. 📧 Gmail Status**
| Status | Details |
|--------|---------|
| **Pending** | Emails needing action (from Needs_Action/) |
| **In Progress** | Currently processing (from In_Progress/) |
| **Awaiting Approval** | Waiting for human review (from Pending_Approval/) |
| **Auto-Replied Today** | Automatic responses sent |
| **Last Email** | Most recent email subject + received time |

**Data Source:** 
- Folder counts (Needs_Action/, In_Progress/, Pending_Approval/)
- Daily logs (AI_Employee_Vault/Logs/YYYY-MM-DD.json)

---

### **3. 💼 LinkedIn Status**
| Status | Details |
|--------|---------|
| **Posts Today** | Number of posts published today |
| **Last Post** | Subject of most recent post |
| **Posted At** | Timestamp of last post |
| **Status** | Ready / Posted / Error |
| **Approval** | HITL Enabled / Auto-Approve |

**Data Source:**
- Daily logs (AI_Employee_Vault/Logs/YYYY-MM-DD.json)
- Action type: `linkedin_post`

---

### **4. 🎯 Business Overview** (NEW!)
| Metric | Target | Current | Status |
|--------|--------|---------|--------|
| **Monthly Revenue** | $10,000 | $4,500 | 45% |
| **AI Contribution** | 80% | 80% | ✅ On Track |
| **Client Response** | < 24 hours | 2 hours | ✅ Excellent |
| **Tasks/Week** | 20+ | 35 | ✅ Exceeded |
| **LinkedIn Posts/Week** | 3+ | 4 | ✅ On Track |
| **Subscriptions** | < $500 | $20/month | ✅ Under Budget |

**Data Source:**
- `AI_Employee_Vault/Business_Goals.md` (auto-reads metrics)
- Regex parsing from markdown content

---

### **5. 📋 Recent Activity**
Live feed from logs showing:
- Email received
- LinkedIn posts
- Comments made
- Tasks completed
- Approvals executed

**Format:**
```
- [2026-03-08 10:30] Email: Client inquiry about pricing
- [2026-03-08 10:25] Linkedin Post: AI for business growth
- [2026-03-08 10:20] Comment: Auto-reply on notification
```

---

## 📁 Files Involved

### **Scripts:**
| File | Purpose |
|------|---------|
| `scripts/auto_update_dashboard.py` | Main dashboard updater |
| `scripts/gmail_watcher.py` | Gmail monitoring |
| `scripts/orchestrator.py` | Task processor |

### **Batch Files:**
| File | Purpose |
|------|---------|
| `start_dashboard_updates.bat` | Start dashboard only |
| `start_all_services.bat` | Start all 3 services |
| `authorize_gmail.bat` | First-time Gmail auth |

### **Data Files:**
| File | Purpose |
|------|---------|
| `AI_Employee_Vault/Dashboard.md` | Live dashboard (auto-updated) |
| `AI_Employee_Vault/Business_Goals.md` | Business metrics source |
| `AI_Employee_Vault/Logs/*.json` | Daily activity logs |

### **Vault Folders:**
```
AI_Employee_Vault/
├── Needs_Action/        # Pending emails/tasks
├── In_Progress/         # Currently processing
├── Pending_Approval/    # Awaiting human approval
├── Approved/            # Ready to execute
├── Done/                # Completed today
└── Logs/                # JSON activity logs
```

---

## 🔧 Configuration

### **Update Interval**

Default: **10 seconds**

To change:
```python
# In auto_update_dashboard.py, line ~370
time.sleep(10)  # Change to desired seconds
```

| Value | Use Case | CPU Usage |
|-------|----------|-----------|
| 5s | High frequency | Higher |
| 10s | Recommended | Low |
| 30s | Low priority | Minimal |

---

### **Business Metrics Source**

Metrics auto-read from `Business_Goals.md`:

```markdown
## Q1 2026 Objectives

### Revenue Target
- **Monthly goal**: $10,000
- **Current MTD**: $4,500 (45% achieved)
- **AI Employee Contribution**: Automating 80% of routine tasks

### Key Metrics to Track
| Metric | Target | Alert Threshold | Current |
|--------|--------|-----------------|---------|
| Client response time | < 24 hours | > 48 hours | ✅ 2 hours |
| Tasks completed/week | 20+ | < 10 | ✅ 35 |
| LinkedIn posts/week | 3+ | < 2 | ✅ 4 |
```

**Parsed Fields:**
- Monthly goal → `business['monthly_target']`
- Current MTD → `business['current_mtd']`
- Achievement % → `business['achievement']`
- AI contribution → `business['ai_contribution']`
- Client response → `business['client_response']`
- Tasks/week → `business['tasks_week']`
- LinkedIn posts/week → `business['linkedin_posts_week']`
- Subscriptions → `business['subscriptions']`

---

## 🏃 Usage Examples

### **Start Dashboard Updater:**
```bash
start_dashboard_updates.bat
```

**Expected Output:**
```
======================================================================
Auto Dashboard Updater - Silver Tier
======================================================================
Vault: C:\...\AI_Employee_Vault
Updating every 10 seconds...
======================================================================
[10:30:00] Dashboard updated: Gmail(Pending=4, Approval=4) | LinkedIn(Posted=0) | Business(45%) | Done=9
[10:30:10] Dashboard updated: Gmail(Pending=4, Approval=4) | LinkedIn(Posted=0) | Business(45%) | Done=9
[10:30:20] Dashboard updated: Gmail(Pending=4, Approval=4) | LinkedIn(Posted=0) | Business(45%) | Done=9
```

---

### **Start Complete System:**
```bash
start_all_services.bat
```

**Opens 3 Windows:**
1. **Gmail Watcher** - Checks email every 2 minutes
2. **Dashboard Updater** - Updates every 10 seconds
3. **Orchestrator** - Processes tasks every 10 seconds

**After 5 seconds:** Dashboard.md auto-opens in default editor

---

## 📊 Sample Dashboard Output

```markdown
---
last_updated: 2026-03-08T17:30:00.000000
status: active
tier: Silver Tier
---

# 📊 AI Employee Dashboard

## Quick Stats
| Metric            | Value |
| ----------------- | ----- |
| Pending Tasks     | 4 |
| In Progress       | 1 |
| Awaiting Approval | 4 |
| Completed Today   | 9 |

---

## 📧 Gmail Status
| Status | Count | Details |
|--------|-------|---------|
| **Pending** | 4 | Emails needing action |
| **In Progress** | 1 | Currently processing |
| **Awaiting Approval** | 4 | Waiting for human review |
| **Auto-Replied Today** | 0 | Automatic responses |
| **Last Email** | No emails today | Received: N/A |

---

## 💼 LinkedIn Status
| Status | Details |
|--------|---------|
| **Posts Today** | 0 |
| **Last Post** | No posts today |
| **Posted At** | N/A |
| **Status** | Ready |
| **Approval** | HITL Enabled |

---

## 🎯 Business Overview
| Metric | Target | Current | Status |
|--------|--------|---------|--------|
| **Monthly Revenue** | $10,000 | $4,500 | 45% |
| **AI Contribution** | 80% | 80% | ✅ On Track |
| **Client Response** | < 24 hours | 2 hours | ✅ Excellent |
| **Tasks/Week** | 20+ | 35 | ✅ Exceeded |
| **LinkedIn Posts/Week** | 3+ | 4 | ✅ On Track |
| **Subscriptions** | < $500 | $20/month | ✅ Under Budget |

---

## 📋 Recent Activity
- [2026-03-08 10:30] Email: Client inquiry
- [2026-03-08 10:25] Linkedin Post: AI growth

---

## 🏦 Bank Balance
> **Current Balance**: $0.00
> *Last updated: 2026-03-08 17:30*

---

*Generated by AI Employee v1.0 (Silver Tier)*
```

---

## 🛑 Stop Services

### **Stop Dashboard Only:**
- Close the command window running `auto_update_dashboard.py`
- Or press `Ctrl+C` in that window

---

### **Stop All Services:**
```bash
taskkill /F /IM python.exe
```

**Or:** Close all 3 command windows

---

## 🔍 Troubleshooting

### **Dashboard not updating**

**Check:**
1. Is `auto_update_dashboard.py` running?
2. Does `AI_Employee_Vault/` folder exist?
3. Is `Business_Goals.md` in correct location?

**Solution:**
```bash
# Restart dashboard
start_dashboard_updates.bat

# Check for errors in console
```

---

### **Business metrics showing defaults**

**Reason:** `Business_Goals.md` not found or format changed

**Solution:**
1. Ensure file exists: `AI_Employee_Vault/Business_Goals.md`
2. Check format matches expected markdown
3. Verify metrics are in tables with ✅ symbols

---

### **Gmail status not showing**

**Check:**
1. Is Gmail Watcher running?
2. Are emails in `Needs_Action/` folder?
3. Check logs: `AI_Employee_Vault/Logs/*.json`

**Solution:**
```bash
# Restart Gmail Watcher
python scripts/gmail_watcher.py AI_Employee_Vault 120
```

---

### **LinkedIn status not updating**

**Check:**
1. Are LinkedIn posts being logged?
2. Check logs: `AI_Employee_Vault/Logs/YYYY-MM-DD.json`
3. Verify `action_type: linkedin_post` in logs

**Solution:**
```bash
# Create a test LinkedIn post
python scripts/linkedin_auto_post_complete.py "test"
```

---

## 📝 Logs Format

**Location:** `AI_Employee_Vault/Logs/YYYY-MM-DD.json`

**Example Entry:**
```json
{
  "timestamp": "2026-03-08T10:30:00",
  "action_type": "email",
  "subject": "Client Inquiry",
  "from": "client@example.com",
  "status": "received"
}
```

**Action Types:**
- `email` - Email received
- `email_send` - Email sent
- `linkedin_post` - LinkedIn post published
- `linkedin_comment` - Comment on notification
- `task_complete` - Task moved to Done/
- `approval_execute` - Approval executed

---

## 🎯 Key Features

### ✅ **Real-Time Updates**
- Dashboard updates every 10 seconds
- No manual refresh needed
- Live activity feed

### ✅ **Multi-Source Data**
- Gmail: Folder counts + logs
- LinkedIn: Activity logs
- Business: Business_Goals.md parsing
- Tasks: Vault folder structure

### ✅ **Business Intelligence**
- Revenue tracking
- AI contribution metrics
- Response time monitoring
- Subscription audit

### ✅ **Zero Configuration**
- Auto-reads Business_Goals.md
- Auto-detects folder changes
- Auto-creates log files
- Default values if sources missing

---

## 📈 Performance

| Metric | Value |
|--------|-------|
| Update Interval | 10 seconds |
| CPU Usage | < 1% |
| Memory Usage | ~50MB |
| Disk I/O | Minimal (write every 10s) |
| Dashboard Size | ~3-5KB |

---

## 🔐 Security

### **No Credentials Stored**
- Dashboard updater doesn't access APIs
- Read-only access to vault files
- No external network calls

### **Safe File Operations**
- Only writes to `Dashboard.md`
- Only reads from `Business_Goals.md` and logs
- No deletion or modification of action files

---

## 📋 Quick Reference

```bash
# Start dashboard only
start_dashboard_updates.bat

# Start complete system
start_all_services.bat

# Start Gmail only
python scripts/gmail_watcher.py AI_Employee_Vault 120

# Start orchestrator only
python scripts/orchestrator.py AI_Employee_Vault 10

# Stop all
taskkill /F /IM python.exe

# View dashboard
type AI_Employee_Vault\Dashboard.md

# View logs
type AI_Employee_Vault\Logs\*.json
```

---

*Dashboard Auto-Update System v2.0 - Silver Tier*
*Updates: Gmail + LinkedIn + Business Metrics*
*For support, refer to README_SILVER_TIER.md*

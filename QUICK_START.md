# 🚀 Quick Start - AI Employee System

## One-Command Start

```bash
start_complete_system.bat
```

**This single command starts everything!**

---

## What Runs:

| Service | What It Does | Interval |
|---------|--------------|----------|
| 📧 **Gmail Watcher** | Checks email for new messages | Every 2 minutes |
| 🔄 **Orchestrator** | Processes tasks from folders | Every 10 seconds |
| 📊 **Dashboard Updater** | Updates live dashboard | Every 10 seconds |
| 💼 **LinkedIn Watcher** | Checks LinkedIn notifications | Every 5 minutes |

---

## Dashboard Shows:

- 📧 **Gmail Status** - Pending, In Progress, Approval
- 💼 **LinkedIn Status** - Posts, Last Post, Status
- 🎯 **Business Metrics** - Revenue from Business_Goals.md
- 📋 **Recent Activity** - Live feed
- 📊 **Quick Stats** - Tasks completed today

---

## First-Time Setup:

### 1. Install Python Dependencies
```bash
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib playwright
playwright install chrome
```

### 2. Authorize Gmail
```bash
authorize_gmail.bat
```

### 3. Start System
```bash
start_complete_system.bat
```

---

## Stop Services:

```bash
taskkill /F /IM python.exe
```

---

## Check Status:

```bash
# View Dashboard
type AI_Employee_Vault\Dashboard.md

# Check Action Files
dir AI_Employee_Vault\Needs_Action\*.md

# Check Logs
type AI_Employee_Vault\Logs\*.json
```

---

## Individual Services:

```bash
# Gmail only
start_gmail_watcher.bat

# Orchestrator only
start_orchestrator.bat

# Dashboard only
start_dashboard_updates.bat

# LinkedIn + Gmail
start_linkedin_gmail_watcher.bat
```

---

## Documentation:

| File | Purpose |
|------|---------|
| `GMAIL_ORCHESTRATOR_SETUP.md` | Complete setup guide |
| `GMAIL_SYSTEM_GUIDE.md` | Gmail configuration |
| `DASHBOARD_AUTO_UPDATE_GUIDE.md` | Dashboard details |
| `LINKEDIN_GMAIL_WATCHER_GUIDE.md` | LinkedIn watcher |
| `README_SILVER_TIER.md` | Silver Tier overview |

---

**Ready to go! 🎉**

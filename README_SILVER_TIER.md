# AI Employee - Silver Tier Setup Guide

Complete setup and automation guide for the Personal AI Employee Silver Tier.

## What is Silver Tier?

Silver Tier builds on Bronze Tier with advanced automation capabilities:

| Feature | Bronze | Silver |
|---------|--------|--------|
| **Watchers** | File System | Gmail + WhatsApp + File System |
| **Actions** | None | Email MCP + LinkedIn Auto-Poster |
| **Reasoning** | Manual | Plan Generator (Qwen Code) |
| **Approvals** | Basic | Full HITL Workflow |
| **Scheduling** | Manual | Windows Task Scheduler |
| **Time to Build** | 8-12 hours | 20-30 hours |

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    SILVER TIER ARCHITECTURE                     │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   PERCEPTION    │     │    REASONING    │     │     ACTION      │
│   (Watchers)    │────▶│   (Qwen Code)   │────▶│   (MCP Servers) │
│                 │     │                 │     │                 │
│ • Gmail         │     │ • Plan Generator│     │ • Email MCP     │
│ • WhatsApp      │     │ • Plan Analysis │     │ • LinkedIn Post │
│ • File System   │     │ • Approval Flag │     │ • Browser Auto  │
└─────────────────┘     └────────┬────────┘     └────────┬────────┘
                                 │                       │
                                 ▼                       ▼
                        ┌─────────────────────────────────────────┐
                        │      HITL Approval Workflow             │
                        │  Pending_Approval → Approved → Done     │
                        └─────────────────────────────────────────┘
```

## Prerequisites

### Software Requirements

```bash
# Python 3.13+
python --version

# Node.js v24+ (for MCP)
node --version

# Git (for version control)
git --version
```

### Python Dependencies

```bash
# Install all Silver Tier dependencies
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
pip install playwright
playwright install chromium
```

### Google Cloud Setup (For Gmail)

1. Go to https://console.cloud.google.com/
2. Create new project: "AI Employee"
3. Enable Gmail API
4. Create OAuth 2.0 credentials (Application type: Other)
5. Download `credentials.json` to `scripts/` folder

---

## Silver Tier Skills

### 1. Gmail Watcher Skill

**Purpose**: Monitor Gmail for new unread messages and create action files.

**Skill Location**: `.qwen/skills/gmail-watcher/SKILL.md`

**Setup**:

```bash
# 1. Install dependencies
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib

# 2. First-time authorization
python scripts/gmail_watcher.py AI_Employee_Vault

# Browser opens → Sign in → Grant permissions → token.json created
```

**Usage**:

```bash
# Start Gmail Watcher
python scripts/gmail_watcher.py AI_Employee_Vault

# With custom check interval (60 seconds)
python scripts/gmail_watcher.py AI_Employee_Vault "" 60
```

**Test**:
1. Send yourself an email with subject "Test"
2. Wait 2 minutes
3. Check `AI_Employee_Vault/Needs_Action/` for new action file

---

### 2. WhatsApp Watcher Skill

**Purpose**: Monitor WhatsApp Web for messages with keyword detection.

**Skill Location**: `.qwen/skills/whatsapp-watcher/SKILL.md`

**Setup**:

```bash
# 1. Install Playwright
pip install playwright
playwright install chromium

# 2. First-time login
python scripts/whatsapp_watcher.py AI_Employee_Vault

# Browser opens → Scan QR code with WhatsApp mobile app
```

**Monitored Keywords** (default):
- `urgent`, `asap`, `invoice`, `payment`, `help`, `emergency`

**Usage**:

```bash
# Start WhatsApp Watcher
python scripts/whatsapp_watcher.py AI_Employee_Vault

# With custom keywords
python scripts/whatsapp_watcher.py AI_Employee_Vault "buy,price,order"

# With custom interval (30 seconds)
python scripts/whatsapp_watcher.py AI_Employee_Vault "" 30
```

**Test**:
1. Send WhatsApp message with word "urgent" to yourself
2. Wait 1 minute
3. Check `AI_Employee_Vault/Needs_Action/` for action file

---

### 3. Email MCP Server Skill

**Purpose**: Send emails via Gmail API with approval workflow.

**Skill Location**: `.qwen/skills/email-mcp-server/SKILL.md`

**Setup**:

Uses same Google Cloud credentials as Gmail Watcher.

**Usage**:

```bash
# Start Email MCP Server
python scripts/email_mcp_server.py

# Send test email (from another terminal)
python scripts/mcp_client.py call -t send_email -p '{"to": "your@email.com", "subject": "Test", "body": "Hello from AI Employee!"}'
```

**Dry Run Mode** (for testing):

```bash
set DRY_RUN=true
python scripts/email_mcp_server.py
```

**Test**:
1. Start Email MCP Server
2. Run send_email command
3. Check your email inbox

---

### 4. LinkedIn Auto-Poster Skill

**Purpose**: Automatically post updates to LinkedIn for business promotion.

**Skill Location**: `.qwen/skills/linkedin-auto-poster/SKILL.md`

**Setup**:

```bash
# 1. Install Playwright (if not already done)
pip install playwright
playwright install chromium

# 2. First-time login
python scripts/linkedin_poster.py login

# Browser opens → Log in to LinkedIn → Session saved
```

**Usage**:

```bash
# Post immediately
python scripts/linkedin_poster.py post "Excited to announce our new AI product! #AI #Automation"

# Post with image
python scripts/linkedin_poster.py post "Office update!" --image path/to/image.jpg

# Schedule post (creates approval file)
python scripts/linkedin_poster.py schedule "Monday motivation" --time "2026-03-04 09:00"
```

**Test**:
1. Login to LinkedIn
2. Post test message
3. Check LinkedIn for your post

---

### 5. Plan Generator Skill

**Purpose**: Qwen Code reasoning loop that creates structured Plan.md files.

**Skill Location**: `.qwen/skills/plan-generator/SKILL.md`

**Usage**:

```bash
# Generate plans for all pending action files
python scripts/generate_plans.py AI_Employee_Vault

# Generate plan for specific file
qwen "Read AI_Employee_Vault/Needs_Action/EMAIL_*.md and create a detailed plan"
```

**Output**: Creates `Plans/PLAN_*.md` files with:
- Clear objectives
- Step-by-step tasks with checkboxes
- Approval requirements flagged
- Dependencies noted

**Test**:
1. Create action file in `Needs_Action/`
2. Run generate_plans.py
3. Check `Plans/` folder for generated plan

---

### 6. HITL Approval Workflow Skill

**Purpose**: Human-in-the-Loop approval for sensitive actions.

**Skill Location**: `.qwen/skills/hitl-approval-workflow/SKILL.md`

**Workflow**:

```
AI Creates → Pending_Approval/ → Human Reviews → Approved/ → Execute → Done/
                                         ↓
                                    Rejected/
```

**Usage**:

```bash
# List pending approvals
python scripts/approval_workflow.py list

# Create approval request
python scripts/approval_workflow.py create --type email --to test@example.com --subject "Test" --body "Hello"

# Execute approved actions
python scripts/approval_workflow.py execute

# Check expired approvals
python scripts/approval_workflow.py expired
```

**Approval Categories**:

| Action | Auto-Approve | Require Approval |
|--------|--------------|------------------|
| Email | Known contacts | New contacts, bulk sends |
| Payments | < $50 recurring | > $100, new payees |
| Social Media | Scheduled posts | Replies, DMs |
| Files | Create, read | Delete, move |

**Test**:
1. Create approval request
2. Review in `Pending_Approval/`
3. Move to `Approved/`
4. Run execute command

---

## Windows Task Scheduler Integration

Automate Silver Tier components to run on startup and on schedules.

### Create Scheduled Tasks

#### 1. Gmail Watcher (Every 2 minutes)

```powershell
# Open PowerShell as Administrator
$action = New-ScheduledTaskAction -Execute "python" -Argument "scripts/gmail_watcher.py AI_Employee_Vault" -WorkingDirectory "C:\Users\SYED COMPUTERS\Documents\GitHub\Personal_AI_Employee"
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 2)
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType S4U -RunLevel Highest
Register-ScheduledTask -TaskName "AI_Employee_Gmail_Watcher" -Action $action -Trigger $trigger -Principal $principal
```

#### 2. WhatsApp Watcher (Every 1 minute)

```powershell
$action = New-ScheduledTaskAction -Execute "python" -Argument "scripts/whatsapp_watcher.py AI_Employee_Vault" -WorkingDirectory "C:\Users\SYED COMPUTERS\Documents\GitHub\Personal_AI_Employee"
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 1)
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType S4U -RunLevel Highest
Register-ScheduledTask -TaskName "AI_Employee_WhatsApp_Watcher" -Action $action -Trigger $trigger -Principal $principal
```

#### 3. Orchestrator (Every 30 seconds)

```powershell
$action = New-ScheduledTaskAction -Execute "python" -Argument "scripts/orchestrator.py AI_Employee_Vault 30" -WorkingDirectory "C:\Users\SYED COMPUTERS\Documents\GitHub\Personal_AI_Employee"
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Seconds 30)
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType S4U -RunLevel Highest
Register-ScheduledTask -TaskName "AI_Employee_Orchestrator" -Action $action -Trigger $trigger -Principal $principal
```

#### 4. Plan Generator (Every 5 minutes)

```powershell
$action = New-ScheduledTaskAction -Execute "python" -Argument "scripts/generate_plans.py AI_Employee_Vault" -WorkingDirectory "C:\Users\SYED COMPUTERS\Documents\GitHub\Personal_AI_Employee"
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 5)
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType S4U -RunLevel Highest
Register-ScheduledTask -TaskName "AI_Employee_Plan_Generator" -Action $action -Trigger $trigger -Principal $principal
```

#### 5. Approval Executor (Every 1 minute)

```powershell
$action = New-ScheduledTaskAction -Execute "python" -Argument "scripts/approval_workflow.py execute" -WorkingDirectory "C:\Users\SYED COMPUTERS\Documents\GitHub\Personal_AI_Employee"
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 1)
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType S4U -RunLevel Highest
Register-ScheduledTask -TaskName "AI_Employee_Approval_Executor" -Action $action -Trigger $trigger -Principal $principal
```

### Manage Scheduled Tasks

```powershell
# View all AI Employee tasks
Get-ScheduledTask -TaskName "AI_Employee_*"

# View task status
Get-ScheduledTask -TaskName "AI_Employee_Gmail_Watcher" | Get-ScheduledTaskInfo

# Start a task manually
Start-ScheduledTask -TaskName "AI_Employee_Gmail_Watcher"

# Stop a task
Stop-ScheduledTask -TaskName "AI_Employee_Gmail_Watcher"

# Delete a task
Unregister-ScheduledTask -TaskName "AI_Employee_Gmail_Watcher" -Confirm
```

### Run at Startup

```powershell
# Create task that runs at user login
$action = New-ScheduledTaskAction -Execute "python" -Argument "scripts/orchestrator.py AI_Employee_Vault" -WorkingDirectory "C:\Users\SYED COMPUTERS\Documents\GitHub\Personal_AI_Employee"
$trigger = New-ScheduledTaskTrigger -AtLogon
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Highest
Register-ScheduledTask -TaskName "AI_Employee_Startup" -Action $action -Trigger $trigger -Principal $principal
```

---

## Complete Silver Tier Setup

### Step 1: Install Dependencies

```bash
cd "C:\Users\SYED COMPUTERS\Documents\GitHub\Personal_AI_Employee"

# Python dependencies
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib playwright
playwright install chromium
```

### Step 2: Configure Google Cloud

1. Download `credentials.json` from Google Cloud Console
2. Save to `scripts/credentials.json`
3. Run first-time auth:
   ```bash
   python scripts/gmail_watcher.py AI_Employee_Vault
   ```

### Step 3: Configure LinkedIn

```bash
python scripts/linkedin_poster.py login
```

### Step 4: Test Each Component

```bash
# Test Gmail Watcher
python scripts/gmail_watcher.py AI_Employee_Vault
# (Send test email, check for action file)

# Test WhatsApp Watcher
python scripts/whatsapp_watcher.py AI_Employee_Vault
# (Send WhatsApp with "urgent", check for action file)

# Test Email MCP
python scripts/email_mcp_server.py
# (In another terminal: python scripts/mcp_client.py call -t send_email ...)

# Test LinkedIn Poster
python scripts/linkedin_poster.py post "Test post from AI Employee Silver Tier"

# Test Plan Generator
python scripts/generate_plans.py AI_Employee_Vault

# Test Approval Workflow
python scripts/approval_workflow.py list
```

### Step 5: Set Up Task Scheduler

Run the PowerShell commands above to create scheduled tasks.

### Step 6: Start Full System

```bash
# Terminal 1: Orchestrator
python scripts/orchestrator.py AI_Employee_Vault 10

# Terminal 2: Gmail Watcher
python scripts/gmail_watcher.py AI_Employee_Vault 120

# Terminal 3: WhatsApp Watcher
python scripts/whatsapp_watcher.py AI_Employee_Vault 60

# Terminal 4: (Optional) Email MCP Server
python scripts/email_mcp_server.py
```

---

## Verification Checklist

### Silver Tier Verification

```bash
# Run verification script
python scripts/verify_silver_tier.py
```

**Expected Output**:
```
============================================================
Silver Tier Verification
============================================================
[OK] Gmail Watcher installed
[OK] WhatsApp Watcher installed
[OK] Email MCP Server installed
[OK] LinkedIn Auto-Poster installed
[OK] Plan Generator installed
[OK] HITL Approval Workflow installed
[OK] All dependencies installed
[OK] Google credentials configured
[OK] LinkedIn session saved
============================================================
Silver Tier Ready!
============================================================
```

### Manual Verification

| Component | Test | Expected Result |
|-----------|------|-----------------|
| Gmail Watcher | Send email | Action file in Needs_Action/ |
| WhatsApp Watcher | Send "urgent" message | Action file in Needs_Action/ |
| Email MCP | Send test email | Email received |
| LinkedIn Poster | Post test message | Post visible on LinkedIn |
| Plan Generator | Run generate_plans.py | Plan.md files created |
| Approval Workflow | Create approval | File in Pending_Approval/ |
| Orchestrator | Check Dashboard.md | Stats update every 10s |

---

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Gmail API error | Re-run authorization, check credentials.json |
| WhatsApp not detecting | Ensure logged in, check keywords |
| LinkedIn post fails | Re-login, check session folder |
| Plans not generating | Check action files exist in Needs_Action/ |
| Approvals not executing | Check orchestrator is running |
| Task Scheduler fails | Run as Administrator, check paths |

### Logs Location

```
AI_Employee_Vault/Logs/
├── orchestrator_20260301.log
├── watcher_20260301.log
├── gmail_20260301.log
├── linkedin_20260301.log
└── 2026-03-01.json (action log)
```

### Reset Components

```bash
# Reset Gmail auth
del scripts\token.json

# Reset WhatsApp session
rmdir /s /q scripts\whatsapp_session

# Reset LinkedIn session
rmdir /s /q scripts\linkedin_session

# Re-run first-time setup for each
```

---

## Next Steps (Gold Tier)

After mastering Silver Tier:

1. **Odoo Integration** - Accounting system via JSON-RPC
2. **Multiple MCP Servers** - Calendar, Slack, etc.
3. **Weekly CEO Briefing** - Auto-generated reports
4. **Error Recovery** - Graceful degradation
5. **Ralph Wiggum Loop** - Autonomous multi-step tasks
6. **Comprehensive Audit Logging** - Full action history

---

*Silver Tier Documentation v1.0*
*For questions, refer to Employee.md or Wednesday Research Meeting*

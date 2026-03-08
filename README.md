# Personal AI Employee - Complete Setup Guide

Build an autonomous AI employee that manages your personal and business affairs 24/7.

## Tiers Overview

| Tier | Features | Time | Status |
|------|----------|------|--------|
| **Bronze** | File System Watcher, Orchestrator, Dashboard | 8-12 hours | ✅ Complete |
| **Silver** | Gmail + WhatsApp Watchers, Email MCP, LinkedIn Poster, HITL Workflow, Task Scheduler | 20-30 hours | ✅ Complete |
| **Gold** | Odoo Integration, Multiple MCP Servers, CEO Briefing, Ralph Wiggum Loop | 40+ hours | 🔄 Coming Soon |
| **Platinum** | Cloud Deployment, Vault Sync, 24/7 Operation | 60+ hours | 🔄 Coming Soon |

---

## Quick Start

### Bronze Tier (Foundation)

```bash
# 1. Verify setup
python scripts/test_bronze_tier.py AI_Employee_Vault

# 2. Start orchestrator
python scripts/orchestrator.py AI_Employee_Vault

# 3. Drop a file in AI_Employee_Vault/Inbox/ to test
```

### Silver Tier (Full Automation)

```bash
# 1. Install dependencies
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib playwright
playwright install chromium

# 2. Verify installation
python scripts/verify_silver_tier.py

# 3. Set up Google Cloud (download credentials.json)
# 4. First-time auth for Gmail and LinkedIn
# 5. Set up Windows Task Scheduler
# 6. Start all watchers
```

See [README_SILVER_TIER.md](README_SILVER_TIER.md) for complete Silver Tier documentation.

---

## Bronze Tier Documentation

## Prerequisites

- Python 3.8 or higher
- Basic command line knowledge
- 10 minutes to set up

## Quick Start

### Step 1: Verify Python Installation

```bash
python --version
```

Should return Python 3.8 or higher.

### Step 2: Run the Test Suite

Verify everything is set up correctly:

```bash
cd Personal_AI_Employee
python scripts/test_bronze_tier.py AI_Employee_Vault
```

Expected output: `Total: 6/6 tests passed`

### Step 3: Start the Orchestrator

Open a terminal and run:

```bash
cd Personal_AI_Employee
python scripts/orchestrator.py AI_Employee_Vault
```

Keep this terminal running - the orchestrator will continuously monitor for tasks.

### Step 4: Test the System

**Option A: Drop a file for processing**

1. Copy any file (PDF, image, document) to `AI_Employee_Vault/Inbox/`
2. The Filesystem Watcher will detect it
3. An action file will be created in `AI_Employee_Vault/Needs_Action/`
4. The Orchestrator will process it and move it to `/Done`

**Option B: Use existing sample files**

Sample action files are already in `AI_Employee_Vault/Needs_Action/`:
- `EMAIL_sample_001.md` - Sample email processing task
- `FILE_quarterly_report_*.md` - Sample file drop task

Watch the orchestrator process these automatically.

## Folder Structure

```
AI_Employee_Vault/
├── Dashboard.md           # Real-time status dashboard
├── Company_Handbook.md    # Rules of engagement
├── Business_Goals.md      # Objectives and metrics
├── Inbox/                 # Drop zone for files
├── Needs_Action/          # Pending tasks
├── Done/                  # Completed tasks
├── Pending_Approval/      # Awaiting human approval
├── Approved/              # Approved for execution
├── Rejected/              # Rejected actions
├── Logs/                  # Daily logs
├── Plans/                 # Task plans
└── In_Progress/           # Currently being worked on
```

## Running the Components

### Orchestrator (Required)

The master process that watches for and processes action files.

```bash
# Basic usage
python scripts/orchestrator.py AI_Employee_Vault

# With custom check interval (5 seconds)
python scripts/orchestrator.py AI_Employee_Vault 5

# With absolute path
python scripts/orchestrator.py C:/Users/YourName/Documents/MyVault
```

### Filesystem Watcher (Optional)

Monitors the Inbox folder for new file drops.

```bash
# Basic usage
python scripts/filesystem_watcher.py AI_Employee_Vault

# With custom check interval (2 seconds - very responsive)
python scripts/filesystem_watcher.py AI_Employee_Vault 2
```

### Running Both Simultaneously

Open **two terminals**:

**Terminal 1 - Orchestrator:**
```bash
python scripts/orchestrator.py AI_Employee_Vault
```

**Terminal 2 - Filesystem Watcher:**
```bash
python scripts/filesystem_watcher.py AI_Employee_Vault
```

## Creating Action Files

Action files are Markdown files with YAML frontmatter:

```markdown
---
type: email
from: client@example.com
subject: Project Update
received: 2026-03-01T10:30:00Z
priority: high
status: pending
---

## Email Content

Client is requesting a project update...

## Suggested Actions
- [ ] Review project status
- [ ] Prepare update document
- [ ] Send response
- [ ] Move to /Done when complete
```

### Action File Types

| Type | Description | Example |
|------|-------------|---------|
| `email` | Email to process | Reply, forward, archive |
| `file_drop` | File dropped for processing | Summarize, analyze |
| `manual_task` | Manually created task | Any custom action |
| `approval_request` | Requires human approval | Payments, sends |

## Approval Workflow

For sensitive actions (payments, important emails):

1. Create file in `Pending_Approval/`
2. Human reviews the file
3. Move to `Approved/` to execute
4. Orchestrator processes and moves to `Done/`

Example approval file:

```markdown
---
type: approval_request
action: payment
amount: 150.00
recipient: Web Hosting Co.
status: pending
---

## Payment Details
- Amount: $150.00
- To: Web Hosting Co.
- Reference: Invoice #123

## To Approve
Move this file to /Approved folder.
```

## Logs

Logs are stored in `AI_Employee_Vault/Logs/`:

| File | Description |
|------|-------------|
| `orchestrator_YYYYMMDD.log` | Daily orchestrator logs |
| `watcher_YYYYMMDD.log` | Daily watcher logs |
| `YYYY-MM-DD.json` | Action log (JSON format) |

## Troubleshooting

### Orchestrator won't start
- Check Python version: `python --version`
- Ensure vault path exists
- Check for permission issues

### Files not being detected
- Ensure Filesystem Watcher is running
- Check the `Inbox` folder path
- Verify file isn't a `.md` file (those are skipped)

### Dashboard not updating
- Check orchestrator logs in `Logs/` folder
- Ensure orchestrator has write permissions
- Verify dashboard file isn't locked

### Import errors
- Ensure you're running from the project directory
- Check that all script files exist in `scripts/` folder

## Testing Workflow

Here's a complete test workflow:

```bash
# 1. Run tests
python scripts/test_bronze_tier.py AI_Employee_Vault

# 2. Start orchestrator (Terminal 1)
python scripts/orchestrator.py AI_Employee_Vault

# 3. Drop a test file (Terminal 2)
echo "Test content" > AI_Employee_Vault/Inbox/test.txt

# 4. Watch orchestrator process the file
# Check AI_Employee_Vault/Done/ for processed file
# Check AI_Employee_Vault/Dashboard.md for updated activity
```

## Next Steps (Silver Tier)

After mastering Bronze Tier, add:

- [ ] Gmail Watcher - Monitor email
- [ ] WhatsApp Watcher - Monitor messages (Playwright)
- [ ] MCP Servers - External actions (email, browser)
- [ ] Qwen Code Integration - AI reasoning
- [ ] Human-in-the-Loop Approval Workflow

## Architecture Overview

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  File Drop      │────▶│  Filesystem     │────▶│  Needs_Action/  │
│  (Inbox/)       │     │  Watcher        │     │  (Action Files) │
└─────────────────┘     └─────────────────┘     └────────┬────────┘
                                                         │
                                                         ▼
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  Dashboard.md   │◀────│  Orchestrator   │◀────│  Process &      │
│  (Updated)      │     │  (Master)       │     │  Log Action     │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

## Reference

Based on the Personal AI Employee Hackathon specification in `Employee.md`.

---

*AI Employee v0.1 - Bronze Tier*
*For questions, refer to Employee.md or the Wednesday Research Meeting*
#   p e r s o n a l _ a i - e m p l o y e e - s i l v e r _ t i e r  
 
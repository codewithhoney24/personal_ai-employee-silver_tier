---
name: hitl-approval-workflow
description: |
  Human-in-the-Loop approval workflow for sensitive actions. Before executing
  sensitive operations (payments, emails, social posts), the AI creates an
  approval request file. Human reviews and moves file to Approved/ or Rejected/.
  Orchestrator executes only approved actions.
---

# HITL Approval Workflow Skill

Human-in-the-Loop approval system for sensitive AI actions.

## Overview

The HITL workflow ensures humans review and approve sensitive actions before execution:

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  AI Action      │────▶│  Approval File  │────▶│  Human Review   │
│  Request        │     │  (Pending_      │     │  (Read &        │
│                 │     │   Approval/)    │     │   Decide)       │
└─────────────────┘     └─────────────────┘     └────────┬────────┘
                                                         │
                                          ┌──────────────┴──────────────┐
                                          ▼                             ▼
                                   ┌─────────────┐              ┌─────────────┐
                                   │  Approved/  │              │  Rejected/  │
                                   │  (Execute)  │              │  (Skip)     │
                                   └──────┬──────┘              └─────────────┘
                                          │
                                          ▼
                                   ┌─────────────────┐
                                   │  Execute Action │
                                   │  Log & Archive  │
                                   └─────────────────┘
```

## Approval Categories

| Category | Auto-Approve | Require Approval |
|----------|--------------|------------------|
| **Email** | Known contacts, simple replies | New contacts, bulk sends (>5) |
| **Payments** | < $50 recurring | > $100, new payees |
| **Social Media** | Scheduled posts | Replies, DMs, unscheduled |
| **File Operations** | Create, read | Delete, move outside vault |

## Usage

### Creating Approval Request

When AI determines approval is needed:

```markdown
---
type: approval_request
action: send_email
to: client@example.com
subject: Invoice #123
amount: 500.00
created: 2026-03-01T10:30:00Z
expires: 2026-03-02T10:30:00Z
status: pending
---

# Approval Request: Send Email

## Action Details
- **Action**: Send email
- **To**: client@example.com
- **Subject**: Invoice #123
- **Amount**: $500.00

## Email Content
```
Dear Client,

Please find attached your invoice for January 2026.

Best regards,
Your Company
```

## Why Approval Required
Payment-related email requires approval per Company Handbook.

## To Approve
Move this file to `/Approved` folder.

## To Reject
Move this file to `/Rejected` folder with a comment.

---
*Created by AI Employee - Requires Human Approval*
```

### Human Review Process

#### Step 1: Check Pending Approvals

```bash
# List pending approvals
dir AI_Employee_Vault\Pending_Approval\
```

#### Step 2: Review Content

Open the approval file and review:
- Action type and details
- Recipients/amounts
- Content (email body, post text)
- Reason for approval

#### Step 3: Make Decision

**To Approve:**
```bash
move AI_Employee_Vault\Pending_Approval\APPROVAL_*.md AI_Employee_Vault\Approved\
```

**To Reject:**
```bash
# Add rejection reason
echo "## Rejection Reason: Not approved at this time" >> APPROVAL_*.md
move AI_Employee_Vault\Pending_Approval\APPROVAL_*.md AI_Employee_Vault\Rejected\
```

### Orchestrator Execution

Orchestrator monitors `Approved/` folder:

```python
# In orchestrator.py
def check_approved(self):
    approved_files = list(self.approved.glob('*.md'))
    
    for filepath in approved_files:
        self.execute_approved_action(filepath)
        # Move to Done after execution
        shutil.move(str(filepath), str(self.done / filepath.name))
```

## Approval File Templates

### Email Approval

```markdown
---
type: approval_request
action: send_email
to: boss@company.com
cc: team@company.com
subject: Weekly Status Report
created: 2026-03-01T15:00:00Z
status: pending
---

# Approval Request: Send Email

## Details
- **To**: boss@company.com
- **CC**: team@company.com
- **Subject**: Weekly Status Report

## Content
Hi Team,

Here's the weekly status update:
- Completed: Feature A, Feature B
- In Progress: Feature C
- Blocked: Waiting on API access

Best,
AI Employee

## Approval Reason
Bulk email (multiple recipients) requires approval.

---
*Move to /Approved to send, /Rejected to cancel*
```

### Payment Approval

```markdown
---
type: approval_request
action: payment
amount: 1500.00
recipient: Web Hosting Co.
bank_account: XXXX-5678
invoice_number: WH-2026-03
due_date: 2026-03-15
created: 2026-03-01T09:00:00Z
status: pending
---

# Approval Request: Payment

## Payment Details
- **Amount**: $1,500.00
- **Recipient**: Web Hosting Co.
- **Bank**: XXXX-5678
- **Invoice**: WH-2026-03
- **Due**: March 15, 2026

## Description
Monthly hosting service payment. Recurring vendor.

## Approval Reason
Payment > $100 requires approval per Company Handbook.

---
*Move to /Approved to pay, /Rejected to cancel*
```

### Social Media Approval

```markdown
---
type: approval_request
action: linkedin_post
platform: LinkedIn
scheduled_time: 2026-03-02T09:00:00Z
created: 2026-03-01T14:00:00Z
status: pending
---

# Approval Request: LinkedIn Post

## Post Details
- **Platform**: LinkedIn
- **Scheduled**: March 2, 2026 at 9:00 AM

## Content
🚀 Excited to announce our new AI Employee product!

Tired of manual data entry? Our AI automation:
✅ Processes emails automatically
✅ Responds to WhatsApp messages
✅ Generates reports instantly

Learn more: [link]

#AI #Automation #Productivity

## Approval Reason
Social media posts require approval before posting.

---
*Move to /Approved to schedule, /Rejected to cancel*
```

## Configuration

### Approval Thresholds

Edit `Company_Handbook.md` to customize:

```markdown
## Financial Rules

### Payments
| Amount | Action |
|--------|--------|
| < $50 (recurring) | Auto-approve if payee exists |
| < $100 (one-time) | Auto-approve if payee exists |
| > $100 | Always require approval |
| New payee | Always require approval |
```

### Expiration Settings

Approval requests can expire:

```markdown
---
expires: 2026-03-02T10:30:00Z  # 24 hours from creation
---
```

Expired approvals require re-creation.

## Workflow Examples

### Example 1: Email Response

1. Gmail Watcher detects: "Send invoice please"
2. Qwen Code drafts response
3. Creates approval file in `Pending_Approval/`
4. Human reviews, moves to `Approved/`
5. Email MCP sends email
6. Orchestrator logs and moves to `Done/`

### Example 2: Payment Processing

1. Invoice received via email
2. Qwen Code extracts payment details
3. Creates payment approval file
4. Human reviews amount and vendor
5. Moves to `Approved/`
6. Payment executed via MCP
7. Logged in accounting

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Approvals not executing | Check orchestrator is running |
| Files not moving | Check file permissions |
| Wrong action executed | Review approval file content |
| Expired approvals | Re-create approval request |

## Best Practices

### For Humans

- Review approvals daily
- Add rejection reasons for feedback
- Set up notifications for urgent approvals
- Archive old approvals monthly

### For AI

- Always flag sensitive actions
- Provide clear context in approval files
- Include all relevant details
- Set reasonable expiration times

## Security Notes

- Approval files contain sensitive data
- Restrict access to vault folders
- Log all approval decisions
- Audit trail in `Logs/` folder

## Next Steps

After setting up HITL Workflow:

1. ✅ Test with email approval
2. ✅ Test with payment approval
3. ✅ Verify orchestrator executes
4. ✅ Check logging works
5. ➡️ Update README with full documentation

---

*HITL Approval Workflow v1.0 - Silver Tier Skill*

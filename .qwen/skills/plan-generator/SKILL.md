---
name: plan-generator
description: |
  Qwen Code reasoning loop that analyzes action files and creates structured
  Plan.md files with step-by-step tasks. Uses AI reasoning to break down
  complex tasks into manageable checkboxes with dependencies and priorities.
---

# Plan Generator Skill

Generate structured plans from action files using Qwen Code reasoning.

## Overview

The Plan Generator skill enables Qwen Code to:
- Read action files from `/Needs_Action/`
- Analyze the task requirements
- Create structured `Plan.md` files with steps
- Track progress with checkboxes
- Update dashboard with plan status

## How It Works

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  Action File    │────▶│  Qwen Code      │────▶│  Plan.md        │
│  (Needs_Action) │     │  (Reasoning)    │     │  (Plans/)       │
└─────────────────┘     └─────────────────┘     └─────────────────┘
                               │
                               ▼
                        ┌─────────────────┐
                        │  Company        │
                        │  Handbook       │
                        │  (Rules)        │
                        └─────────────────┘
```

## Usage

### Generate Plan for Single Task

```bash
# Using Qwen Code CLI
qwen "Read AI_Employee_Vault/Needs_Action/EMAIL_sample_001.md and create a plan"
```

### Generate Plans for All Pending Tasks

```bash
python scripts/generate_plans.py AI_Employee_Vault
```

### Plan Template

Generated plans follow this structure:

```markdown
---
created: 2026-03-01T10:30:00Z
status: in_progress
task_type: email_response
priority: high
source_file: EMAIL_sample_001.md
---

# Plan: Respond to Invoice Request

## Objective
Generate and send January 2026 invoice to client

## Source
- Original request: `EMAIL_sample_001.md` in /Needs_Action

## Steps
- [x] Identify client email address
- [x] Determine service period
- [ ] Calculate amount based on services
- [ ] Generate invoice PDF
  - [ ] Include company details
  - [ ] Include client details
  - [ ] Add payment terms (Net 15)
- [ ] Send invoice via email
  - [ ] Attach PDF
  - [ ] Write professional email
  - [ ] **REQUIRES APPROVAL**
- [ ] Log transaction in accounting
- [ ] Move original email to /Done

## Approval Required
Email send requires human approval per Company_Handbook.

## Notes
- Client requesting for accounting records
- Invoice format: INV-2026-001
- Payment terms: Net 15 days
```

## Qwen Code Prompt Template

Use this prompt pattern for plan generation:

```
You are an AI Employee assistant. Analyze the task and create a plan.

Task: [Read from action file]

Rules (from Company_Handbook):
- Payments over $100 require approval
- Emails to new contacts require approval
- All actions must be logged

Create a Plan.md with:
1. Clear objective
2. Step-by-step tasks with checkboxes
3. Approval requirements flagged
4. Dependencies noted
5. Estimated completion time
```

## Integration with Orchestrator

The orchestrator can trigger plan generation:

```python
# In orchestrator.py
def process_action_file(self, file_path: Path):
    # Read action file
    content = file_path.read_text()
    
    # Generate plan using Qwen Code
    plan_content = self.generate_plan_with_qwen(content)
    
    # Save plan
    plan_path = self.plans / f'PLAN_{file_path.stem}.md'
    plan_path.write_text(plan_content)
    
    # Update dashboard
    self.update_dashboard()
```

## Plan Status Tracking

Plans track progress with status:

| Status | Description |
|--------|-------------|
| `pending` | Plan created, not started |
| `in_progress` | Working on steps |
| `blocked` | Waiting for approval |
| `completed` | All steps done |

## Approval Integration

Plans flag steps requiring approval:

```markdown
## Steps
- [ ] Draft email response
- [ ] **APPROVAL REQUIRED**: Send email
  - Move to /Pending_Approval/
  - Wait for human approval
- [ ] Log action
```

## Examples

### Example 1: Email Response Plan

```markdown
---
created: 2026-03-01T10:30:00Z
status: in_progress
task_type: email_response
priority: high
---

# Plan: Reply to Client Inquiry

## Objective
Respond to client's product inquiry

## Steps
- [x] Read and understand email
- [x] Identify product mentioned
- [ ] Gather product information
- [ ] Draft response
- [ ] **APPROVAL**: Review response
- [ ] Send email
- [ ] Log in CRM
```

### Example 2: Payment Plan

```markdown
---
created: 2026-03-01T11:00:00Z
status: blocked
task_type: payment
priority: high
amount: 500.00
---

# Plan: Process Vendor Payment

## Objective
Pay monthly hosting invoice

## Steps
- [x] Verify invoice amount ($500)
- [x] Check vendor in system
- [ ] **APPROVAL REQUIRED**: Payment > $100
- [ ] Execute payment
- [ ] Log in accounting
- [ ] File receipt
```

## Best Practices

### Plan Quality

✅ **Good Plans:**
- Clear, actionable steps
- Dependencies noted
- Approval requirements flagged
- Estimated time for each step

❌ **Bad Plans:**
- Vague steps ("Do stuff")
- No approval flags
- Missing dependencies
- No clear objective

### Step Granularity

- Each step should take 5-30 minutes
- Complex steps get sub-steps
- Approval steps clearly marked
- Dependencies noted

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Plans not generated | Check Qwen Code is installed and configured |
| Plans too vague | Improve prompt template with specific rules |
| Missing approval flags | Update Company_Handbook rules |
| Plans not updating | Check file permissions on Plans/ folder |

## Next Steps

After setting up Plan Generator:

1. ✅ Test with sample action file
2. ✅ Verify plan structure
3. ✅ Check approval flags work
4. ➡️ Set up HITL Approval Workflow
5. ➡️ Configure Ralph Wiggum loop

---

*Plan Generator v1.0 - Silver Tier Skill*
*Uses Qwen Code for AI reasoning*

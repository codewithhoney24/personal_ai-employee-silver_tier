# LinkedIn Silver Tier - Complete System

**Employee.md Compliant** - Silver Tier Implementation

## Features

✅ **Post Creation with AI**
- User se topic poocho
- AI post likhta hai
- Browser mein preview
- Approve/Reject → Post ho jaye

✅ **Notification Handling**
- Notifications fetch karo
- User ko dikhao (1, 2, 3...)
- User select kare konsi ka reply karna hai
- AI reply generate karo
- Auto comment → Done

✅ **Watcher Mode**
- Background monitoring
- Continuous notification fetching
- Auto-create action files

✅ **Dashboard Updates**
- Real-time status
- Pending actions count
- Recent activity log

## Architecture (Employee.md)

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Perception    │     │   Reasoning     │     │    Action       │
│   (Watcher)     │────▶│   (Orchestrator)│────▶│   (Browser)     │
│ - Notifications │     │ - Menu System   │     │ - Post Create   │
│ - Fetch Cards   │     │ - User Select   │     │ - Comment Post  │
└─────────────────┘     └─────────────────┘     └─────────────────┘
                               │
                               ▼
                        ┌─────────────────┐
                        │   Dashboard     │
                        │   (Obsidian)    │
                        │ - Status        │
                        │ - Activity Log  │
                        └─────────────────┘
```

## Folder Structure

```
AI_Employee_Vault/
├── Needs_Action/LinkedIn/    # New notifications (pending)
├── Approved/LinkedIn/         # Approved actions
├── Done/LinkedIn/             # Completed posts/comments
├── Rejected/                  # Rejected posts
├── Logs/                      # Activity logs
└── Dashboard.md               # Real-time status
```

## Usage

### Quick Start
```bash
# Double-click this file or run:
LINKEDIN_ORCHESTRATOR.bat

# Or directly:
python linkedin_orchestrator.py
```

### Main Menu Options

**1. Create & Post**
```
Topic enter karo → AI post likhta hai → Browser open hota hai → 
Preview dekho → 1=Approve ya 2=Reject → Post publish/reject hoti hai
```

**2. Handle Notifications**
```
Notifications fetch hote hain → List dikhti hai (1, 2, 3...) → 
Number select karo → AI reply generate hota hai → 
1=Post ya 2=Skip → Comment post hota hai
```

**3. Start Watcher**
```
Background mein continuous monitoring start hoti hai
Har X seconds mein notifications check karta hai
Action files create karta hai Needs_Action folder mein
Ctrl+C se stop karo
```

**4. View Dashboard**
```
Current status dikhta hai:
- Pending actions count
- Done today count
- Recent activity log
```

## Workflow Examples

### Example 1: Create Post
```
[SELECT] Option (1-5): 1

[INPUT] Topic for post: AI in business

[OK] AI POST:
======================================================================
[OK] **The Future of AI in Business**

AI is transforming how we work...

#AI #Business #Technology
======================================================================

[DECISION] 1=Approve / 2=Reject: 1

[OK] POST PUBLISHED!
```

### Example 2: Reply to Notification
```
[SELECT] Option (1-5): 2

NOTIFICATIONS (Enter number to reply):
======================================================================

  [1] COMMENT
      Katheline Jean-Pierre MSc commented on Arslan Iqbal's post...
      URL: https://www.linkedin.com/feed/update/urn:li:activity:7436...

  [2] REACTION
      People are engaging with Saad Afridi's post...

======================================================================
  0 --> Skip all
  1,2,3... --> Select notification

[SELECT] Notification number (0 to exit): 1

======================================================================
[OK] AI REPLY for #1:
======================================================================
   Thank you for your thoughtful comment!

[DECISION]: 1

[OK] COMMENT POSTED!
```

## Silver Tier Compliance

| Requirement | Status | Implementation |
|-------------|--------|----------------|
| Watcher Scripts | ✅ | `run_watcher()` function |
| Auto Post on LinkedIn | ✅ | Workflow 1: Create & Post |
| Auto-Comment | ✅ | Workflow 2: Notification Handler |
| Reply to Comments | ✅ | Notification selection (1,2,3...) |
| Qwen Reasoning | ✅ | Orchestrator menu system |
| HITL Approval | ✅ | Approve/Reject at each step |
| Obsidian Integration | ✅ | Dashboard.md, Needs_Action folder |
| Scheduling | ✅ | Watcher with configurable interval |

## API Requirements

`.env` file mein ye add karo:
```
GOOGLE_API_KEY=your_gemini_api_key
```

## Dependencies

```bash
pip install playwright google-genai python-dotenv
playwright install chromium
```

## Troubleshooting

### Chrome Launch Error
```
Solution: Close all Chrome windows
Run: taskkill /F /IM chrome.exe
Then run script again
```

### Login Issue
```
Browser open hoga → LinkedIn login page ayega →
Email/Password enter karo → Sign in click karo →
Automatically feed page khulega
```

### API Rate Limit
```
AI error aa raha hai to 3 seconds wait karo
Automatic retry built-in hai
```

## Files Created

| File | Purpose |
|------|---------|
| `linkedin_orchestrator.py` | Main orchestrator script |
| `LINKEDIN_ORCHESTRATOR.bat` | Windows batch launcher |
| `AI_Employee_Vault/Dashboard.md` | Real-time status |
| `AI_Employee_Vault/Logs/linkedin_YYYY-MM-DD.log` | Activity logs |

## Next Steps (Gold Tier)

- [ ] Add Facebook/Instagram integration
- [ ] Add Twitter (X) posting
- [ ] Odoo accounting integration
- [ ] Weekly CEO Briefing generation
- [ ] Error recovery & retry logic

---

**Built according to Employee.md Silver Tier specifications**

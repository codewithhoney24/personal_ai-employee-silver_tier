---
name: email-mcp-server
description: |
  Send emails via Gmail API. This MCP (Model Context Protocol) server enables
  Qwen Code to send emails, draft replies, and manage Gmail. Supports attachments,
  HTML content, and human-in-the-loop approval workflow.
---

# Email MCP Server Skill

Send emails programmatically via Gmail API with approval workflow.

## Prerequisites

### 1. Install Python Dependencies

```bash
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

### 2. Set Up Google Cloud (Same as Gmail Watcher)

Uses same credentials as Gmail Watcher:

1. Go to https://console.cloud.google.com/
2. Enable Gmail API
3. Create OAuth 2.0 credentials
4. Download `credentials.json` to `scripts/` folder

## Server Lifecycle

### Start Email MCP Server

```bash
# Start the server
python scripts/email_mcp_server.py

# Server runs on localhost:5000 by default
```

### Stop Email MCP Server

Press `Ctrl+C` or run:

```bash
taskkill /F /IM python.exe
```

## Tools Available

The Email MCP Server exposes these tools:

| Tool | Description | Parameters |
|------|-------------|------------|
| `send_email` | Send an email | to, subject, body, cc, bcc, attachments |
| `draft_email` | Create draft (for approval) | to, subject, body |
| `list_emails` | List recent emails | max_results, query |
| `mark_read` | Mark email as read | message_id |

## Usage Examples

### Send Simple Email

```bash
python scripts/mcp_client.py call -t send_email -p '{
  "to": "client@example.com",
  "subject": "Invoice #123",
  "body": "Please find attached your invoice."
}'
```

### Send Email with Attachment

```bash
python scripts/mcp_client.py call -t send_email -p '{
  "to": "boss@company.com",
  "subject": "Weekly Report",
  "body": "Attached is the weekly report.",
  "attachments": ["C:/reports/weekly.pdf"]
}'
```

### Create Draft for Approval

```bash
python scripts/mcp_client.py call -t draft_email -p '{
  "to": "client@example.com",
  "subject": "Re: Invoice Request",
  "body": "Hi, I will send the invoice shortly."
}'
```

## Integration with Qwen Code

Configure in Qwen Code settings:

```json
{
  "mcpServers": {
    "email": {
      "command": "python",
      "args": ["scripts/email_mcp_server.py"],
      "cwd": "C:/Users/.../Personal_AI_Employee"
    }
  }
}
```

## Human-in-the-Loop Workflow

For sensitive emails, use the approval workflow:

### Step 1: Qwen Creates Approval File

```markdown
---
type: approval_request
action: send_email
to: client@example.com
subject: Invoice #123
created: 2026-03-01T10:30:00Z
status: pending
---

## Email Details
- **To**: client@example.com
- **Subject**: Invoice #123
- **Body**: Please find attached...

## To Approve
Move this file to /Approved folder.
```

### Step 2: Human Reviews

Check the email content in the approval file.

### Step 3: Approve

Move file to `Approved/` folder.

### Step 4: Email Sent

Orchestrator detects approval and sends email.

## Configuration

### Environment Variables

Create `.env` file:

```bash
# Email MCP Server Configuration
GMAIL_CREDENTIALS_PATH=scripts/credentials.json
EMAIL_SENDER_ADDRESS=you@company.com
DRY_RUN=false
```

### Dry Run Mode

For testing without sending real emails:

```bash
# Set in .env
DRY_RUN=true

# Or command line
set DRY_RUN=true && python scripts/email_mcp_server.py
```

## API Reference

### send_email

Send an email immediately.

**Parameters:**
```json
{
  "to": "recipient@example.com",
  "subject": "Test Subject",
  "body": "Email body text",
  "cc": "cc@example.com",        // Optional
  "bcc": "bcc@example.com",      // Optional
  "attachments": ["path/to/file.pdf"]  // Optional
}
```

**Response:**
```json
{
  "success": true,
  "message_id": "18e4c5b2a9f12345",
  "status": "sent"
}
```

### draft_email

Create a draft email (doesn't send).

**Parameters:**
```json
{
  "to": "recipient@example.com",
  "subject": "Draft Subject",
  "body": "Draft body text"
}
```

**Response:**
```json
{
  "success": true,
  "draft_id": "d123456",
  "status": "draft_created"
}
```

### list_emails

List recent emails.

**Parameters:**
```json
{
  "max_results": 10,
  "query": "is:unread"
}
```

**Response:**
```json
{
  "emails": [
    {
      "id": "18e4c5b2a9f12345",
      "from": "sender@example.com",
      "subject": "Test Email",
      "date": "2026-03-01T10:30:00Z"
    }
  ]
}
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `Credentials not found` | Download credentials.json from Google Cloud |
| `Authentication failed` | Delete token.json and re-authorize |
| `Email not sending` | Check DRY_RUN mode, verify Gmail API enabled |
| `Attachment not found` | Use absolute file paths |

## Security Notes

- Never commit credentials or tokens to Git
- Use app-specific passwords for 2FA accounts
- Review sent emails in Gmail Sent folder
- Implement rate limiting for bulk sends

## Example Workflow

### Auto-Reply to Client

1. Gmail Watcher detects: "Need invoice"
2. Creates action file in `Needs_Action/`
3. Orchestrator processes
4. Qwen Code drafts response
5. Email MCP creates approval file
6. Human approves (moves to `Approved/`)
7. Email MCP sends email
8. Logs action, moves to `Done/`

## Next Steps

After setting up Email MCP Server:

1. ✅ Test send to yourself
2. ✅ Test with attachment
3. ✅ Test approval workflow
4. ➡️ Set up LinkedIn Auto-Poster
5. ➡️ Configure Plan Generator

---

*Email MCP Server v1.0 - Silver Tier Skill*

# -*- coding: utf-8 -*-
"""
LinkedIn Orchestrator - Silver Tier
Processes notification files from Watcher
Generates AI responses and manages HITL workflow
Follows the pattern from Employee.md
"""

import sys
import time
import json
import hashlib
from pathlib import Path
from datetime import datetime
from google import genai
import os
from dotenv import load_dotenv

# Fix Windows console
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

load_dotenv(override=True)
api_key = os.getenv("GOOGLE_API_KEY")
client = genai.Client(api_key=api_key)

# ── Vault Structure (from Employee.md) ─────────────────────────────────────────
VAULT = Path("AI_Employee_Vault")
NEEDS_ACTION = VAULT / "Needs_Action" / "LinkedIn_Notifications"
PENDING_APPROVAL = VAULT / "Pending_Approval" / "LinkedIn"
DONE = VAULT / "Done" / "LinkedIn"
LOGS = VAULT / "Logs"

for d in [PENDING_APPROVAL, DONE, LOGS]:
    d.mkdir(parents=True, exist_ok=True)

# ── Logging (Audit Trail) ──────────────────────────────────────────────────────
def log(message):
    """Write to log file and console - creates audit trail"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_file = LOGS / f"linkedin_orchestrator_{datetime.now().strftime('%Y-%m-%d')}.log"
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(f"[{timestamp}] {message}\n")
    print(message)

# ── File Operations ────────────────────────────────────────────────────────────
def read_info(content):
    """Extract info from markdown file"""
    info = {}
    
    # Extract metadata
    for k in ['type', 'notification_id', 'post_url', 'status']:
        m = content.find(f'{k}:')
        if m != -1:
            line = content[m:m+200]
            val = line.split('\n')[0].split(':')[1].strip()
            info[k] = val
    
    # Extract notification text
    m = content.find('## Notification Details')
    if m != -1:
        end = content.find('---', m)
        info['details'] = content[m+25:end].strip()
    
    return info

def move_to_pending(fp, content, reply):
    """Move file to Pending_Approval with AI response (HITL Pattern)"""
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    new_fp = PENDING_APPROVAL / f"Pending_{fp.stem}_{ts}.md"
    
    new_content = content.replace(
        '## Suggested Actions',
        f'## AI Generated Response\n\n> {reply}\n\n**Ready for human approval**\n\n---\n## Suggested Actions'
    )
    
    new_content = new_content.replace(
        'status: pending',
        'status: pending_approval'
    )
    
    new_content += f"\n\n---\n## AI Response Generated\n{datetime.now().isoformat()}\n*Orchestrator: LinkedIn Notification Processor v1.0*"
    
    new_fp.write_text(new_content, encoding='utf-8')
    fp.unlink()
    
    log(f"    📄 Moved to Pending_Approval: {new_fp.name}")
    return new_fp

def move_to_done(fp, content):
    """Move file to Done after completion"""
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    new_fp = DONE / f"Done_{fp.stem}_{ts}.md"
    
    new_content = content.replace('status: pending', 'status: completed')
    new_content += f"\n\n---\n## Completed\n{datetime.now().isoformat()}\n"
    
    new_fp.write_text(new_content, encoding='utf-8')
    fp.unlink()
    
    log(f"    ✅ Moved to Done: {new_fp.name}")

# ── AI Response Generation (Reasoning Layer) ───────────────────────────────────
def generate_ai_response(notif_text, ntype):
    """
    Generate contextual AI response based on notification
    Uses Qwen Code via Gemini API
    """
    log("    🤖 Generating AI response...")
    
    prompt = f"""Read this LinkedIn notification and write a contextual reply.

NOTIFICATION TYPE: {ntype}
NOTIFICATION TEXT:
{notif_text}

INSTRUCTIONS:
- Read the actual content carefully
- Reference specific points they mentioned
- Write 1-2 sentences (under 30 words)
- Be natural and conversational
- Don't mention names
- Respond to THEIR specific comment

YOUR REPLY:"""
    
    try:
        r = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        reply = r.text.strip()[:150]
        log(f"    ✅ {reply}")
        return reply
    except Exception as e:
        log(f"    ⚠️  AI error: {str(e)[:80]}")
        return "Thank you for engaging with my content!"

# ── Process Single File (Reasoning Step) ───────────────────────────────────────
def process_file(fp):
    """Process single notification file"""
    log(f"\n📄 Processing: {fp.name}")
    
    content = fp.read_text(encoding='utf-8')
    info = read_info(content)
    
    ntype = info.get('type', 'unknown').replace('linkedin_', '')
    details = info.get('details', '')
    
    log(f"    Type: {ntype}")
    log(f"    Details: {details[:80]}...")
    
    # Skip if already processed
    if 'AI Generated Response' in content:
        log("    ⏭️  Already processed")
        return
    
    # Generate AI response
    reply = generate_ai_response(details, ntype)
    
    # Move to pending approval (HITL)
    move_to_pending(fp, content, reply)

# ── Main Orchestrator Loop ─────────────────────────────────────────────────────
def run_orchestrator(check_interval=30):
    """
    Main orchestrator loop - processes Needs_Action folder
    Follows the pattern from Employee.md
    """
    log("="*70)
    log("   LINKEDIN ORCHESTRATOR")
    log(f"   Check interval: {check_interval} seconds")
    log("="*70)
    
    try:
        while True:
            # Find files to process
            files = list(NEEDS_ACTION.glob("*.md"))
            
            if files:
                log(f"\n📬 Found {len(files)} file(s) to process")
                
                for fp in files:
                    process_file(fp)
            else:
                log("\n✅ No pending notifications")
            
            log(f"\n⏳ Next check in {check_interval} seconds...")
            time.sleep(check_interval)
            
    except KeyboardInterrupt:
        log("\n\n⏹️  Orchestrator stopped")
    
    log("\n" + "="*70)
    log("   DONE")
    log("="*70)

# ── Main ───────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    interval = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    run_orchestrator(interval)

"""
whatsapp_watcher.py - Monitor WhatsApp Web for messages (Silver Tier Skill)

This watcher monitors WhatsApp Web for unread messages containing
specific keywords and creates action files in /Needs_Action.

Requirements:
    pip install playwright
    playwright install chromium

Setup:
    1. Run this script once
    2. Scan QR code with WhatsApp mobile app
    3. Session will be saved for future runs
"""

import sys
import time
import logging
from pathlib import Path
from datetime import datetime

# Add parent directory to path for base_watcher import
sys.path.insert(0, str(Path(__file__).parent))

from base_watcher import BaseWatcher

# Playwright imports
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("WARNING: Playwright not installed.")
    print("Run: pip install playwright && playwright install chromium")


class WhatsAppWatcher(BaseWatcher):
    """
    Watches WhatsApp Web for new messages with keyword detection.
    """
    
    # Default keywords to monitor
    DEFAULT_KEYWORDS = ['urgent', 'asap', 'invoice', 'payment', 'help', 'emergency']
    
    def __init__(self, vault_path: str, keywords: str = None, check_interval: int = 60):
        """
        Initialize the WhatsApp watcher.
        
        Args:
            vault_path: Path to the Obsidian vault
            keywords: Comma-separated keywords to monitor (default: DEFAULT_KEYWORDS)
            check_interval: Seconds between checks (default: 60)
        """
        if not PLAYWRIGHT_AVAILABLE:
            raise ImportError(
                "Playwright not installed. Run: pip install playwright && playwright install chromium"
            )
        
        super().__init__(vault_path, check_interval)
        
        # Session path for persistent login
        self.session_path = Path(__file__).parent / 'whatsapp_session'
        self.session_path.mkdir(parents=True, exist_ok=True)
        
        # Parse keywords
        if keywords:
            self.keywords = [k.strip().lower() for k in keywords.split(',')]
        else:
            self.keywords = self.DEFAULT_KEYWORDS
        
        self.logger.info(f'Monitoring keywords: {self.keywords}')
    
    def check_for_updates(self) -> list:
        """
        Check WhatsApp Web for new messages with keywords.
        
        Returns:
            List of messages matching keywords
        """
        messages = []
        
        try:
            with sync_playwright() as p:
                # Launch browser with persistent context (maintains login session)
                browser = p.chromium.launch_persistent_context(
                    str(self.session_path),
                    headless=True,  # Run in background
                    args=[
                        '--disable-gpu',
                        '--disable-dev-shm-usage',
                        '--no-sandbox'
                    ]
                )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                
                # Navigate to WhatsApp Web
                try:
                    page.goto('https://web.whatsapp.com', timeout=30000)
                    
                    # Wait for chat list to load
                    try:
                        page.wait_for_selector('[data-testid="chat-list"]', timeout=10000)
                    except PlaywrightTimeout:
                        self.logger.warning('Chat list not found - may need to scan QR code')
                        browser.close()
                        return messages
                    
                    # Give page time to load messages
                    page.wait_for_timeout(3000)
                    
                    # Find unread message indicators
                    # WhatsApp marks unread with aria-label containing "unread"
                    unread_chats = page.query_selector_all('[aria-label*="unread"]')
                    
                    self.logger.info(f'Found {len(unread_chats)} unread chats')
                    
                    for chat in unread_chats:
                        try:
                            # Extract chat info
                            chat_name = chat.inner_text()
                            
                            # Check for keywords
                            chat_text_lower = chat_name.lower()
                            
                            matched_keywords = [kw for kw in self.keywords if kw in chat_text_lower]
                            
                            if matched_keywords:
                                # Extract more details if possible
                                messages.append({
                                    'text': chat_name,
                                    'chat': chat_name[:50],  # Truncate long names
                                    'keywords': matched_keywords,
                                    'timestamp': datetime.now().isoformat()
                                })
                                self.logger.info(f"Keyword match: {matched_keywords}")
                            
                        except Exception as e:
                            self.logger.debug(f'Error processing chat: {e}')
                            continue
                    
                    browser.close()
                    
                except Exception as e:
                    self.logger.error(f'Error on WhatsApp Web: {e}')
                    browser.close()
                    return messages
                    
        except Exception as e:
            self.logger.error(f'Playwright error: {e}')
        
        return messages
    
    def create_action_file(self, message: dict) -> Path:
        """
        Create a .md action file for the WhatsApp message.
        
        Args:
            message: WhatsApp message dict
            
        Returns:
            Path to created file
        """
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            # Sanitize chat name for Windows filename (remove emojis and special chars)
            safe_chat = self._sanitize_filename(message['chat'])[:30]
            
            action_filename = f'WHATSAPP_{safe_chat}_{timestamp}.md'
            action_filepath = self.needs_action / action_filename
            
            content = f'''---
type: whatsapp
from: {message['chat']}
chat: {message['chat']}
received: {datetime.now().isoformat()}
priority: high
status: pending
keywords: {', '.join(message['keywords'])}
---

# WhatsApp Message Received

## Message Information
- **From/Chat**: {message['chat']}
- **Received**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **Keywords Detected**: {', '.join(message['keywords'])}

## Message Preview
{message['text']}

## Suggested Actions
- [ ] Read the full message in WhatsApp
- [ ] Understand the request
- [ ] Draft a response
- [ ] Send reply via WhatsApp
- [ ] Mark as read in WhatsApp
- [ ] Move to /Done when complete

## Response Draft
*Write your WhatsApp response here*

---
*Created by WhatsAppWatcher v1.0 (Silver Tier)*
'''
            
            action_filepath.write_text(content, encoding='utf-8')
            self.logger.info(f'Created action file: {action_filename}')
            
            return action_filepath
            
        except Exception as e:
            self.logger.error(f'Error creating action file: {e}')
            raise
    
    def _sanitize_filename(self, filename: str) -> str:
        """
        Sanitize filename for Windows compatibility.
        Removes emojis, special characters, and invalid chars.
        """
        import re
        
        # List of characters not allowed in Windows filenames
        invalid_chars = r'[<>:"/\\|？*]'
        
        # Remove invalid characters
        sanitized = re.sub(invalid_chars, '_', filename)
        
        # Remove emojis and non-ASCII characters
        # Keep only ASCII printable characters (space to tilde)
        sanitized = ''.join(char for char in sanitized if 32 <= ord(char) < 127)
        
        # Replace multiple spaces/underscores with single
        sanitized = re.sub(r'[\s_]+', '_', sanitized)
        
        # Remove leading/trailing spaces and dots
        sanitized = sanitized.strip(' _.')
        
        # Ensure not empty
        if not sanitized:
            sanitized = 'unnamed'
        
        return sanitized


def main():
    """Run the WhatsApp watcher."""
    # Get vault path from command line
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    else:
        vault_path = 'AI_Employee_Vault'
    
    # Get keywords from command line (optional)
    keywords = sys.argv[2] if len(sys.argv) > 2 else None
    
    # Get check interval from command line (optional)
    check_interval = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else 60
    
    try:
        print("=" * 60)
        print("WhatsApp Watcher - Silver Tier Skill")
        print("=" * 60)
        print(f"Vault: {vault_path}")
        print(f"Keywords: {keywords or 'default'}")
        print(f"Check interval: {check_interval}s")
        print("=" * 60)
        print()
        print("FIRST RUN: A browser window will open.")
        print("Scan the QR code with your WhatsApp mobile app:")
        print("  1. Open WhatsApp on phone")
        print("  2. Settings > Linked Devices")
        print("  3. Tap 'Link a Device'")
        print("  4. Scan QR code")
        print()
        print("Session will be saved for future runs.")
        print("Press Ctrl+C to stop.")
        print("=" * 60)
        print()
        
        watcher = WhatsAppWatcher(vault_path, keywords, check_interval)
        watcher.run()
        
    except Exception as e:
        print(f"Error starting WhatsApp Watcher: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()

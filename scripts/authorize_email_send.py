"""
authorize_email_send.py - Authorize Gmail Send Permission

Re-authorize with send permission for Email MCP.
"""

from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow


def main():
    print("=" * 70)
    print("Gmail Send Authorization")
    print("=" * 70)
    print()
    
    # Paths
    creds_path = Path('scripts/credentials.json')
    token_path = Path('scripts/token.json')
    
    # Delete old token (to get new scopes)
    if token_path.exists():
        print("Found existing token with READ-ONLY permission.")
        print("Deleting old token to request SEND permission...")
        token_path.unlink()
        print("Old token deleted.")
        print()
    
    # New authorization with SEND scope
    print("Starting authorization with SEND permission...")
    print("A browser window will open.")
    print()
    
    # SCOPES with SEND permission
    SCOPES = [
        'https://www.googleapis.com/auth/gmail.send',
        'https://www.googleapis.com/auth/gmail.readonly',
        'https://www.googleapis.com/auth/gmail.compose'
    ]
    
    flow = InstalledAppFlow.from_client_secrets_file(
        str(creds_path),
        SCOPES
    )
    
    creds = flow.run_local_server(port=0)
    
    # Save new token
    token_path.write_text(creds.to_json())
    
    print()
    print("=" * 70)
    print("[SUCCESS] Gmail authorized with SEND permission!")
    print(f"Token saved to: {token_path}")
    print()
    print("You can now send emails:")
    print("  python scripts/send_email.py --to \"test@example.com\" --subject \"Hi\" --body \"Hello\"")
    print("=" * 70)


if __name__ == '__main__':
    main()

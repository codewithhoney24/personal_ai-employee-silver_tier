"""
authorize_gmail.py - One-time Gmail authorization

Run this script to authorize Gmail Watcher for your Google account.
"""

from pathlib import Path
import sys

# Import Google libraries
try:
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.oauth2.credentials import Credentials
except ImportError:
    print("ERROR: Google libraries not installed.")
    print("Run: pip install google-auth-oauthlib")
    sys.exit(1)


def main():
    """Run Gmail authorization flow."""
    print("=" * 70)
    print("Gmail Watcher - Authorization")
    print("=" * 70)
    print()
    
    # Paths
    creds_path = Path('scripts/credentials.json')
    token_path = Path('scripts/token.json')
    
    # Check credentials
    if not creds_path.exists():
        print(f"ERROR: credentials.json not found at {creds_path}")
        print("Please download from Google Cloud Console.")
        sys.exit(1)
    
    print(f"Credentials: {creds_path}")
    print(f"Token will be saved to: {token_path}")
    print()
    
    # Check existing token
    if token_path.exists():
        print("Token already exists!")
        choice = input("Do you want to re-authorize? (y/n): ")
        if choice.lower() != 'y':
            print("Using existing token.")
            sys.exit(0)
    
    # Start authorization flow
    print()
    print("Starting authorization...")
    print("A browser window will open automatically.")
    print()
    print("Steps:")
    print("  1. Sign in with your Google account")
    print("  2. Click 'Allow' to grant Gmail access")
    print("  3. Browser will show success or redirect")
    print()
    print("Press Ctrl+C to cancel.")
    print("-" * 70)
    print()
    
    try:
        # Create flow
        SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
        flow = InstalledAppFlow.from_client_secrets_file(
            str(creds_path),
            SCOPES
        )
        
        # Run local server for authorization
        creds = flow.run_local_server(port=0)
        
        # Save token
        token_path.write_text(creds.to_json())
        
        print()
        print("=" * 70)
        print("[SUCCESS] Gmail authorized successfully!")
        print(f"Token saved to: {token_path}")
        print()
        print("You can now use Gmail Watcher:")
        print("  python scripts/gmail_watcher.py AI_Employee_Vault")
        print("=" * 70)
        
    except KeyboardInterrupt:
        print()
        print("Authorization cancelled.")
        sys.exit(1)
    except Exception as e:
        print()
        print(f"ERROR: {e}")
        print()
        print("Troubleshooting:")
        print("  1. Make sure credentials.json is valid")
        print("  2. Check you're using the correct Google account")
        print("  3. Try again or check logs for details")
        sys.exit(1)


if __name__ == '__main__':
    main()

from playwright.sync_api import sync_playwright
from pathlib import Path
from datetime import datetime
from google import genai
import os
from dotenv import load_dotenv
import time
import subprocess

load_dotenv()
client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

VAULT = Path("AI_Employee_Vault")
DONE = VAULT / "Done"
REJECTED = VAULT / "Rejected"
LOGS = VAULT / "Logs"

# FIX: Use SAME session folder as linkedin_login_final.py
# Both scripts must use the exact same session path!
SCRIPTS_DIR = Path(__file__).parent
SESSION = SCRIPTS_DIR / "linkedin_session"

for folder in [DONE, REJECTED, LOGS, SESSION]:
    folder.mkdir(parents=True, exist_ok=True)

def ai_post_banao(topic):
    print(f"\n🤖 AI post likh raha hai: '{topic}'...")
    prompt = f"""Write a professional LinkedIn post about: {topic}
    - Start with emoji and catchy headline
    - 150-200 words
    - Use emojis
    - Add 5 hashtags at end
    - Engaging and professional English"""
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        return response.text
    except Exception as e:
        print(f"API error: {e}")
        print("Trying alternative model...")
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt
        )
        return response.text

def post_to_linkedin(content):
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Browser khul raha hai...")
    print(f"    Using session: {SESSION}")
    print(f"    Session exists: {SESSION.exists()}")
    
    import subprocess
    
    # Kill any existing Chrome processes that might conflict
    try:
        subprocess.run(['taskkill', '/F', '/IM', 'chrome.exe'], 
                      capture_output=True, timeout=5)
        print(f"    Closed existing Chrome processes")
    except:
        pass
    
    time.sleep(2)  # Wait for Chrome to fully close
    
    with sync_playwright() as p:
        # SAME settings as linkedin_login_final.py
        try:
            browser = p.chromium.launch_persistent_context(
                str(SESSION),
                headless=False,
                channel='chrome',  # Use Chrome if available
                args=[
                    '--disable-gpu',
                    '--disable-dev-shm-usage',
                    '--start-maximized',
                    '--no-sandbox',
                    '--disable-blink-features=AutomationControlled',
                    '--disable-extensions',
                    '--disable-background-networking',
                    '--disable-default-apps',
                    '--no-first-run'
                ],
                ignore_default_args=['--enable-automation'],
                slow_mo=100  # Same as login script
            )
        except Exception as e:
            print(f"\n❌ ERROR opening browser: {e}")
            print("\nSolution:")
            print("  1. Close all Chrome windows manually")
            print("  2. Run: taskkill /F /IM chrome.exe")
            print("  3. Try again")
            return False
            
        page = browser.pages[0] if browser.pages else browser.new_page()
        print(f"[{datetime.now().strftime('%H:%M:%S')}] LinkedIn feed khul raha hai...")
        page.goto("https://www.linkedin.com/feed/")
        page.wait_for_timeout(5000)
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Post box khol raha hai...")
        posted = False
        for sel in [
            'div.share-box-feed-entry__top-bar',
            'button.share-box-feed-entry__trigger',
            'div.share-creation-state__placeholder',
        ]:
            try:
                el = page.wait_for_selector(sel, timeout=3000)
                if el:
                    el.click()
                    page.wait_for_timeout(2000)
                    posted = True
                    break
            except:
                continue
        if not posted:
            try:
                page.get_by_text("Start a post").first.click(timeout=5000)
                posted = True
            except:
                pass
        if not posted:
            print("❌ Post box nahi khula!")
            browser.close()
            return False
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Content type ho raha hai...")
        page.wait_for_timeout(1000)
        try:
            editor = page.locator('.ql-editor').first
            editor.click()
            editor.type(content, delay=30)
        except:
            page.keyboard.type(content, delay=30)
        page.wait_for_timeout(2000)
        print("\n" + "="*55)
        print("👀 BROWSER MEIN APNI POST DEKHO!")
        print("="*55)
        print("  1 --> APPROVE  (Post ho jaegi)")
        print("  2 --> REJECT   (Post delete ho jaegi)")
        print("="*55)
        while True:
            choice = input("\nDecision (1=Approve / 2=Reject): ").strip()
            if choice == "1":
                print("\n✅ Approved! Post ho rahi hai...")
                success = False
                for sel in [
                    'button.share-actions__primary-action',
                    '.share-actions__primary-action',
                ]:
                    try:
                        btn = page.wait_for_selector(sel, timeout=3000)
                        if btn:
                            btn.click()
                            page.wait_for_timeout(4000)
                            success = True
                            break
                    except:
                        continue
                if success:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"Post_{timestamp}.md"
                    (DONE / filename).write_text(content, encoding='utf-8')
                    log_file = LOGS / f"{datetime.now().strftime('%Y-%m-%d')}.txt"
                    with open(log_file, "a", encoding='utf-8') as f:
                        f.write(f"[{datetime.now().isoformat()}] POSTED: {filename}\n")
                    print("\n" + "="*55)
                    print("🎉 POST HO GAYI LINKEDIN PE!")
                    print("✅ SILVER TIER COMPLETE!")
                    print("="*55)
                else:
                    print("❌ Post button nahi mila!")
                browser.close()
                break
            elif choice == "2":
                print("\n❌ Rejected!")
                for sel in [
                    'button[aria-label="Discard post"]',
                    'button:has-text("Discard")',
                ]:
                    try:
                        btn = page.wait_for_selector(sel, timeout=2000)
                        if btn:
                            btn.click()
                            page.wait_for_timeout(1000)
                            try:
                                confirm = page.wait_for_selector('button:has-text("Discard")', timeout=2000)
                                if confirm:
                                    confirm.click()
                            except:
                                pass
                            break
                    except:
                        continue
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"Post_{timestamp}.md"
                (REJECTED / filename).write_text(content, encoding='utf-8')
                log_file = LOGS / f"{datetime.now().strftime('%Y-%m-%d')}.txt"
                with open(log_file, "a", encoding='utf-8') as f:
                    f.write(f"[{datetime.now().isoformat()}] REJECTED: {filename}\n")
                print("❌ Post reject ho gayi")
                browser.close()
                break
            else:
                print("Sirf 1 ya 2 daalo!")

def main():
    print("="*55)
    print("   🤖 AI LinkedIn Post Manager")
    print("="*55)
    topic = input("\n📝 Kis topic pe post chahiye? : ").strip()
    if not topic:
        print("❌ Topic likho!")
        return
    post_content = ai_post_banao(topic)
    print("\n" + "="*55)
    print("📝 AI ne ye post likhi:")
    print("="*55)
    print(post_content)
    print("="*55)
    post_to_linkedin(post_content)

if __name__ == "__main__":
    main()
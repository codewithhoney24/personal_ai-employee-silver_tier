from playwright.sync_api import sync_playwright
from pathlib import Path
from datetime import datetime
import shutil
import time
import subprocess

VAULT = Path("AI_Employee_Vault")
DONE = VAULT / "Done"
REJECTED = VAULT / "Rejected"
LOGS = VAULT / "Logs"

# FIX: Use SAME session folder as linkedin_login_final.py
SCRIPTS_DIR = Path(__file__).parent
SESSION = SCRIPTS_DIR / "linkedin_session"

for folder in [DONE, REJECTED, LOGS, SESSION]:
    folder.mkdir(parents=True, exist_ok=True)

POST_CONTENT = """🚀 Top 5 Technologies Changing the World in 2026!

Technology is moving FAST. Here's what matters most:

1️⃣ ARTIFICIAL INTELLIGENCE
   - AI agents now work 24/7 autonomously
   - Cost savings of 85% vs human workers

2️⃣ CLOUD COMPUTING  
   - Everything is moving to cloud
   - Faster, cheaper, more reliable

3️⃣ BLOCKCHAIN
   - Secure transactions without middlemen
   - Revolutionizing finance and contracts

4️⃣ IoT (Internet of Things)
   - Billions of smart devices connected
   - Your home, car, office - all automated

5️⃣ QUANTUM COMPUTING
   - 1000x faster than normal computers
   - Solving problems we thought impossible

Which technology excites you most? Comment below! 👇

#Technology #AI #CloudComputing #Innovation #FutureOfWork #2026"""

def log_action(action, filename):
    log_file = LOGS / f"{datetime.now().strftime('%Y-%m-%d')}.txt"
    with open(log_file, "a") as f:
        f.write(f"[{datetime.now().isoformat()}] {action}: {filename}\n")

def main():
    print("="*55)
    print("   LinkedIn Post Manager - HITL Draft Preview")
    print("="*55)
    print("\n🚀 LinkedIn pe draft type ho raha hai...\n")
    print(f"   Using session: {SESSION}")
    print(f"   Session exists: {SESSION.exists()}")
    print()

    with sync_playwright() as p:
        # SAME settings as linkedin_login_final.py
        browser = p.chromium.launch_persistent_context(
            str(SESSION),
            headless=False,
            channel='chrome',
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
            slow_mo=100
        )
        page = browser.pages[0] if browser.pages else browser.new_page()

        # LinkedIn feed pe jao
        print("[1/4] LinkedIn feed khul raha hai...")
        page.goto("https://www.linkedin.com/feed/")
        page.wait_for_timeout(5000)

        # Post box kholo
        print("[2/4] Post box khol raha hai...")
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
            return

        # Content type karo
        print("[3/4] Content type ho raha hai... (browser dekho!)")
        page.wait_for_timeout(1000)
        try:
            editor = page.locator('.ql-editor').first
            editor.click()
            editor.type(POST_CONTENT, delay=30)
        except:
            page.keyboard.type(POST_CONTENT, delay=30)

        page.wait_for_timeout(2000)

        # =============================================
        # AB USER KO DIKHAO - TERMINAL MEIN DECISION
        # =============================================
        print("\n" + "="*55)
        print("👀 BROWSER MEIN POST DEKHO!")
        print("="*55)
        print("Post LinkedIn pe type ho gayi hai.")
        print("Browser mein apni post achi tarah dekho.")
        print()
        print("Phir decision do:")
        print("  1 → ✅ APPROVE  - Post ho jaegi (auto click)")
        print("  2 → ❌ REJECT   - Post delete ho jaegi")
        print("="*55)

        while True:
            choice = input("\nDecision (1=Approve / 2=Reject): ").strip()

            if choice == "1":
                print("\n✅ Approved! Post button click ho raha hai...")

                # Post button click
                success = False
                for sel in [
                    'button.share-actions__primary-action',
                    '.share-actions__primary-action',
                    'button[data-control-name="share.post"]',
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
                    filename = f"LinkedIn_Post_{timestamp}.md"
                    (DONE / filename).write_text(POST_CONTENT, encoding='utf-8')
                    log_action("APPROVED & POSTED", filename)

                    print("\n" + "="*55)
                    print("🎉 POST HO GAYI LINKEDIN PE!")
                    print("✅ SILVER TIER COMPLETE!")
                    print("✅ Log save ho gaya")
                    print("="*55)
                else:
                    print("❌ Post button nahi mila - manually click karo browser mein!")
                break

            elif choice == "2":
                print("\n❌ Rejected! Post delete ho rahi hai...")

                # Post box band karo / discard karo
                try:
                    # X button ya Discard button dhundho
                    for sel in [
                        'button[aria-label="Discard post"]',
                        'button.share-box-footer__cancel-btn',
                        'button:has-text("Discard")',
                        'button:has-text("Delete")',
                    ]:
                        try:
                            btn = page.wait_for_selector(sel, timeout=2000)
                            if btn:
                                btn.click()
                                page.wait_for_timeout(1000)
                                # Confirm discard
                                try:
                                    confirm = page.wait_for_selector('button:has-text("Discard")', timeout=2000)
                                    if confirm:
                                        confirm.click()
                                except:
                                    pass
                                break
                        except:
                            continue
                except:
                    pass

                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"LinkedIn_Post_{timestamp}.md"
                (REJECTED / filename).write_text(POST_CONTENT, encoding='utf-8')
                log_action("REJECTED", filename)

                print("\n" + "="*55)
                print("❌ Post delete ho gayi - publish nahi hogi")
                print("📁 Record Rejected/ mein save hai")
                print("="*55)
                break

            else:
                print("Sirf 1 ya 2 daalo!")

        browser.close()

if __name__ == "__main__":
    main()
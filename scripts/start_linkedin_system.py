"""
start_linkedin_system.py - Complete LinkedIn System (Like Gmail)

This is the LinkedIn equivalent of Gmail Watcher + Orchestrator.

Flow:
1. LinkedIn Watcher starts first (monitors notifications every 5min)
2. Orchestrator starts second (processes action files from Watcher)
3. Auto Dashboard Updater runs (updates stats every 10s)

All run together in one process!

Usage:
    python scripts/start_linkedin_system.py
    
Or:
    start_linkedin_system.bat
"""

import sys
import time
import threading
import subprocess
from pathlib import Path
from datetime import datetime

# Stop flag for threads
stop_flag = threading.Event()

# Paths
SCRIPTS_DIR = Path(__file__).parent
VAULT_PATH = SCRIPTS_DIR.parent / "AI_Employee_Vault"


def run_linkedin_watcher():
    """
    LinkedIn Watcher - Monitor notifications (like Gmail Watcher).
    
    This runs FIRST, just like Gmail Watcher.
    Checks LinkedIn for:
    - New connection requests
    - Comments on posts
    - Messages
    - Post engagement
    
    Creates action files in Needs_Action/
    """
    print("\n" + "=" * 70)
    print("🔔 LINKEDIN WATCHER - Starting First (Like Gmail Watcher)")
    print("=" * 70)
    print("Monitoring LinkedIn notifications every 5 minutes...")
    print("Action files will be created in: Needs_Action/")
    print("Press Ctrl+C to stop all services")
    print("=" * 70)
    
    while not stop_flag.is_set():
        try:
            # Run watcher script
            watcher_script = SCRIPTS_DIR / "linkedin_watcher.py"
            
            if watcher_script.exists():
                result = subprocess.run(
                    ["python", str(watcher_script), str(VAULT_PATH), "1"],
                    capture_output=True,
                    timeout=30,
                    text=True
                )
                
                timestamp = datetime.now().strftime('%H:%M:%S')
                
                if result.returncode == 0:
                    print(f"[{timestamp}] ✅ Watcher check complete")
                else:
                    # Check if it's just "no notifications" vs actual error
                    if "Not logged in" in result.stderr or "session" in result.stderr.lower():
                        print(f"[{timestamp}] ⚠️  Not logged in - run: python scripts/linkedin_login_final.py")
                    else:
                        print(f"[{timestamp}] ⚠️  Watcher check (no new activity)")
            else:
                print(f"[{timestamp}] ⚠️  linkedin_watcher.py not found")
                
        except subprocess.TimeoutExpired:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] ⚠️  Watcher timeout")
        except Exception as e:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] ❌ Watcher error: {e}")
        
        # Wait 5 minutes (check stop_flag every 10s)
        for _ in range(30):
            if stop_flag.is_set():
                break
            time.sleep(10)
    
    print("\n🔔 LINKEDIN WATCHER - Stopped")


def run_orchestrator():
    """
    Orchestrator - Process action files (like Gmail Orchestrator).
    
    This runs SECOND, after Watcher creates files.
    Processes:
    - Needs_Action/ files (from Watcher)
    - Approved/ files (LinkedIn posts ready to post)
    - Updates Dashboard.md
    """
    print("\n" + "=" * 70)
    print("🤖 ORCHESTRATOR - Processing Action Files")
    print("=" * 70)
    print("Processing files from: Needs_Action/, Approved/")
    print("Updating Dashboard.md every 10s")
    print("=" * 70)
    
    while not stop_flag.is_set():
        try:
            # Run orchestrator script
            orchestrator_script = SCRIPTS_DIR / "orchestrator.py"
            
            if orchestrator_script.exists():
                result = subprocess.run(
                    ["python", str(orchestrator_script), str(VAULT_PATH), "10"],
                    capture_output=True,
                    timeout=30,
                    text=True
                )
                
                timestamp = datetime.now().strftime('%H:%M:%S')
                
                # Show output if any
                if result.stdout.strip():
                    for line in result.stdout.strip().split('\n'):
                        if line.strip():
                            print(f"[{timestamp}] {line}")
                            
            else:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] ⚠️  orchestrator.py not found")
                
        except subprocess.TimeoutExpired:
            pass  # Normal - orchestrator runs continuously
        except Exception as e:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] ❌ Orchestrator error: {e}")
        
        # Wait 15 seconds (check stop_flag every 3s)
        for _ in range(5):
            if stop_flag.is_set():
                break
            time.sleep(3)
    
    print("\n🤖 ORCHESTRATOR - Stopped")


def run_auto_dashboard():
    """
    Auto Dashboard Updater - Update stats every 10s.
    
    This runs THIRD, keeps Dashboard.md updated.
    """
    print("\n" + "=" * 70)
    print("📊 AUTO DASHBOARD - Updating Stats")
    print("=" * 70)
    print("Updating Dashboard.md every 10 seconds...")
    print("=" * 70)
    
    while not stop_flag.is_set():
        try:
            # Run auto dashboard script
            dashboard_script = SCRIPTS_DIR / "auto_update_dashboard.py"
            
            if dashboard_script.exists():
                result = subprocess.run(
                    ["python", str(dashboard_script)],
                    capture_output=True,
                    timeout=30,
                    text=True
                )
                
                timestamp = datetime.now().strftime('%H:%M:%S')
                
                # Show output
                if result.stdout.strip():
                    for line in result.stdout.strip().split('\n'):
                        if line.strip() and not line.startswith('='):
                            print(f"[{timestamp}] {line}")
                            
            else:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] ⚠️  auto_update_dashboard.py not found")
                
        except subprocess.TimeoutExpired:
            pass  # Normal - runs continuously
        except Exception as e:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] ❌ Dashboard error: {e}")
        
        # Wait 15 seconds (check stop_flag every 3s)
        for _ in range(5):
            if stop_flag.is_set():
                break
            time.sleep(3)
    
    print("\n📊 AUTO DASHBOARD - Stopped")


def main():
    """Start all LinkedIn services in order."""
    print()
    print("*" * 70)
    print("          🚀 LINKEDIN COMPLETE SYSTEM")
    print("          (Like Gmail Watcher + Orchestrator)")
    print("          " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("*" * 70)
    print()
    print("Starting 3 services in sequence:")
    print()
    print("  1. 🔔 LinkedIn Watcher (FIRST - monitors notifications)")
    print("  2. 🤖 Orchestrator (SECOND - processes action files)")
    print("  3. 📊 Auto Dashboard (THIRD - updates stats)")
    print()
    print("=" * 70)
    print()
    print("⚠️  IMPORTANT: First time setup:")
    print("    1. Run: python scripts/linkedin_login_final.py")
    print("    2. Login to LinkedIn")
    print("    3. Then run this script")
    print()
    print("Press Enter to start OR Ctrl+C to cancel...")
    print()
    
    try:
        input("> ")
    except EOFError:
        pass
    
    print()
    print("Starting services in 3 seconds...")
    for i in range(3, 0, -1):
        print(f"  {i}...")
        time.sleep(1)
    
    print()
    
    # Create threads
    threads = []
    
    # Thread 1: LinkedIn Watcher (runs FIRST - like Gmail Watcher)
    t1 = threading.Thread(target=run_linkedin_watcher, daemon=True)
    threads.append(t1)
    
    # Thread 2: Orchestrator (runs SECOND - processes files)
    t2 = threading.Thread(target=run_orchestrator, daemon=True)
    threads.append(t2)
    
    # Thread 3: Auto Dashboard (runs THIRD - updates stats)
    t3 = threading.Thread(target=run_auto_dashboard, daemon=True)
    threads.append(t3)
    
    # Start all threads
    print("Starting all services...")
    print()
    t1.start()
    time.sleep(2)  # Watcher starts first
    t2.start()
    time.sleep(2)  # Orchestrator starts second
    t3.start()
    
    print("✅ All services started!")
    print()
    print("=" * 70)
    print("SERVICES RUNNING:")
    print("=" * 70)
    print("  ✅ LinkedIn Watcher - Monitoring notifications")
    print("  ✅ Orchestrator - Processing action files")
    print("  ✅ Auto Dashboard - Updating stats")
    print()
    print("FILES:")
    print(f"  - Vault: {VAULT_PATH}")
    print(f"  - Needs_Action: {VAULT_PATH}/Needs_Action/")
    print(f"  - Dashboard: {VAULT_PATH}/Dashboard.md")
    print()
    print("STOPPING:")
    print("  Press Ctrl+C to stop all services")
    print("=" * 70)
    print()
    
    # Keep main thread alive
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n" + "=" * 70)
        print("⏹️  Stopping all LinkedIn services...")
        print("=" * 70)
        
        # Set stop flag
        stop_flag.set()
        
        # Wait for threads to finish
        time.sleep(3)
        
        print("\n✅ All services stopped!")
        print()
        print("Final Status:")
        print("  - LinkedIn Watcher: ⏹️ Stopped")
        print("  - Orchestrator: ⏹️ Stopped")
        print("  - Auto Dashboard: ⏹️ Stopped")
        print()
        print("Check Dashboard.md for final stats:")
        print(f"  {VAULT_PATH}/Dashboard.md")
        print()


if __name__ == "__main__":
    main()

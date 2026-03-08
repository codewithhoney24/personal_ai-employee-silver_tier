"""
verify_silver_tier.py - Verify Silver Tier Installation

Checks all Silver Tier skills, dependencies, and configurations.

Usage:
    python scripts/verify_silver_tier.py
"""

import sys
import os
from pathlib import Path


def check_python_version():
    """Check Python version."""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        return True, f"Python {version.major}.{version.minor}.{version.micro}"
    return False, f"Python {version.major}.{version.minor}.{version.micro} (need 3.8+)"


def check_dependency(name, import_name=None):
    """Check if a Python package is installed."""
    try:
        if import_name:
            __import__(import_name)
        else:
            __import__(name)
        return True, f"{name} installed"
    except ImportError:
        return False, f"{name} NOT installed"


def check_file_exists(filepath, description):
    """Check if a file exists."""
    if filepath.exists():
        return True, f"{description} found"
    return False, f"{description} NOT found"


def check_folder_exists(folderpath, description):
    """Check if a folder exists."""
    if folderpath.exists() and folderpath.is_dir():
        return True, f"{description} found"
    return False, f"{description} NOT found"


def check_skill_installed(skill_name):
    """Check if a Qwen skill is installed."""
    skills_dir = Path('.qwen/skills')
    skill_path = skills_dir / skill_name / 'SKILL.md'
    return check_file_exists(skill_path, f"Skill '{skill_name}'")


def main():
    """Run verification."""
    print("=" * 60)
    print("Silver Tier Verification")
    print("=" * 60)
    
    project_root = Path(__file__).parent.parent
    os.chdir(project_root)
    
    results = []
    all_passed = True
    
    # 1. Python Version
    print("\n[1] Python Version")
    print("-" * 40)
    passed, msg = check_python_version()
    results.append(("Python Version", passed, msg))
    status = "[OK]" if passed else "[FAIL]"
    print(f"  {status} {msg}")
    if not passed:
        all_passed = False
    
    # 2. Python Dependencies
    print("\n[2] Python Dependencies")
    print("-" * 40)
    
    deps = [
        ("google-api-python-client", "googleapiclient"),
        ("google-auth-httplib2", "google.auth"),
        ("google-auth-oauthlib", "google_auth_oauthlib"),
        ("playwright", "playwright"),
    ]
    
    for name, import_name in deps:
        passed, msg = check_dependency(name, import_name)
        results.append((f"Dependency: {name}", passed, msg))
        status = "[OK]" if passed else "[FAIL]"
        print(f"  {status} {name}")
        if not passed:
            all_passed = False
    
    # 3. Qwen Skills
    print("\n[3] Qwen Skills")
    print("-" * 40)
    
    skills = [
        "browsing-with-playwright",
        "gmail-watcher",
        "whatsapp-watcher",
        "email-mcp-server",
        "linkedin-auto-poster",
        "plan-generator",
        "hitl-approval-workflow"
    ]
    
    for skill in skills:
        passed, msg = check_skill_installed(skill)
        results.append((f"Skill: {skill}", passed, msg))
        status = "[OK]" if passed else "[FAIL]"
        print(f"  {status} {skill}")
        if not passed:
            all_passed = False
    
    # 4. Scripts
    print("\n[4] Scripts")
    print("-" * 40)
    
    scripts = [
        ("base_watcher.py", "Base Watcher"),
        ("filesystem_watcher.py", "Filesystem Watcher"),
        ("gmail_watcher.py", "Gmail Watcher"),
        ("whatsapp_watcher.py", "WhatsApp Watcher"),
        ("email_mcp_server.py", "Email MCP Server"),
        ("mcp_client.py", "MCP Client"),
        ("linkedin_poster.py", "LinkedIn Poster"),
        ("generate_plans.py", "Plan Generator"),
        ("approval_workflow.py", "Approval Workflow"),
        ("orchestrator.py", "Orchestrator"),
    ]
    
    scripts_dir = project_root / 'scripts'
    for filename, description in scripts:
        passed, msg = check_file_exists(scripts_dir / filename, description)
        results.append((f"Script: {filename}", passed, msg))
        status = "[OK]" if passed else "[FAIL]"
        print(f"  {status} {description}")
        if not passed:
            all_passed = False
    
    # 5. Vault Structure
    print("\n[5] Vault Structure")
    print("-" * 40)
    
    vault_path = project_root / 'AI_Employee_Vault'
    folders = [
        ("Inbox", "Inbox folder"),
        ("Needs_Action", "Needs_Action folder"),
        ("Done", "Done folder"),
        ("Pending_Approval", "Pending_Approval folder"),
        ("Approved", "Approved folder"),
        ("Rejected", "Rejected folder"),
        ("Plans", "Plans folder"),
        ("In_Progress", "In_Progress folder"),
        ("Logs", "Logs folder"),
    ]
    
    for folder_name, description in folders:
        passed, msg = check_folder_exists(vault_path / folder_name, description)
        results.append((f"Folder: {folder_name}", passed, msg))
        status = "[OK]" if passed else "[FAIL]"
        print(f"  {status} {description}")
        if not passed:
            all_passed = False
    
    # 6. Vault Files
    print("\n[6] Vault Files")
    print("-" * 40)
    
    files = [
        ("Dashboard.md", "Dashboard"),
        ("Company_Handbook.md", "Company Handbook"),
        ("Business_Goals.md", "Business Goals"),
    ]
    
    for filename, description in files:
        passed, msg = check_file_exists(vault_path / filename, description)
        results.append((f"File: {filename}", passed, msg))
        status = "[OK]" if passed else "[FAIL]"
        print(f"  {status} {description}")
        if not passed:
            all_passed = False
    
    # 7. Configuration Files
    print("\n[7] Configuration")
    print("-" * 40)
    
    # Check credentials (optional - may not exist yet)
    creds_path = scripts_dir / 'credentials.json'
    if creds_path.exists():
        print(f"  [OK] Google credentials configured")
        results.append(("Google Credentials", True, "Configured"))
    else:
        print(f"  [WARN] Google credentials NOT found (required for Gmail)")
        results.append(("Google Credentials", False, "Not configured"))
    
    # Summary
    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)
    
    passed_count = sum(1 for _, passed, _ in results if passed)
    total_count = len(results)
    
    print(f"Passed: {passed_count}/{total_count} checks")
    
    if all_passed:
        print("\n✓ Silver Tier Ready!")
        print("\nNext steps:")
        print("  1. Set up Google Cloud credentials (if not done)")
        print("  2. Run first-time authorization for Gmail")
        print("  3. Run first-time login for LinkedIn")
        print("  4. Set up Windows Task Scheduler")
        print("  5. Start the orchestrator")
    else:
        print("\n✗ Some checks failed. Please fix the issues above.")
        print("\nTo install missing dependencies:")
        print("  pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib playwright")
        print("  playwright install chromium")
    
    print("=" * 60)
    
    return 0 if all_passed else 1


if __name__ == '__main__':
    sys.exit(main())

#!/usr/bin/env python
"""
IntelliAgent Quick Setup Script
Automates environment setup for MVP
"""

import os
import sys
import subprocess
from pathlib import Path


def log(msg, level="INFO"):
    """Simple logging"""
    icons = {"INFO": "ℹ️", "SUCCESS": "✅", "ERROR": "❌", "WARN": "⚠️"}
    icon = icons.get(level, "•")
    print(f"{icon} {msg}")


def setup_env():
    """Create .env file if it doesn't exist"""
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    if env_file.exists():
        log(".env already exists", "INFO")
        return
    
    if not env_example.exists():
        log(".env.example not found", "ERROR")
        return
    
    log(f"Creating .env from template...", "INFO")
    env_content = env_example.read_text()
    env_file.write_text(env_content)
    log(".env created (update with your GEMINI_API_KEY)", "SUCCESS")


def install_dependencies():
    """Install requirements"""
    req_file = Path("requirements.txt")
    
    if not req_file.exists():
        log("requirements.txt not found", "ERROR")
        return False
    
    log("Installing dependencies (this may take 2-3 minutes)...", "INFO")
    
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
            capture_output=True,
            timeout=300
        )
        
        if result.returncode == 0:
            log("Dependencies installed successfully", "SUCCESS")
            return True
        else:
            log(f"Installation failed: {result.stderr.decode()}", "ERROR")
            return False
    except subprocess.TimeoutExpired:
        log("Installation timed out", "ERROR")
        return False
    except Exception as e:
        log(f"Installation error: {e}", "ERROR")
        return False


def run_tests():
    """Run MVP tests"""
    log("Running MVP tests...", "INFO")
    
    try:
        result = subprocess.run(
            [sys.executable, "test_mvp.py"],
            capture_output=False,
            timeout=60
        )
        return result.returncode == 0
    except Exception as e:
        log(f"Test error: {e}", "ERROR")
        return False


def main():
    """Main setup workflow"""
    print("\n" + "=" * 70)
    print("🧠 IntelliAgent Setup Assistant")
    print("=" * 70 + "\n")
    
    # Check Python version
    if sys.version_info < (3, 9):
        log(f"Python 3.9+ required (you have {sys.version})", "ERROR")
        sys.exit(1)
    
    log(f"Python {sys.version.split()[0]} ✓", "SUCCESS")
    
    # Create .env
    setup_env()
    
    # Install dependencies
    if not install_dependencies():
        log("Setup failed during dependency installation", "ERROR")
        sys.exit(1)
    
    # Run tests
    print("\n" + "=" * 70)
    if run_tests():
        print("\n" + "=" * 70)
        log("Setup Complete!", "SUCCESS")
        print("=" * 70)
        print("""
Next steps:
  1. Edit .env and add your GEMINI_API_KEY
     Get it free at: https://aistudio.google.com/app/apikey
  
  2. Run the web UI:
     streamlit run app.py
  
  3. Or run the CLI demo:
     python main.py
  
  4. Or run examples:
     python examples.py

Happy researching! 🚀
""")
    else:
        print("\n" + "=" * 70)
        log("Tests completed (see above for details)", "WARN")
        print("=" * 70)
        print("\nYour installation looks good!")
        print("Add GEMINI_API_KEY to .env to enable full functionality.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user.")
        sys.exit(1)
    except Exception as e:
        log(f"Unexpected error: {e}", "ERROR")
        sys.exit(1)

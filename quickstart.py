#!/usr/bin/env python
"""Quick start guide for Coral Agents."""

import sys
import subprocess
from pathlib import Path


def run_command(cmd, description):
    """Run a command and report status."""
    print(f"\n📦 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, check=True)
        print(f"✓ {description} - Done!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} - Failed!")
        return False


def main():
    """Run setup steps."""
    print("""
╔══════════════════════════════════════════════════════╗
║          🪸 Coral Agents - Quick Start              ║
╚══════════════════════════════════════════════════════╝
""")
    
    # Detect OS
    is_windows = sys.platform == "win32"
    venv_activate = "venv\\Scripts\\activate" if is_windows else "source venv/bin/activate"
    
    steps = [
        ("python -m venv venv", "Creating virtual environment"),
        (f"{venv_activate} && pip install --upgrade pip", "Upgrading pip"),
        (f"{venv_activate} && pip install -e '.[dev]'", "Installing dependencies"),
        (f"{venv_activate} && pytest", "Running tests"),
    ]
    
    for cmd, desc in steps:
        if not run_command(cmd, desc):
            print(f"\n⚠️  Setup encountered an issue at: {desc}")
            print("Please check the error above and try again.")
            return 1
    
    print("""
╔══════════════════════════════════════════════════════╗
║              ✓ Setup Complete!                      ║
╚══════════════════════════════════════════════════════╝

Next steps:

1. Activate the virtual environment:
   Windows: venv\\Scripts\\activate
   Unix:    source venv/bin/activate

2. Try the interactive CLI:
   python examples/cli.py

3. Run an example:
   python examples/03_data_crew.py

4. Explore the documentation:
   - README.md      - Overview and quick start
   - ARCHITECTURE.md - System design
   - examples/      - Code examples

5. Read the code:
   - src/core/      - Engine and orchestration
   - src/agents/    - AI agents
   - src/connectors/ - Data source adapters

Happy querying! 🌊
""")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())

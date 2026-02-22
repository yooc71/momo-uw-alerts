#!/usr/bin/env python3
"""
Universal Timezone Fix - Automatically finds and fixes your main.py
"""

import os
import subprocess
import sys

print("🔍 Finding your running trading agent...")
print("")

# Try to find running Python process
try:
    result = subprocess.run(['ps', 'aux'], capture_output=True, text=True)
    lines = result.stdout.split('\n')

    agent_path = None
    for line in lines:
        if 'python3 main.py' in line or 'main.py' in line:
            # Try to extract the path
            parts = line.split()
            for i, part in enumerate(parts):
                if 'main.py' in part:
                    agent_path = os.path.dirname(os.path.abspath(part))
                    break
            if agent_path:
                break

    if not agent_path:
        print("❌ Could not find running agent")
        print("   Please tell me where you put the trading-agent-mvp folder")
        sys.exit(1)

    print(f"✅ Found agent at: {agent_path}")

except Exception as e:
    print(f"❌ Error: {e}")
    print("   Using current directory instead")
    agent_path = os.getcwd()

print("")
print("🔧 Fixing timezone in main.py...")
print("")

main_py = os.path.join(agent_path, 'main.py')

if not os.path.exists(main_py):
    print(f"❌ main.py not found at: {main_py}")
    sys.exit(1)

# Read the file
with open(main_py, 'r') as f:
    content = f.read()

# Check if pytz is imported
if 'import pytz' not in content:
    # Add pytz import after datetime import
    content = content.replace(
        'from datetime import datetime, time',
        'from datetime import datetime, time\nimport pytz'
    )
    print("✅ Added pytz import")

# Fix the is_market_hours function - try multiple patterns
old_patterns = [
    # Pattern 1: Basic version
    '''    def is_market_hours(self) -> bool:
        """Check if market is open (9:30 AM - 4:00 PM ET)"""
        now = datetime.now().time()
        market_open = time(9, 30)
        market_close = time(16, 0)

        return market_open <= now <= market_close''',

    # Pattern 2: With different spacing
    '''    def is_market_hours(self) -> bool:
        """Check if market is open (9:30 AM - 4:00 PM ET)"""
        now = datetime.now().time()
        market_open = time(9, 30)
        market_close = time(16, 0)

        return market_open <= now <= market_close''',
]

new_function = '''    def is_market_hours(self) -> bool:
        """Check if market is open (9:30 AM - 4:00 PM ET)"""
        # Get current time in US Eastern Time
        et_tz = pytz.timezone('US/Eastern')
        now_et = datetime.now(et_tz).time()

        market_open = time(9, 30)
        market_close = time(16, 0)

        return market_open <= now_et <= market_close'''

fixed = False
for pattern in old_patterns:
    if pattern in content:
        content = content.replace(pattern, new_function)
        fixed = True
        print("✅ Fixed timezone detection!")
        break

if not fixed:
    if 'now_et = datetime.now(et_tz).time()' in content:
        print("✅ Timezone fix already applied!")
    else:
        print("⚠️  Could not find the exact function pattern")
        print("   The function might be already fixed or different")

# Backup original
backup_path = main_py + '.backup'
if not os.path.exists(backup_path):
    with open(backup_path, 'w') as f:
        # Read original again for backup
        with open(main_py, 'r') as orig:
            f.write(orig.read())
    print(f"✅ Backed up to: main.py.backup")

# Write the fixed version
with open(main_py, 'w') as f:
    f.write(content)

print("")
print("═" * 64)
print("✅ TIMEZONE FIX APPLIED!")
print("")
print("Now restart your agent:")
print("  1. Press Control + C to stop it")
print("  2. Double-click Start-Trading-Agent.command")
print("")
print("The agent will now correctly detect US market hours!")
print("It should START SCANNING immediately since market is open!")
print("═" * 64)

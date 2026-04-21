#!/usr/bin/env python3
"""Check if admin panel is running"""

import requests

try:
    response = requests.get('http://localhost:5000/', timeout=2)
    if response.status_code == 200:
        print("✅ Admin panel is running on http://localhost:5000")
    else:
        print(f"⚠️  Admin panel responded with status: {response.status_code}")
except requests.exceptions.ConnectionError:
    print("❌ Admin panel is NOT running")
    print("\nTo start it:")
    print("  cd admin-panel")
    print("  python app_simple.py")
except Exception as e:
    print(f"❌ Error: {e}")

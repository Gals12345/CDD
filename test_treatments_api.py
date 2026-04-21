#!/usr/bin/env python3
"""Test if treatments API is working"""

import requests
import json

print("Testing Treatments API...")
print("="*60)

# Test 1: Check if admin panel is running
try:
    response = requests.get('http://localhost:5000/api/android/download-treatments', timeout=5)
    if response.status_code == 200:
        print("✅ Admin panel is running")
        print("✅ Treatments API is accessible")
        
        # Save the file
        with open('test_treatments_download.json', 'w') as f:
            f.write(response.text)
        
        # Parse and display
        data = response.json()
        print(f"\n✅ Treatments available: {len(data.get('treatments', []))}")
        print("\nTreatments:")
        for t in data.get('treatments', []):
            print(f"  - {t['disease_name']} ({t['crop_type']})")
            print(f"    Treatment preview: {t['treatment'][:80]}...")
            print()
    else:
        print(f"❌ API returned status code: {response.status_code}")
except requests.exceptions.ConnectionError:
    print("❌ Cannot connect to admin panel")
    print("   Make sure it's running: cd admin-panel && python app_simple.py")
except Exception as e:
    print(f"❌ Error: {e}")

print("="*60)

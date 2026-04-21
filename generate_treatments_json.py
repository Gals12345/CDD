#!/usr/bin/env python3
"""Generate treatments.json file for testing"""

import sqlite3
import json
from datetime import datetime

# Connect to database
conn = sqlite3.connect('admin-panel/admin_panel.db')
cursor = conn.cursor()

# Get all treatments
cursor.execute('SELECT disease_name, crop_type, treatment FROM treatment_recommendation')
rows = cursor.fetchall()

# Create JSON structure
treatments_data = {
    'version': '1.0',
    'updated_at': datetime.now().isoformat(),
    'treatments': [{
        'disease_name': row[0],
        'crop_type': row[1],
        'treatment': row[2]
    } for row in rows]
}

# Save to file
with open('treatments.json', 'w') as f:
    json.dump(treatments_data, f, indent=2)

print(f"✅ Generated treatments.json with {len(rows)} treatments")
print(f"✅ File saved to: treatments.json")
print(f"\nTreatments included:")
for row in rows:
    print(f"  - {row[0]} ({row[1]})")

conn.close()

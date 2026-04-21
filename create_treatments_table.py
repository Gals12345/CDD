#!/usr/bin/env python3
"""Create treatments table and add sample data"""

import sqlite3
from datetime import datetime

# Connect to database
conn = sqlite3.connect('admin-panel/admin_panel.db')
cursor = conn.cursor()

# Create table
cursor.execute('''
CREATE TABLE IF NOT EXISTS treatment_recommendation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    disease_name VARCHAR(100) NOT NULL UNIQUE,
    crop_type VARCHAR(50) NOT NULL,
    treatment TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
''')

print("✅ Treatment table created")

# Add sample treatments for Papaya diseases
treatments = [
    {
        'disease_name': 'Bacterial Spot',
        'crop_type': 'Papaya',
        'treatment': '''Treatment for Papaya Bacterial Spot:

1. Remove and destroy infected leaves immediately
2. Apply copper-based bactericides (Copper hydroxide or Copper oxychloride)
3. Spray every 7-10 days during wet weather
4. Improve air circulation by proper spacing
5. Avoid overhead irrigation
6. Use disease-free planting material
7. Apply organic mulch to prevent soil splash
8. Sanitize pruning tools between plants

Prevention:
- Plant resistant varieties
- Maintain proper plant nutrition
- Ensure good drainage
- Remove plant debris regularly'''
    },
    {
        'disease_name': 'papaya_bacterial_spot',
        'crop_type': 'Papaya',
        'treatment': '''Treatment for Papaya Bacterial Spot:

1. Remove and destroy infected leaves immediately
2. Apply copper-based bactericides (Copper hydroxide or Copper oxychloride)
3. Spray every 7-10 days during wet weather
4. Improve air circulation by proper spacing
5. Avoid overhead irrigation
6. Use disease-free planting material
7. Apply organic mulch to prevent soil splash
8. Sanitize pruning tools between plants

Prevention:
- Plant resistant varieties
- Maintain proper plant nutrition
- Ensure good drainage
- Remove plant debris regularly'''
    },
    {
        'disease_name': 'Fungal',
        'crop_type': 'Papaya',
        'treatment': '''Treatment for Papaya Fungal Disease:

1. Remove infected plant parts and destroy them
2. Apply fungicides: Mancozeb, Chlorothalonil, or Azoxystrobin
3. Spray at 10-14 day intervals
4. Improve air circulation around plants
5. Reduce humidity by proper spacing
6. Water at base of plant, avoid wetting leaves
7. Apply neem oil as organic alternative
8. Ensure proper drainage

Prevention:
- Use disease-resistant varieties
- Maintain plant vigor with balanced fertilization
- Prune to improve air flow
- Remove fallen leaves and debris
- Rotate crops if possible'''
    },
    {
        'disease_name': 'papaya_fungal',
        'crop_type': 'Papaya',
        'treatment': '''Treatment for Papaya Fungal Disease:

1. Remove infected plant parts and destroy them
2. Apply fungicides: Mancozeb, Chlorothalonil, or Azoxystrobin
3. Spray at 10-14 day intervals
4. Improve air circulation around plants
5. Reduce humidity by proper spacing
6. Water at base of plant, avoid wetting leaves
7. Apply neem oil as organic alternative
8. Ensure proper drainage

Prevention:
- Use disease-resistant varieties
- Maintain plant vigor with balanced fertilization
- Prune to improve air flow
- Remove fallen leaves and debris
- Rotate crops if possible'''
    }
]

# Insert treatments
for t in treatments:
    try:
        cursor.execute('''
            INSERT INTO treatment_recommendation (disease_name, crop_type, treatment)
            VALUES (?, ?, ?)
        ''', (t['disease_name'], t['crop_type'], t['treatment']))
        print(f"✅ Added treatment for: {t['disease_name']}")
    except sqlite3.IntegrityError:
        print(f"⚠️  Treatment already exists: {t['disease_name']}")

conn.commit()

# Verify
cursor.execute('SELECT disease_name, crop_type FROM treatment_recommendation')
rows = cursor.fetchall()
print(f"\n✅ Total treatments in database: {len(rows)}")
for row in rows:
    print(f"   - {row[0]} ({row[1]})")

conn.close()
print("\n✅ Done!")

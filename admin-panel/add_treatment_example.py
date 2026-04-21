#!/usr/bin/env python3
"""
Example script to add treatment recommendations to the database
"""

from app_simple import db, app, TreatmentRecommendation

# Example treatments
treatments = [
    {
        'disease_name': 'Bacterial Spot',
        'crop_type': 'Papaya',
        'treatment': 'Apply copper-based bactericide. Remove and destroy infected plant parts. Improve air circulation and avoid overhead watering. Use disease-free seeds and resistant varieties when available.'
    },
    {
        'disease_name': 'Papaya Ring Spot',
        'crop_type': 'Papaya',
        'treatment': 'Control aphid vectors using insecticidal soap or neem oil. Remove and destroy infected plants immediately. Use virus-resistant varieties. Maintain weed-free areas around plants.'
    }
]

def add_treatments():
    with app.app_context():
        for t in treatments:
            # Check if already exists
            existing = TreatmentRecommendation.query.filter_by(disease_name=t['disease_name']).first()
            if existing:
                print(f"⚠ Treatment for '{t['disease_name']}' already exists, skipping...")
                continue
            
            treatment = TreatmentRecommendation(
                disease_name=t['disease_name'],
                crop_type=t['crop_type'],
                treatment=t['treatment']
            )
            db.session.add(treatment)
            print(f"✓ Added treatment for '{t['disease_name']}'")
        
        db.session.commit()
        print("\n✓ All treatments added successfully!")
        print("\nYou can now:")
        print("  1. View treatments at: http://localhost:5000/api/treatments")
        print("  2. Android app will fetch them automatically")

if __name__ == '__main__':
    add_treatments()

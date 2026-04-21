#!/usr/bin/env python3
"""
Verify Model Size and Type
Checks if the model is real or demo
"""

import os
import sqlite3

db_path = 'admin-panel/admin_panel.db'

if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("="*60)
    print("MODEL VERIFICATION")
    print("="*60)
    
    # Get active model
    cursor.execute("""
        SELECT mv.id, mv.version, mv.model_size_mb, mv.accuracy,
               tj.tflite_path, tj.labels_path, tj.status
        FROM model_version mv
        JOIN training_job tj ON mv.training_job_id = tj.id
        WHERE mv.is_active = 1
    """)
    
    result = cursor.fetchone()
    
    if result:
        model_id, version, size_mb, accuracy, tflite_path, labels_path, status = result
        
        print(f"\nActive Model: {version}")
        print(f"Database Size: {size_mb} MB")
        print(f"Accuracy: {accuracy}")
        print(f"Training Status: {status}")
        print()
        
        # Check actual file
        if tflite_path and os.path.exists(tflite_path):
            actual_size = os.path.getsize(tflite_path) / (1024 * 1024)
            print(f"Actual File Size: {actual_size:.2f} MB")
            print(f"File Path: {tflite_path}")
            
            # Check if it's a real TFLite model
            with open(tflite_path, 'rb') as f:
                header = f.read(8)
                
            if header[:4] == b'TFL3':
                print("✅ Valid TFLite header detected")
                
                # Check file content
                with open(tflite_path, 'rb') as f:
                    content = f.read(100)
                
                if b'DEMO' in content or b'demo' in content:
                    print("⚠️  WARNING: This appears to be a DEMO model")
                    print("   Real training may not have occurred")
                else:
                    print("✅ Appears to be a real trained model")
            else:
                print("❌ Invalid TFLite format")
            
            # Check labels
            if labels_path and os.path.exists(labels_path):
                with open(labels_path, 'r') as f:
                    classes = [line.strip() for line in f if line.strip()]
                print(f"\nNumber of Classes: {len(classes)}")
                print(f"Classes: {', '.join(classes[:5])}")
                if len(classes) > 5:
                    print(f"         ... and {len(classes) - 5} more")
                
                # Estimate expected size
                expected_size = 2 + (len(classes) * 0.5)  # Rough estimate
                print(f"\nExpected Size: {expected_size:.1f} - {expected_size * 2:.1f} MB")
                
                if actual_size < expected_size:
                    print("⚠️  Model is smaller than expected")
                    print("   This might be a demo/placeholder model")
                else:
                    print("✅ Model size is reasonable")
            
        else:
            print("❌ Model file not found")
    else:
        print("No active model found")
    
    conn.close()
else:
    print(f"Database not found: {db_path}")

print("\n" + "="*60)

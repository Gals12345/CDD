#!/usr/bin/env python3
"""
Command-line dataset uploader
Bypasses web interface for large files
"""

import os
import sys
import zipfile
import shutil
from datetime import datetime
import sqlite3
import json

def extract_dataset(zip_path, extract_to):
    """Extract dataset and organize by class folders"""
    print(f"Extracting {zip_path}...")
    print(f"This may take a while for large files...")
    
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_to)
    
    print("✅ Extraction complete")
    
    # Count images and get class names
    classes = []
    image_count = 0
    
    print("\nScanning for classes and images...")
    for root, dirs, files in os.walk(extract_to):
        # Skip hidden and system directories
        dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['__pycache__', 'backups']]
        
        if files and any(f.lower().endswith(('.jpg', '.jpeg', '.png')) for f in files):
            class_name = os.path.basename(root)
            if class_name not in classes:
                classes.append(class_name)
                img_count = len([f for f in files if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
                print(f"  Found class: {class_name} ({img_count} images)")
            image_count += len([f for f in files if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
    
    return classes, image_count

def add_to_database(name, description, classes, image_count, file_path):
    """Add dataset to database"""
    print("\nAdding to database...")
    
    conn = sqlite3.connect('admin_panel.db')
    cursor = conn.cursor()
    
    # Insert dataset
    cursor.execute('''
        INSERT INTO dataset (name, description, created_at, status, image_count, classes, file_path)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (
        name,
        description,
        datetime.now(),
        'ready',
        image_count,
        json.dumps(classes),
        file_path
    ))
    
    conn.commit()
    dataset_id = cursor.lastrowid
    conn.close()
    
    print(f"✅ Dataset added to database (ID: {dataset_id})")
    return dataset_id

def main():
    print("="*60)
    print("Command-Line Dataset Uploader")
    print("="*60)
    print()
    
    # Get zip file path
    if len(sys.argv) > 1:
        zip_path = sys.argv[1]
    else:
        zip_path = input("Enter path to ZIP file: ").strip().strip('"')
    
    # Validate file
    if not os.path.exists(zip_path):
        print(f"❌ Error: File not found: {zip_path}")
        return
    
    if not zip_path.lower().endswith('.zip'):
        print(f"❌ Error: File must be a ZIP file")
        return
    
    file_size_mb = os.path.getsize(zip_path) / (1024 * 1024)
    print(f"File: {os.path.basename(zip_path)}")
    print(f"Size: {file_size_mb:.2f} MB")
    print()
    
    # Get dataset info
    name = input("Dataset name (or press Enter to use filename): ").strip()
    if not name:
        name = os.path.splitext(os.path.basename(zip_path))[0]
    
    description = input("Description (optional): ").strip()
    
    print()
    print("="*60)
    print("Starting upload process...")
    print("="*60)
    print()
    
    try:
        # Create extraction directory
        extract_path = os.path.join('datasets', f'dataset_{datetime.now().strftime("%Y%m%d_%H%M%S")}')
        os.makedirs(extract_path, exist_ok=True)
        
        # Extract dataset
        classes, image_count = extract_dataset(zip_path, extract_path)
        
        if len(classes) < 2:
            print(f"\n❌ Error: Dataset must contain at least 2 class folders")
            print(f"   Found: {classes}")
            shutil.rmtree(extract_path)
            return
        
        # Add to database
        dataset_id = add_to_database(name, description, classes, image_count, extract_path)
        
        print()
        print("="*60)
        print("✅ Upload Complete!")
        print("="*60)
        print(f"Dataset ID: {dataset_id}")
        print(f"Name: {name}")
        print(f"Classes: {len(classes)}")
        print(f"Images: {image_count}")
        print(f"Location: {extract_path}")
        print()
        print("Classes found:")
        for cls in classes:
            print(f"  - {cls}")
        print()
        print("You can now train a model using this dataset in the admin panel!")
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()

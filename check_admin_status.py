#!/usr/bin/env python3
"""
Admin Panel Status Checker
Verifies all components are working correctly
"""

import os
import sys
import sqlite3
from datetime import datetime

def check_file_structure():
    """Check if all required files and folders exist"""
    print("\n" + "="*60)
    print("FILE STRUCTURE CHECK")
    print("="*60)
    
    required_files = [
        'admin-panel/app_simple.py',
        'admin-panel/training_worker.py',
        'admin-panel/run.py',
        'admin-panel/templates/index.html',
        'admin-panel/templates/login.html'
    ]
    
    required_dirs = [
        'admin-panel/uploads',
        'admin-panel/models',
        'admin-panel/datasets',
        'admin-panel/static',
        'admin-panel/templates'
    ]
    
    all_good = True
    
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file}")
        else:
            print(f"❌ {file} - MISSING")
            all_good = False
    
    for dir in required_dirs:
        if os.path.exists(dir):
            print(f"✅ {dir}/")
        else:
            print(f"⚠️  {dir}/ - Creating...")
            os.makedirs(dir, exist_ok=True)
    
    return all_good

def check_dependencies():
    """Check if all required Python packages are installed"""
    print("\n" + "="*60)
    print("DEPENDENCIES CHECK")
    print("="*60)
    
    required = {
        'flask': 'Flask',
        'flask_cors': 'Flask-CORS',
        'flask_sqlalchemy': 'Flask-SQLAlchemy',
        'werkzeug': 'Werkzeug',
        'PIL': 'Pillow',
        'numpy': 'numpy'
    }
    
    all_good = True
    
    for module, package in required.items():
        try:
            __import__(module)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - NOT INSTALLED")
            all_good = False
    
    # Check optional dependencies
    try:
        import tensorflow as tf
        print(f"✅ TensorFlow {tf.__version__} - Real training available")
    except ImportError:
        print(f"⚠️  TensorFlow - NOT INSTALLED (demo mode only)")
    
    return all_good

def check_database():
    """Check database status"""
    print("\n" + "="*60)
    print("DATABASE CHECK")
    print("="*60)
    
    db_path = 'admin-panel/admin_panel.db'
    
    if not os.path.exists(db_path):
        print(f"⚠️  Database not found at: {db_path}")
        print(f"   It will be created on first run")
        return True
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        print(f"✅ Database found: {db_path}")
        print(f"   Size: {os.path.getsize(db_path) / 1024:.2f} KB")
        print(f"   Tables: {', '.join(tables)}")
        
        # Get counts
        if 'dataset' in tables:
            cursor.execute("SELECT COUNT(*) FROM dataset")
            dataset_count = cursor.fetchone()[0]
            print(f"   Datasets: {dataset_count}")
        
        if 'training_job' in tables:
            cursor.execute("SELECT COUNT(*) FROM training_job")
            job_count = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM training_job WHERE status='completed'")
            completed_count = cursor.fetchone()[0]
            print(f"   Training Jobs: {job_count} ({completed_count} completed)")
        
        if 'model_version' in tables:
            cursor.execute("SELECT COUNT(*) FROM model_version")
            model_count = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM model_version WHERE is_active=1")
            active_count = cursor.fetchone()[0]
            print(f"   Models: {model_count} ({active_count} active)")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False

def check_models():
    """Check model files"""
    print("\n" + "="*60)
    print("MODEL FILES CHECK")
    print("="*60)
    
    models_dir = 'admin-panel/models'
    
    if not os.path.exists(models_dir):
        print(f"⚠️  Models directory not found")
        return True
    
    tflite_files = [f for f in os.listdir(models_dir) if f.endswith('.tflite')]
    label_files = [f for f in os.listdir(models_dir) if f.endswith('.txt')]
    
    print(f"TFLite models: {len(tflite_files)}")
    print(f"Label files: {len(label_files)}")
    
    if tflite_files:
        print("\nRecent models:")
        for file in sorted(tflite_files)[-5:]:
            size = os.path.getsize(os.path.join(models_dir, file)) / (1024 * 1024)
            print(f"  - {file} ({size:.2f} MB)")
    
    return True

def check_datasets():
    """Check dataset files"""
    print("\n" + "="*60)
    print("DATASET FILES CHECK")
    print("="*60)
    
    datasets_dir = 'admin-panel/datasets'
    
    if not os.path.exists(datasets_dir):
        print(f"⚠️  Datasets directory not found")
        return True
    
    datasets = [d for d in os.listdir(datasets_dir) if os.path.isdir(os.path.join(datasets_dir, d))]
    
    print(f"Datasets found: {len(datasets)}")
    
    if datasets:
        print("\nRecent datasets:")
        for dataset in sorted(datasets)[-5:]:
            dataset_path = os.path.join(datasets_dir, dataset)
            # Count images
            image_count = 0
            for root, dirs, files in os.walk(dataset_path):
                image_count += len([f for f in files if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
            print(f"  - {dataset} ({image_count} images)")
    
    return True

def main():
    """Main status check"""
    print("\n" + "="*60)
    print("ADMIN PANEL STATUS CHECK")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    checks = [
        ("File Structure", check_file_structure),
        ("Dependencies", check_dependencies),
        ("Database", check_database),
        ("Models", check_models),
        ("Datasets", check_datasets)
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ Error checking {name}: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    
    all_passed = all(result for _, result in results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    print("\n" + "="*60)
    
    if all_passed:
        print("✅ All checks passed! Admin panel is ready to use.")
        print("\nTo start the admin panel:")
        print("  Windows: START_ADMIN_PANEL.bat")
        print("  Linux/Mac: python admin-panel/run.py")
    else:
        print("⚠️  Some checks failed. Please fix the issues above.")
        print("\nTo install missing dependencies:")
        print("  pip install flask flask-cors flask-sqlalchemy werkzeug pillow numpy")
        print("\nFor training support:")
        print("  pip install tensorflow")
    
    print("="*60 + "\n")

if __name__ == '__main__':
    main()

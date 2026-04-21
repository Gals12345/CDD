#!/usr/bin/env python3
"""
Reliable Admin Panel Launcher
Ensures all dependencies and database are properly initialized
"""

import os
import sys

def check_dependencies():
    """Check if all required packages are installed"""
    required = {
        'flask': 'Flask',
        'flask_cors': 'Flask-CORS',
        'flask_sqlalchemy': 'Flask-SQLAlchemy',
        'werkzeug': 'Werkzeug',
        'PIL': 'Pillow',
        'numpy': 'numpy'
    }
    
    missing = []
    for module, package in required.items():
        try:
            __import__(module)
        except ImportError:
            missing.append(package)
    
    if missing:
        print("❌ Missing required packages:")
        for pkg in missing:
            print(f"   - {pkg}")
        print("\n💡 Install with: pip install " + " ".join(missing))
        return False
    
    # Check for TensorFlow (optional for training)
    try:
        import tensorflow
        print("✅ TensorFlow available - Real training enabled")
    except ImportError:
        print("⚠️  TensorFlow not available - Demo mode only")
    
    return True

def initialize_database():
    """Initialize database with proper schema"""
    from app_simple import app, db
    
    with app.app_context():
        # Create all tables
        db.create_all()
        print("✅ Database initialized")

def main():
    """Main entry point"""
    print("="*60)
    print("Crop Disease Detection Admin Panel")
    print("="*60)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Initialize database
    try:
        initialize_database()
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        sys.exit(1)
    
    # Start application
    from app_simple import app
    
    print("\n" + "="*60)
    print("🚀 Starting Admin Panel")
    print("📊 Dashboard: http://localhost:5000")
    print("👤 Default Login: admin / admin123")
    print("📱 Android API: http://localhost:5000/api/android/")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)

if __name__ == '__main__':
    main()

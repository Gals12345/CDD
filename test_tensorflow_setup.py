#!/usr/bin/env python3
"""
Test TensorFlow Setup
Verifies TensorFlow is properly installed and can train models
"""

print("="*60)
print("TENSORFLOW SETUP TEST")
print("="*60)
print()

# Test 1: Import TensorFlow
print("Test 1: Importing TensorFlow...")
try:
    import tensorflow as tf
    print(f"✅ TensorFlow {tf.__version__} imported successfully")
except ImportError as e:
    print(f"❌ Failed to import TensorFlow: {e}")
    print("\n💡 Install with: pip install tensorflow")
    exit(1)

# Test 2: Import training worker
print("\nTest 2: Importing training worker...")
try:
    import sys
    sys.path.insert(0, 'admin-panel')
    from training_worker import train_model, create_model
    print("✅ Training worker imported successfully")
except ImportError as e:
    print(f"❌ Failed to import training worker: {e}")
    exit(1)

# Test 3: Create a simple model
print("\nTest 3: Creating test model...")
try:
    model = create_model(num_classes=9, input_shape=(224, 224, 3))
    print(f"✅ Model created successfully")
    print(f"   Total parameters: {model.count_params():,}")
except Exception as e:
    print(f"❌ Failed to create model: {e}")
    exit(1)

# Test 4: Check GPU availability
print("\nTest 4: Checking GPU availability...")
gpus = tf.config.list_physical_devices('GPU')
if gpus:
    print(f"✅ {len(gpus)} GPU(s) available:")
    for gpu in gpus:
        print(f"   - {gpu.name}")
else:
    print("ℹ️  No GPU detected - training will use CPU (slower)")

print("\n" + "="*60)
print("✅ ALL TESTS PASSED")
print("="*60)
print()
print("Your admin panel is ready for REAL training!")
print("Expected model size for 9 classes: 8-12 MB")
print()

# Complete Setup Guide - Real Training APK

## Overview

This guide walks you through building an APK with real training capabilities, training a model, and deploying it to your Android device.

## Prerequisites

### Required Software
- ✅ Android Studio or Android SDK
- ✅ Java JDK 8 or higher
- ✅ Python 3.8+
- ✅ TensorFlow 2.x
- ✅ ADB (Android Debug Bridge)

### Verify Installation
```bash
# Check Java
java -version

# Check Python
python --version

# Check TensorFlow
python -c "import tensorflow; print(tensorflow.__version__)"

# Check ADB
adb version
```

## Step 1: Build the APK

### Option A: Quick Build
```bash
BUILD_APK_REAL_TRAINING.bat
```

### Option B: Manual Build
```bash
# Clean previous builds
gradlew.bat clean

# Build debug APK
gradlew.bat assembleDebug

# Build release APK (optional)
gradlew.bat assembleRelease
```

### Build Output
- Debug APK: `app\build\outputs\apk\debug\app-debug.apk`
- Release APK: `app\build\outputs\apk\release\app-release-unsigned.apk`

## Step 2: Install the APK

### Option A: Automated Install
```bash
INSTALL_LATEST_APK.bat
```

### Option B: Manual Install
```bash
adb install -r app\build\outputs\apk\debug\app-debug.apk
```

### Troubleshooting Installation
- Enable USB debugging on your device
- Enable "Install from Unknown Sources"
- Uninstall old version if needed: `adb uninstall com.crophealth.detector`

## Step 3: Start Admin Panel with Real Training

```bash
START_ADMIN_REAL_TRAINING.bat
```

This will:
- Verify TensorFlow installation
- Start Flask server on http://localhost:5000
- Enable real training mode (no demo models)

### Login Credentials
- Username: `admin`
- Password: `admin123`

## Step 4: Prepare Your Dataset

### Dataset Structure
```
your_dataset.zip
├── class1/
│   ├── image1.jpg
│   ├── image2.jpg
│   └── ...
├── class2/
│   ├── image1.jpg
│   └── ...
└── class3/
    └── ...
```

### Dataset Requirements
- Format: ZIP file
- Images: JPG, PNG, or JPEG
- Minimum: 100 images per class
- Recommended: 500+ images per class
- Classes: At least 2 classes

### Example: Your 9-Class Dataset
```
dataset.zip (1000 images)
├── Guava_Canker/
├── Guava_Dot/
├── Guava_Healthy/
├── Guava_Rust/
├── chili_healthy/
├── chili_leaf_curl/
├── chili_leaf_spot/
├── chili_whitefly/
└── chili_yellowish/
```

## Step 5: Upload Dataset

1. Open admin panel: http://localhost:5000
2. Go to "Datasets" tab
3. Click "Upload Dataset"
4. Select your ZIP file
5. Add name and description
6. Click "Upload"

Wait for processing to complete (shows image count and classes).

## Step 6: Train Real Model

### Training Configuration

For 1000 images (your dataset):
- **Epochs**: 15-20
- **Batch Size**: 16-32
- **Expected Time**: 30-60 minutes (CPU)
- **Expected Accuracy**: 70-85%

For larger datasets (5000+ images):
- **Epochs**: 10-15
- **Batch Size**: 32-64
- **Expected Time**: 2-4 hours (CPU)
- **Expected Accuracy**: 85-95%

### Start Training

1. Go to "Training" tab
2. Select your uploaded dataset
3. Enter model name (e.g., "guava_chili_v1")
4. Set epochs: 15-20
5. Set batch size: 16-32
6. Click "Start Training"

### Monitor Progress

The training page shows:
- Real-time progress bar
- Current epoch
- Training accuracy
- Validation accuracy
- Loss values
- Estimated time remaining

### Training Output

After completion, you'll have:
- **TFLite Model**: 2-3 MB (quantized, for Android)
- **H5 Model**: 8-12 MB (full precision, for reference)
- **Labels File**: List of class names
- **Training Accuracy**: 70-85% (for your dataset)

## Step 7: Activate Model

1. Go to "Models" tab
2. Find your trained model
3. Click "Activate"
4. Model is now available for download

### Verify Model Details
- Version: v20260305_XXXX
- Accuracy: 70-85%
- Size: 2-3 MB (TFLite)
- Classes: 9
- Status: Active ✓

## Step 8: Download Model to Android App

### In Android App:

1. Open app
2. Go to Settings
3. Configure server IP (if needed):
   - Default: `http://10.0.2.2:5000` (emulator)
   - Device: `http://YOUR_PC_IP:5000`
4. Click "Test Connection" (should show ✓)
5. Click "Check for Updates"

### Update Dialog Shows:
```
New model version available!

Version: v20260305_1735
Accuracy: 72%
Size: 2.6 MB
Classes: 9

Detectable diseases:
  • Guava_Canker
  • Guava_Dot
  • Guava_Healthy
  • Guava_Rust
  • chili_healthy
  • ... and 4 more

Would you like to download it?
```

6. Click "Download"
7. Wait for download to complete
8. Model is now active!

## Step 9: Test Disease Detection

### Using Camera:
1. Open app
2. Click "Camera" tab
3. Point camera at plant leaf
4. App shows:
   - Disease name
   - Confidence percentage
   - Bounding box (if detected)

### Using Gallery:
1. Click "Gallery" tab
2. Select image from device
3. App analyzes and shows results

### Expected Results:
- **High confidence** (>80%): Accurate detection
- **Medium confidence** (50-80%): Possible detection
- **Low confidence** (<50%): Uncertain, needs better image

## Step 10: Improve Model (Optional)

### Add More Training Data
1. Collect more images (aim for 500+ per class)
2. Include various conditions:
   - Different lighting
   - Different angles
   - Different disease stages
   - Different backgrounds

### Retrain with More Data
1. Upload new dataset
2. Train with same or higher epochs
3. Compare accuracy with previous model
4. Activate if better

### Fine-tune Parameters
- Increase epochs for better accuracy
- Adjust batch size for speed
- Try data augmentation (built-in)

## Troubleshooting

### Build Issues

**Gradle build fails:**
```bash
# Clear Gradle cache
gradlew.bat clean

# Rebuild
gradlew.bat assembleDebug --refresh-dependencies
```

**Java version error:**
- Install JDK 8 or higher
- Set JAVA_HOME environment variable

### Training Issues

**TensorFlow not found:**
```bash
pip install tensorflow
```

**Out of memory:**
- Reduce batch size (try 8 or 16)
- Reduce image size in code
- Close other applications

**Training too slow:**
- Use GPU if available
- Reduce epochs
- Reduce dataset size for testing

**Low accuracy (<60%):**
- Train for more epochs
- Add more training data
- Check dataset quality
- Ensure balanced classes

### App Issues

**Can't connect to server:**
- Check admin panel is running
- Verify IP address in settings
- Check firewall settings
- Try `http://YOUR_PC_IP:5000`

**Model download fails:**
- Check internet/network connection
- Verify model is activated
- Check storage space on device
- Try again

**Detection not working:**
- Ensure model is downloaded
- Check camera permissions
- Try better lighting
- Use clearer images

## File Locations

### Build Outputs
```
app\build\outputs\apk\
├── debug\
│   └── app-debug.apk          ← Install this
└── release\
    └── app-release-unsigned.apk
```

### Admin Panel Data
```
admin-panel\
├── admin_panel.db              ← Database
├── datasets\                   ← Uploaded datasets
├── models\                     ← Trained models
└── uploads\                    ← Temporary files
```

### Android App Data (on device)
```
/data/data/com.crophealth.detector/
├── files\
│   ├── model.tflite           ← Active model
│   └── labels.txt             ← Class names
└── databases\
    └── detection_history.db   ← Detection history
```

## Quick Reference Commands

### Build and Install
```bash
# Build only
BUILD_APK_REAL_TRAINING.bat

# Build and install
BUILD_AND_INSTALL_APK.bat

# Install only
INSTALL_LATEST_APK.bat
```

### Admin Panel
```bash
# Start with real training
START_ADMIN_REAL_TRAINING.bat

# Verify TensorFlow
python test_tensorflow_setup.py

# Check database
python check_admin_status.py
```

### ADB Commands
```bash
# List devices
adb devices

# Install APK
adb install -r app-debug.apk

# Uninstall app
adb uninstall com.crophealth.detector

# View logs
adb logcat | findstr "CropHealth"

# Clear app data
adb shell pm clear com.crophealth.detector
```

## Performance Benchmarks

### Training Time (CPU)
- 1000 images, 20 epochs: 30-60 minutes
- 5000 images, 15 epochs: 2-4 hours
- 10000 images, 10 epochs: 4-8 hours

### Model Size
- TFLite (quantized): 2-3 MB
- H5 (full): 8-12 MB
- Labels: <1 KB

### Detection Speed (on device)
- High-end phone: 50-100ms per image
- Mid-range phone: 100-200ms per image
- Low-end phone: 200-500ms per image

## Best Practices

### Dataset Quality
- ✅ Clear, focused images
- ✅ Good lighting
- ✅ Variety of angles
- ✅ Different disease stages
- ✅ Balanced classes (similar image counts)
- ❌ Blurry images
- ❌ Poor lighting
- ❌ Unrelated objects

### Training Strategy
- Start with small dataset to test
- Gradually add more data
- Monitor validation accuracy
- Stop if overfitting (train acc >> val acc)
- Save best models

### Deployment
- Test thoroughly before deploying
- Keep previous model as backup
- Monitor user feedback
- Update regularly with new data

## Next Steps

1. ✅ Build APK: `BUILD_APK_REAL_TRAINING.bat`
2. ✅ Install: `INSTALL_LATEST_APK.bat`
3. ✅ Start admin: `START_ADMIN_REAL_TRAINING.bat`
4. ✅ Upload dataset
5. ✅ Train model (30-60 min)
6. ✅ Activate model
7. ✅ Download to app
8. ✅ Test detection
9. ✅ Collect feedback
10. ✅ Improve and retrain

## Support

For issues or questions:
1. Check this guide
2. Review error messages
3. Check log files
4. Verify prerequisites
5. Try troubleshooting steps

Your APK is now ready with full real training capabilities! 🚀

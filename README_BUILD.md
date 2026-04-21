# APK Build with Real Training - Quick Reference

## 🚀 Quick Start (Recommended)

Run this single command to do everything:
```bash
QUICK_START.bat
```

This will:
1. ✅ Verify your environment
2. ✅ Build the APK
3. ✅ Install to your device
4. ✅ Start the admin panel

## 📋 Step-by-Step

### 1. Verify Environment
```bash
VERIFY_BUILD_ENVIRONMENT.bat
```
Checks: Java, Python, TensorFlow, ADB, Gradle

### 2. Build APK
```bash
BUILD_APK_REAL_TRAINING.bat
```
Creates: `app\build\outputs\apk\debug\app-debug.apk`

### 3. Install APK
```bash
INSTALL_LATEST_APK.bat
```
Installs to connected Android device

### 4. Start Admin Panel
```bash
START_ADMIN_REAL_TRAINING.bat
```
Opens: http://localhost:5000

## 🎯 One-Command Options

### Build and Install
```bash
BUILD_AND_INSTALL_APK.bat
```

### Full Setup
```bash
QUICK_START.bat
```

## 📱 What You Get

### Android App Features
- ✅ Real-time disease detection
- ✅ Camera and gallery support
- ✅ Model update system
- ✅ Detection history
- ✅ Offline operation
- ✅ Settings and configuration

### Admin Panel Features
- ✅ Dataset upload and management
- ✅ Real TensorFlow training (no demos)
- ✅ Training progress monitoring
- ✅ Model versioning
- ✅ Model activation and distribution
- ✅ Download statistics

## 🔧 Training Your First Model

### 1. Prepare Dataset
```
your_dataset.zip
├── class1/
│   ├── img1.jpg
│   └── img2.jpg
├── class2/
│   └── ...
└── class3/
    └── ...
```

### 2. Upload to Admin Panel
- Go to http://localhost:5000
- Login: admin / admin123
- Datasets tab → Upload Dataset
- Select your ZIP file

### 3. Configure Training
For 1000 images:
- Epochs: 15-20
- Batch Size: 16-32
- Time: 30-60 minutes

For 5000+ images:
- Epochs: 10-15
- Batch Size: 32-64
- Time: 2-4 hours

### 4. Start Training
- Training tab → Select dataset
- Enter model name
- Set parameters
- Click "Start Training"

### 5. Activate Model
- Models tab → Find your model
- Click "Activate"
- Model is now available for download

### 6. Download to App
- Open Android app
- Settings → Check for Updates
- Download the new model
- Start detecting!

## 📊 Expected Results

### Model Sizes
- TFLite (for Android): 2-3 MB
- H5 (full model): 8-12 MB
- Labels file: <1 KB

### Accuracy
- Small dataset (1000 images): 70-85%
- Medium dataset (5000 images): 85-90%
- Large dataset (10000+ images): 90-95%

### Detection Speed
- High-end phone: 50-100ms
- Mid-range phone: 100-200ms
- Low-end phone: 200-500ms

## 🐛 Troubleshooting

### Build Fails
```bash
# Clean and rebuild
gradlew.bat clean
gradlew.bat assembleDebug --refresh-dependencies
```

### TensorFlow Not Found
```bash
pip install tensorflow
```

### ADB Not Found
- Install Android SDK Platform Tools
- Add to PATH environment variable

### Device Not Detected
```bash
# Check connected devices
adb devices

# Enable USB debugging on device
# Settings → Developer Options → USB Debugging
```

### Training Fails
- Reduce batch size (try 8 or 16)
- Check dataset structure
- Verify TensorFlow installation
- Check available RAM

### Low Accuracy
- Train for more epochs
- Add more training data
- Check dataset quality
- Ensure balanced classes

## 📁 File Locations

### APK Output
```
app\build\outputs\apk\
├── debug\app-debug.apk          ← Install this
└── release\app-release-unsigned.apk
```

### Admin Panel
```
admin-panel\
├── admin_panel.db               ← Database
├── datasets\                    ← Uploaded datasets
├── models\                      ← Trained models
└── app_simple.py                ← Main server
```

### Scripts
```
BUILD_APK_REAL_TRAINING.bat      ← Build APK
BUILD_AND_INSTALL_APK.bat        ← Build + Install
INSTALL_LATEST_APK.bat           ← Install only
START_ADMIN_REAL_TRAINING.bat    ← Start admin panel
VERIFY_BUILD_ENVIRONMENT.bat     ← Check setup
QUICK_START.bat                  ← Do everything
```

## 🎓 Best Practices

### Dataset Quality
- ✅ Clear, focused images
- ✅ Good lighting
- ✅ Multiple angles
- ✅ Various disease stages
- ✅ Balanced classes

### Training Strategy
- Start small to test
- Monitor validation accuracy
- Stop if overfitting
- Save best models
- Gradually add more data

### Deployment
- Test thoroughly
- Keep backup models
- Monitor user feedback
- Update regularly

## 📚 Documentation

- `COMPLETE_SETUP_GUIDE.md` - Full detailed guide
- `APK_BUILD_SUCCESS.md` - Previous build info
- `REAL_TRAINING_FIXED.md` - Training setup details
- `MODEL_UPDATE_ENHANCEMENT.md` - Update system info

## 🆘 Need Help?

1. Check `COMPLETE_SETUP_GUIDE.md`
2. Run `VERIFY_BUILD_ENVIRONMENT.bat`
3. Review error messages
4. Check log files
5. Verify prerequisites

## ✅ Checklist

Before building:
- [ ] Java installed
- [ ] Python installed
- [ ] TensorFlow installed
- [ ] ADB installed
- [ ] Device connected
- [ ] USB debugging enabled

Before training:
- [ ] Dataset prepared (ZIP)
- [ ] Admin panel running
- [ ] TensorFlow verified
- [ ] Enough disk space (5GB+)
- [ ] Enough RAM (8GB+)

Before deploying:
- [ ] Model trained successfully
- [ ] Model activated
- [ ] APK installed on device
- [ ] Server IP configured
- [ ] Connection tested

## 🎉 Success!

Your APK is ready with full real training capabilities!

Run `QUICK_START.bat` to begin! 🚀

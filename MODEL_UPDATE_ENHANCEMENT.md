# Model Update Enhancement - Class Information Display

## Overview
Enhanced the Android app's model update feature to display the number of detectable disease classes and their names when checking for updates.

## Changes Made

### 1. Admin Panel API Enhancement (`admin-panel/app_simple.py`)

Updated `/api/android/check-updates` endpoint to include:
- `num_classes`: Total number of disease classes the model can detect
- `class_names`: Array of class names (first 10 for preview)

The API now returns:
```json
{
  "has_update": true,
  "version": "v20260303_1430",
  "model_size_mb": 9.08,
  "accuracy": 0.813,
  "num_classes": 9,
  "class_names": [
    "Apple___Apple_scab",
    "Apple___Black_rot",
    "Corn___Common_rust",
    ...
  ],
  "download_url": "/api/android/download-model/1",
  "labels_url": "/api/android/download-labels/1"
}
```

### 2. Android ModelUpdateService Enhancement

**File**: `app/src/main/java/com/crophealth/detector/network/ModelUpdateService.kt`

Updated `ModelUpdate` data class to include:
```kotlin
data class ModelUpdate(
    val hasUpdate: Boolean,
    val version: String?,
    val modelSizeMb: Float?,
    val accuracy: Float?,
    val numClasses: Int?,           // NEW
    val classNames: List<String>?,  // NEW
    val downloadUrl: String?,
    val labelsUrl: String?
)
```

### 3. Settings Activity Enhancement

**File**: `app/src/main/java/com/crophealth/detector/ui/settings/SettingsActivity.kt`

#### Update Dialog Enhancement
The update available dialog now shows:
- Version number
- Accuracy percentage
- Model size in MB
- **Number of classes** (NEW)
- **First 5 detectable diseases** (NEW)
- Indication if there are more classes

Example dialog:
```
New model version available!

Version: v20260303_1430
Accuracy: 81%
Size: 9.1 MB
Classes: 9

Detectable diseases:
  • Apple___Apple_scab
  • Apple___Black_rot
  • Corn___Common_rust
  • Corn___Northern_Leaf_Blight
  • Grape___Black_rot
  • ... and 4 more

Would you like to download it?
```

#### Current Model Info Display
Added new function `updateClassCount()` that:
- Reads the local `labels.txt` file
- Counts the number of disease classes
- Displays in the Model Information card

### 4. Settings Layout Enhancement

**File**: `app/src/main/res/layout/activity_settings.xml`

Added new TextView in Model Information card:
```xml
<LinearLayout>
    <TextView
        android:text="Detectable Classes:"
        android:textColor="@color/text_secondary" />
    
    <TextView
        android:id="@+id/tv_model_classes"
        android:text="Loading..."
        android:textStyle="bold" />
</LinearLayout>
```

## User Experience Improvements

### Before Update Check:
- Shows current model's class count in Settings
- Example: "Detectable Classes: 9 diseases"

### During Update Check:
- Dialog shows new model's class count
- Preview of detectable diseases
- Clear comparison of what the new model can detect

### After Download:
- Automatically updates class count display
- Shows new model information immediately

## Benefits

1. **Transparency**: Users know exactly how many diseases the model can detect
2. **Informed Decisions**: Users can see what diseases are detectable before downloading
3. **Confidence**: Clear information builds trust in the AI model
4. **Comparison**: Easy to compare current vs. new model capabilities

## Testing

To test the enhancement:

1. **Start Admin Panel**:
   ```bash
   START_ADMIN_PANEL.bat
   ```

2. **Activate a Model** in the admin panel

3. **Open Android App** → Settings

4. **Check Current Info**:
   - Should show "Detectable Classes: X diseases"

5. **Click "Check for Updates"**:
   - Dialog should show class count and disease names

6. **Download Model**:
   - After download, class count should update automatically

## API Response Example

```json
{
  "has_update": true,
  "version": "v20260303_1430",
  "model_size_mb": 9.08,
  "accuracy": 0.813,
  "num_classes": 9,
  "class_names": [
    "Apple___Apple_scab",
    "Apple___Black_rot",
    "Corn___Common_rust",
    "Corn___Northern_Leaf_Blight",
    "Grape___Black_rot",
    "Grape___Leaf_blight",
    "Potato___Early_blight",
    "Potato___Late_blight",
    "Tomato___Bacterial_spot"
  ],
  "download_url": "/api/android/download-model/1",
  "labels_url": "/api/android/download-labels/1"
}
```

## Files Modified

1. `admin-panel/app_simple.py` - Enhanced API endpoint
2. `app/src/main/java/com/crophealth/detector/network/ModelUpdateService.kt` - Added class info fields
3. `app/src/main/java/com/crophealth/detector/ui/settings/SettingsActivity.kt` - Enhanced UI and dialog
4. `app/src/main/res/layout/activity_settings.xml` - Added class count display

## Next Steps

To use the enhanced features:

1. Restart the admin panel if it's running
2. Rebuild the Android app: `.\gradlew assembleDebug`
3. Install the new APK on your device
4. Test the model update flow

The Android app will now show comprehensive information about model updates, including the number of detectable disease classes!

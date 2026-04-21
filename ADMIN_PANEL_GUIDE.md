# Crop Disease Detection Admin Panel

## Overview
Web-based admin panel for managing datasets, training ML models, and distributing models to Android devices.

## Features
- ✅ Dataset upload and management
- ✅ Real ML model training with TensorFlow
- ✅ Model versioning and activation
- ✅ Android app integration (auto-sync)
- ✅ User authentication
- ✅ Database backup and export
- ✅ Training progress monitoring

## Quick Start

### 1. Install Dependencies

```bash
pip install flask flask-cors flask-sqlalchemy werkzeug pillow numpy
```

For real training support:
```bash
pip install tensorflow
```

### 2. Start Admin Panel

**Windows:**
```bash
START_ADMIN_PANEL.bat
```

**Linux/Mac:**
```bash
cd admin-panel
python run.py
```

### 3. Access Dashboard

Open browser: http://localhost:5000

Default login:
- Username: `admin`
- Password: `admin123`

⚠️ **Change the default password after first login!**

## Usage Guide

### Upload Dataset

1. Click "Upload Dataset" button
2. Select a ZIP file containing your dataset
3. Dataset structure:
   ```
   dataset.zip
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
4. Enter dataset name and description
5. Click "Upload"

### Start Training

1. Go to "Training" tab
2. Select a dataset from dropdown
3. Configure training parameters:
   - **Epochs**: Number of training iterations (default: 10)
   - **Batch Size**: Images per batch (default: 32)
4. Click "Start Training"
5. Monitor progress in real-time

### Training Parameters Guide

- **Epochs**: 
  - Small datasets (< 1000 images): 10-15 epochs
  - Medium datasets (1000-5000 images): 15-25 epochs
  - Large datasets (> 5000 images): 25-50 epochs

- **Batch Size**:
  - Low memory: 16-32
  - Normal: 32-64
  - High memory: 64-128

### Activate Model

1. Go to "Models" tab
2. Find your trained model
3. Click "Activate" button
4. Model is now available for Android app

### Android Integration

The admin panel provides automatic model sync for Android devices:

1. Ensure admin panel is running
2. Open Android app
3. Go to Settings
4. Enter admin panel IP address
5. Click "Check for Updates"
6. Download and install new model

**API Endpoints:**
- Check updates: `GET /api/android/check-updates`
- Download model: `GET /api/android/download-model/{model_id}`
- Download labels: `GET /api/android/download-labels/{model_id}`

## Database Management

### Backup Database

```bash
# Via web interface
Dashboard → Database → Backup

# Manual backup
cp admin-panel/admin_panel.db admin-panel/backups/backup_$(date +%Y%m%d).db
```

### Export Data

```bash
# Via API
curl http://localhost:5000/api/database/export > export.json
```

### Clear Database

⚠️ **Warning: This deletes all data!**

```bash
# Via API (requires authentication)
curl -X POST http://localhost:5000/api/database/clear
```

## Troubleshooting

### Training Fails

**Problem**: Training job fails immediately

**Solutions**:
1. Check dataset structure (must have class folders)
2. Verify images are valid (JPG, JPEG, PNG)
3. Ensure at least 2 classes with 10+ images each
4. Check TensorFlow installation: `python -c "import tensorflow"`

### Upload Fails

**Problem**: Dataset upload fails or times out

**Solutions**:
1. Check file size (max 5GB)
2. Verify ZIP file is not corrupted
3. Ensure proper folder structure
4. Check disk space

### Cannot Access Dashboard

**Problem**: Browser shows "Connection refused"

**Solutions**:
1. Verify admin panel is running
2. Check firewall settings
3. Try: http://127.0.0.1:5000
4. Check port 5000 is not in use

### Training Stuck

**Problem**: Training progress not updating

**Solutions**:
1. Check server logs for errors
2. Verify dataset path exists
3. Restart admin panel
4. Check system resources (RAM, CPU)

## System Requirements

### Minimum
- Python 3.8+
- 4GB RAM
- 10GB disk space
- CPU: Dual-core

### Recommended
- Python 3.9+
- 8GB+ RAM
- 50GB+ disk space
- CPU: Quad-core or better
- GPU: NVIDIA with CUDA support (for faster training)

## File Structure

```
admin-panel/
├── app_simple.py          # Main application
├── training_worker.py     # Training logic
├── run.py                 # Startup script
├── admin_panel.db         # SQLite database
├── templates/             # HTML templates
│   ├── index.html
│   └── login.html
├── static/                # CSS, JS, images
├── uploads/               # Temporary upload storage
├── datasets/              # Extracted datasets
├── models/                # Trained models
└── backups/               # Database backups
```

## API Reference

### Authentication

All API endpoints (except Android endpoints) require authentication.

**Login:**
```bash
POST /login
Content-Type: application/json

{
  "username": "admin",
  "password": "admin123"
}
```

### Datasets

**List datasets:**
```bash
GET /api/datasets
```

**Upload dataset:**
```bash
POST /api/datasets
Content-Type: multipart/form-data

file: <dataset.zip>
name: "My Dataset"
description: "Description"
```

**Delete dataset:**
```bash
DELETE /api/datasets/{dataset_id}
```

### Training

**Start training:**
```bash
POST /api/training/start
Content-Type: application/json

{
  "dataset_id": 1,
  "model_name": "my_model",
  "epochs": 10,
  "batch_size": 32
}
```

**Get training status:**
```bash
GET /api/training/status/{job_id}
```

**List training jobs:**
```bash
GET /api/training/jobs
```

### Models

**List models:**
```bash
GET /api/models
```

**Activate model:**
```bash
POST /api/models/{model_id}/activate
```

**Download model:**
```bash
GET /api/models/download/{model_id}
```

**Download labels:**
```bash
GET /api/models/download/{model_id}/labels
```

## Security Notes

1. **Change default password** immediately after first login
2. **Use HTTPS** in production (configure reverse proxy)
3. **Restrict network access** to trusted IPs
4. **Regular backups** of database and models
5. **Update dependencies** regularly for security patches

## Performance Tips

1. **Use GPU** for training (10-50x faster)
2. **Optimize batch size** based on available RAM
3. **Use data augmentation** for small datasets
4. **Monitor system resources** during training
5. **Clean up old models** to save disk space

## Support

For issues or questions:
1. Check troubleshooting section above
2. Review server logs for errors
3. Run status check: `python check_admin_status.py`
4. Verify all dependencies are installed

## License

This admin panel is part of the Crop Disease Detection system.

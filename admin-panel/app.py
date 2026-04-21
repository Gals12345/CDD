#!/usr/bin/env python3
"""
Crop Disease Detection Admin Panel
Web-based interface for training ML models and managing datasets
"""

import os
import json
import uuid
import threading
from datetime import datetime
from flask import Flask, request, jsonify, render_template, send_file
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
import tensorflow as tf
from tensorflow import keras
import numpy as np
from PIL import Image
import zipfile
import shutil
from pathlib import Path

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///admin_panel.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MODELS_FOLDER'] = 'models'
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024 * 1024  # 5GB max file size

# Initialize extensions
db = SQLAlchemy(app)
CORS(app)

# Create directories
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['MODELS_FOLDER'], exist_ok=True)
os.makedirs('datasets', exist_ok=True)
os.makedirs('static/js', exist_ok=True)
os.makedirs('static/css', exist_ok=True)
os.makedirs('templates', exist_ok=True)

# Database Models
class Dataset(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.now)
    status = db.Column(db.String(20), default='uploaded')  # uploaded, processing, ready
    image_count = db.Column(db.Integer, default=0)
    classes = db.Column(db.Text)  # JSON string of class names
    file_path = db.Column(db.String(200))

class TrainingJob(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.String(36), unique=True, nullable=False)
    dataset_id = db.Column(db.Integer, db.ForeignKey('dataset.id'), nullable=False)
    model_name = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(20), default='queued')  # queued, training, completed, failed
    progress = db.Column(db.Integer, default=0)
    accuracy = db.Column(db.Float)
    loss = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.now)
    completed_at = db.Column(db.DateTime)
    model_path = db.Column(db.String(200))
    tflite_path = db.Column(db.String(200))
    labels_path = db.Column(db.String(200))
    log_file = db.Column(db.String(200))

class ModelVersion(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    version = db.Column(db.String(20), nullable=False)
    training_job_id = db.Column(db.Integer, db.ForeignKey('training_job.id'), nullable=False)
    is_active = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    download_count = db.Column(db.Integer, default=0)
    accuracy = db.Column(db.Float)
    model_size_mb = db.Column(db.Float)

# Create tables
with app.app_context():
    db.create_all()

# Import training worker after app context is set up
try:
    from training_worker import train_model
    print("✅ Training worker imported successfully")
except ImportError as e:
    print(f"⚠️  Warning: Could not import training_worker: {e}")
    print("⚠️  Training will not work properly")
    train_model = None

# Utility Functions
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'zip', 'jpg', 'jpeg', 'png'}

def extract_dataset(zip_path, extract_to):
    """Extract dataset and organize by class folders"""
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_to)
    
    # Count images and get class names
    classes = []
    image_count = 0
    
    for root, dirs, files in os.walk(extract_to):
        if files and any(f.lower().endswith(('.jpg', '.jpeg', '.png')) for f in files):
            class_name = os.path.basename(root)
            if class_name not in classes:
                classes.append(class_name)
            image_count += len([f for f in files if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
    
    return classes, image_count

# API Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/datasets', methods=['GET'])
def get_datasets():
    datasets = Dataset.query.all()
    return jsonify([{
        'id': d.id,
        'name': d.name,
        'description': d.description,
        'status': d.status,
        'image_count': d.image_count,
        'classes': json.loads(d.classes) if d.classes else [],
        'created_at': d.created_at.isoformat()
    } for d in datasets])

@app.route('/api/datasets', methods=['POST'])
def upload_dataset():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    name = request.form.get('name', '')
    description = request.form.get('description', '')
    
    if file.filename == '' or not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file'}), 400
    
    # Save uploaded file
    filename = secure_filename(file.filename)
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(file_path)
    
    # Extract and process dataset
    extract_path = os.path.join('datasets', f'dataset_{datetime.now().strftime("%Y%m%d_%H%M%S")}')
    os.makedirs(extract_path, exist_ok=True)
    
    try:
        classes, image_count = extract_dataset(file_path, extract_path)
        
        # Create dataset record
        dataset = Dataset(
            name=name or filename,
            description=description,
            status='ready',
            image_count=image_count,
            classes=json.dumps(classes),
            file_path=extract_path
        )
        db.session.add(dataset)
        db.session.commit()
        
        # Clean up uploaded zip
        os.remove(file_path)
        
        return jsonify({
            'id': dataset.id,
            'message': 'Dataset uploaded successfully',
            'classes': classes,
            'image_count': image_count
        })
    
    except Exception as e:
        return jsonify({'error': f'Failed to process dataset: {str(e)}'}), 500

@app.route('/api/training/start', methods=['POST'])
def start_training():
    data = request.get_json()
    dataset_id = data.get('dataset_id')
    model_name = data.get('model_name', 'crop_disease_model')
    epochs = data.get('epochs', 10)  # Default 10 epochs
    batch_size = data.get('batch_size', 32)  # Default batch size 32
    
    dataset = Dataset.query.get(dataset_id)
    if not dataset:
        return jsonify({'error': 'Dataset not found'}), 404
    
    # Check if training_worker is available
    if train_model is None:
        return jsonify({'error': 'Training worker not available. Check server logs.'}), 500
    
    # Create training job
    job_id = str(uuid.uuid4())
    training_job = TrainingJob(
        job_id=job_id,
        dataset_id=dataset_id,
        model_name=model_name,
        status='queued'
    )
    db.session.add(training_job)
    db.session.commit()
    
    print(f"\n{'='*60}")
    print(f"Training Job Created: {job_id}")
    print(f"Dataset ID: {dataset_id}")
    print(f"Epochs: {epochs}, Batch Size: {batch_size}")
    print(f"{'='*60}\n")
    
    # Start training in background thread
    def train_in_background():
        """Background training function"""
        print(f"Background thread started for job {job_id}")
        
        with app.app_context():
            try:
                # Get fresh instances from database
                job = TrainingJob.query.filter_by(job_id=job_id).first()
                ds = Dataset.query.get(dataset_id)
                
                if not job or not ds:
                    print(f"❌ Job or dataset not found in background thread")
                    return
                
                print(f"✅ Job and dataset loaded")
                print(f"Dataset path: {ds.file_path}")
                
                # Parse classes
                classes = json.loads(ds.classes)
                print(f"Classes: {classes}")
                
                # Define paths
                model_path = os.path.join(app.config['MODELS_FOLDER'], f'{job_id}_model.h5')
                tflite_path = os.path.join(app.config['MODELS_FOLDER'], f'{job_id}_model.tflite')
                labels_path = os.path.join(app.config['MODELS_FOLDER'], f'{job_id}_labels.txt')
                
                print(f"Model will be saved to: {model_path}")
                
                # Train model
                print(f"Starting training...")
                success, accuracy, model_size = train_model(
                    job_id=job_id,
                    dataset_path=ds.file_path,
                    classes=classes,
                    model_path=model_path,
                    tflite_path=tflite_path,
                    labels_path=labels_path,
                    db_session=db.session,
                    training_job=job,
                    epochs=epochs,
                    batch_size=batch_size
                )
                
                if success:
                    print(f"✅ Training completed successfully")
                    # Create model version
                    version = ModelVersion(
                        version=f'v{datetime.now().strftime("%Y%m%d_%H%M")}',
                        training_job_id=job.id,
                        accuracy=accuracy,
                        model_size_mb=model_size
                    )
                    db.session.add(version)
                    db.session.commit()
                    print(f"✅ Model version created")
                else:
                    print(f"❌ Training failed")
                    
            except Exception as e:
                print(f"❌ Background training error: {e}")
                import traceback
                traceback.print_exc()
                
                if 'job' in locals() and job:
                    job.status = 'failed'
                    try:
                        db.session.commit()
                    except:
                        db.session.rollback()
    
    # Start background thread
    thread = threading.Thread(target=train_in_background, daemon=True)
    thread.start()
    print(f"✅ Background thread started")
    
    return jsonify({
        'job_id': job_id,
        'message': 'Training started in background',
        'epochs': epochs,
        'batch_size': batch_size
    })

@app.route('/api/training/status/<job_id>')
def get_training_status(job_id):
    job = TrainingJob.query.filter_by(job_id=job_id).first()
    if not job:
        return jsonify({'error': 'Job not found'}), 404
    
    return jsonify({
        'job_id': job.job_id,
        'status': job.status,
        'progress': job.progress,
        'accuracy': job.accuracy,
        'loss': job.loss,
        'created_at': job.created_at.isoformat(),
        'completed_at': job.completed_at.isoformat() if job.completed_at else None
    })

@app.route('/api/training/jobs')
def get_training_jobs():
    jobs = TrainingJob.query.order_by(TrainingJob.created_at.desc()).all()
    return jsonify([{
        'id': job.id,
        'job_id': job.job_id,
        'model_name': job.model_name,
        'status': job.status,
        'progress': job.progress,
        'accuracy': job.accuracy,
        'created_at': job.created_at.isoformat(),
        'completed_at': job.completed_at.isoformat() if job.completed_at else None
    } for job in jobs])

@app.route('/api/models')
def get_models():
    versions = ModelVersion.query.order_by(ModelVersion.created_at.desc()).all()
    return jsonify([{
        'id': v.id,
        'version': v.version,
        'is_active': v.is_active,
        'accuracy': v.accuracy,
        'model_size_mb': v.model_size_mb,
        'download_count': v.download_count,
        'created_at': v.created_at.isoformat()
    } for v in versions])

@app.route('/api/models/<int:model_id>/activate', methods=['POST'])
def activate_model(model_id):
    # Deactivate all models
    ModelVersion.query.update({'is_active': False})
    
    # Activate selected model
    model = ModelVersion.query.get(model_id)
    if not model:
        return jsonify({'error': 'Model not found'}), 404
    
    model.is_active = True
    db.session.commit()
    
    return jsonify({'message': 'Model activated successfully'})

@app.route('/api/models/download/<int:model_id>')
def download_model(model_id):
    model = ModelVersion.query.get(model_id)
    if not model:
        return jsonify({'error': 'Model not found'}), 404
    
    job = TrainingJob.query.get(model.training_job_id)
    if not job or not job.tflite_path:
        return jsonify({'error': 'Model file not found'}), 404
    
    # Increment download count
    model.download_count += 1
    db.session.commit()
    
    return send_file(job.tflite_path, as_attachment=True, 
                    download_name=f'crop_disease_model_{model.version}.tflite')

@app.route('/api/models/download/<int:model_id>/labels')
def download_labels(model_id):
    model = ModelVersion.query.get(model_id)
    if not model:
        return jsonify({'error': 'Model not found'}), 404
    
    job = TrainingJob.query.get(model.training_job_id)
    if not job or not job.labels_path:
        return jsonify({'error': 'Labels file not found'}), 404
    
    return send_file(job.labels_path, as_attachment=True, 
                    download_name=f'labels_{model.version}.txt')

@app.route('/api/android/check-updates')
def check_updates():
    """API endpoint for Android app to check for model updates"""
    active_model = ModelVersion.query.filter_by(is_active=True).first()
    if not active_model:
        return jsonify({'has_update': False})
    
    return jsonify({
        'has_update': True,
        'version': active_model.version,
        'model_size_mb': active_model.model_size_mb,
        'accuracy': active_model.accuracy,
        'download_url': f'/api/android/download-model/{active_model.id}',
        'labels_url': f'/api/android/download-labels/{active_model.id}'
    })

@app.route('/api/android/download-model/<int:model_id>')
def android_download_model(model_id):
    """API endpoint for Android app to download model"""
    return download_model(model_id)

@app.route('/api/android/download-labels/<int:model_id>')
def android_download_labels(model_id):
    """API endpoint for Android app to download labels"""
    return download_labels(model_id)

# Delete endpoints
@app.route('/api/datasets/<int:dataset_id>', methods=['DELETE'])
def delete_dataset(dataset_id):
    """Delete a dataset and its associated files"""
    dataset = Dataset.query.get(dataset_id)
    if not dataset:
        return jsonify({'error': 'Dataset not found'}), 404
    
    try:
        # Delete dataset files
        if dataset.file_path and os.path.exists(dataset.file_path):
            shutil.rmtree(dataset.file_path)
        
        # Check if there are training jobs using this dataset
        jobs = TrainingJob.query.filter_by(dataset_id=dataset_id).all()
        if jobs:
            return jsonify({
                'error': 'Cannot delete dataset with associated training jobs',
                'message': 'Please delete the training jobs first'
            }), 400
        
        # Delete from database
        db.session.delete(dataset)
        db.session.commit()
        
        return jsonify({'message': 'Dataset deleted successfully'})
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to delete dataset: {str(e)}'}), 500

@app.route('/api/training/<int:job_id>', methods=['DELETE'])
def delete_training_job(job_id):
    """Delete a training job and its associated model"""
    job = TrainingJob.query.get(job_id)
    if not job:
        return jsonify({'error': 'Training job not found'}), 404
    
    try:
        # Delete associated model versions
        models = ModelVersion.query.filter_by(training_job_id=job_id).all()
        for model in models:
            db.session.delete(model)
        
        # Delete model files
        if job.model_path and os.path.exists(job.model_path):
            os.remove(job.model_path)
        if job.tflite_path and os.path.exists(job.tflite_path):
            os.remove(job.tflite_path)
        if job.labels_path and os.path.exists(job.labels_path):
            os.remove(job.labels_path)
        
        # Delete from database
        db.session.delete(job)
        db.session.commit()
        
        return jsonify({'message': 'Training job deleted successfully'})
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to delete training job: {str(e)}'}), 500

@app.route('/api/models/<int:model_id>', methods=['DELETE'])
def delete_model(model_id):
    """Delete a model version"""
    model = ModelVersion.query.get(model_id)
    if not model:
        return jsonify({'error': 'Model not found'}), 404
    
    try:
        # Check if this is the active model
        if model.is_active:
            return jsonify({
                'error': 'Cannot delete active model',
                'message': 'Please activate another model first'
            }), 400
        
        # Get associated training job
        job = TrainingJob.query.get(model.training_job_id)
        
        # Delete model files
        if job:
            if job.model_path and os.path.exists(job.model_path):
                os.remove(job.model_path)
            if job.tflite_path and os.path.exists(job.tflite_path):
                os.remove(job.tflite_path)
            if job.labels_path and os.path.exists(job.labels_path):
                os.remove(job.labels_path)
            
            # Delete training job
            db.session.delete(job)
        
        # Delete from database
        db.session.delete(model)
        db.session.commit()
        
        return jsonify({'message': 'Model deleted successfully'})
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to delete model: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
        'download_url': f'/api/android/download-model/{active_model.id}',
        'labels_url': f'/api/android/download-labels/{active_model.id}'
    })

@app.route('/api/android/download-model/<int:model_id>')
def android_download_model(model_id):
    """API endpoint for Android app to download model"""
    return download_model(model_id)

@app.route('/api/android/download-labels/<int:model_id>')
def android_download_labels(model_id):
    """API endpoint for Android app to download labels"""
    return download_labels(model_id)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
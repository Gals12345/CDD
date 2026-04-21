#!/usr/bin/env python3
"""
Simplified Crop Disease Detection Admin Panel
Web-based interface for dataset management and model distribution
"""

import os
import json
import uuid
import threading
from datetime import datetime
from flask import Flask, request, jsonify, render_template, send_file, session, redirect, url_for
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
import zipfile
import shutil
from pathlib import Path
from PIL import Image
import numpy as np
from functools import wraps

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production-use-random-string'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///admin_panel.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MODELS_FOLDER'] = 'models'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024 * 1024  # 50GB max file size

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

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            # For API requests, return JSON error
            if request.path.startswith('/api/'):
                return jsonify({'error': 'Authentication required'}), 401
            # For page requests, redirect to login
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)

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

class TreatmentRecommendation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    disease_name = db.Column(db.String(100), nullable=False, unique=True)
    crop_type = db.Column(db.String(50), nullable=False)
    treatment = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

# Create tables and initialize database
with app.app_context():
    try:
        db.create_all()
        print("✅ Database tables created")
        
        # Create default admin user if none exists
        if User.query.count() == 0:
            default_user = User(
                username='admin',
                password_hash=generate_password_hash('admin123')
            )
            db.session.add(default_user)
            db.session.commit()
            print("✅ Default admin user created (username: admin, password: admin123)")
            print("⚠️  IMPORTANT: Change the default password after first login!")
    except Exception as e:
        print(f"⚠️  Database initialization warning: {e}")
        print("⚠️  Attempting to continue...")


# Import training worker after app context is set up
REAL_TRAINING_ENABLED = False
train_model = None

try:
    from training_worker import train_model
    print("="*60)
    print("✅ Training worker imported successfully")
    print("✅ REAL TRAINING MODE ENABLED")
    print("="*60)
    REAL_TRAINING_ENABLED = True
except ImportError as e:
    print("="*60)
    print(f"❌ ERROR: Could not import training_worker")
    print(f"❌ Error details: {e}")
    print(f"❌ DEMO MODE WILL BE USED")
    print("="*60)
    print("\n⚠️  To enable real training:")
    print("   pip install tensorflow")
    print()
    REAL_TRAINING_ENABLED = False
except Exception as e:
    print("="*60)
    print(f"❌ Unexpected error importing training_worker: {e}")
    print(f"❌ DEMO MODE WILL BE USED")
    print("="*60)
    import traceback
    traceback.print_exc()
    REAL_TRAINING_ENABLED = False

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
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password):
            session['logged_in'] = True
            session['username'] = username
            return jsonify({'success': True, 'message': 'Login successful'})
        else:
            return jsonify({'success': False, 'message': 'Invalid username or password'}), 401
    
    # GET request - show login page
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/')
@login_required
def index():
    return render_template('index.html')

@app.route('/api/datasets', methods=['GET'])
@login_required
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

@app.route('/upload', methods=['POST'])
@login_required
def upload_dataset_form():
    """Simple HTML form upload handler"""
    print("🚀 SIMPLE UPLOAD ENDPOINT CALLED")
    print(f"Files: {list(request.files.keys())}")
    print(f"Form: {dict(request.form)}")
    
    if 'file' not in request.files:
        print("❌ No file in request")
        return "No file provided", 400
    
    file = request.files['file']
    name = request.form.get('name', '')
    description = request.form.get('description', '')
    
    print(f"File: {file.filename}")
    print(f"Name: {name}")
    
    if file.filename == '' or not allowed_file(file.filename):
        print("❌ Invalid file")
        return "Invalid file - must be ZIP", 400
    
    try:
        # Save uploaded file
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        print(f"✅ File saved: {file_path}")
        
        # Extract dataset
        extract_path = os.path.join('datasets', f'dataset_{datetime.now().strftime("%Y%m%d_%H%M%S")}')
        os.makedirs(extract_path, exist_ok=True)
        
        classes, image_count = extract_dataset(file_path, extract_path)
        print(f"✅ Extracted: {image_count} images, {len(classes)} classes")
        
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
        print("✅ Dataset saved to database")
        
        # Clean up
        os.remove(file_path)
        
        # Redirect back to main page with success message
        return f'''
        <html>
        <head>
            <meta http-equiv="refresh" content="2;url=/">
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
        </head>
        <body class="bg-light">
            <div class="container mt-5">
                <div class="row justify-content-center">
                    <div class="col-md-6">
                        <div class="alert alert-success text-center">
                            <h4><i class="fas fa-check-circle"></i> Upload Successful!</h4>
                            <p><strong>Dataset:</strong> {name}</p>
                            <p><strong>Images:</strong> {image_count}</p>
                            <p><strong>Classes:</strong> {len(classes)}</p>
                            <p><strong>Classes Found:</strong> {', '.join(classes)}</p>
                            <hr>
                            <p>Redirecting back to admin panel...</p>
                        </div>
                    </div>
                </div>
            </div>
        </body>
        </html>
        '''
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return f'''
        <html>
        <head>
            <meta http-equiv="refresh" content="3;url=/">
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
        </head>
        <body class="bg-light">
            <div class="container mt-5">
                <div class="row justify-content-center">
                    <div class="col-md-6">
                        <div class="alert alert-danger text-center">
                            <h4><i class="fas fa-exclamation-triangle"></i> Upload Failed!</h4>
                            <p><strong>Error:</strong> {str(e)}</p>
                            <hr>
                            <p>Redirecting back to admin panel...</p>
                        </div>
                    </div>
                </div>
            </div>
        </body>
        </html>
        ''', 500

@app.route('/api/datasets', methods=['POST'])
@login_required
def upload_dataset():
    """AJAX upload handler with JSON response"""
    print("📤 AJAX Upload dataset endpoint called")
    print(f"Request method: {request.method}")
    print(f"Request files: {list(request.files.keys())}")
    print(f"Request form: {dict(request.form)}")
    
    if 'file' not in request.files:
        print("❌ No file in request")
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    name = request.form.get('name', '')
    description = request.form.get('description', '')
    
    print(f"File: {file.filename}")
    print(f"Name: {name}")
    print(f"Description: {description}")
    
    if file.filename == '' or not allowed_file(file.filename):
        print("❌ Invalid file")
        return jsonify({'error': 'Invalid file - must be ZIP format'}), 400
    
    # Save uploaded file
    filename = secure_filename(file.filename)
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    print(f"Saving to: {file_path}")
    
    try:
        file.save(file_path)
        print("✅ File saved successfully")
    except Exception as e:
        print(f"❌ Error saving file: {e}")
        return jsonify({'error': f'Failed to save file: {str(e)}'}), 500
    
    # Extract and process dataset
    extract_path = os.path.join('datasets', f'dataset_{datetime.now().strftime("%Y%m%d_%H%M%S")}')
    os.makedirs(extract_path, exist_ok=True)
    print(f"Extracting to: {extract_path}")
    
    try:
        classes, image_count = extract_dataset(file_path, extract_path)
        print(f"✅ Extracted: {image_count} images, {len(classes)} classes")
        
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
        print("✅ Dataset record created")
        
        # Clean up uploaded zip
        os.remove(file_path)
        print("✅ Cleanup completed")
        
        return jsonify({
            'id': dataset.id,
            'message': 'Dataset uploaded successfully',
            'classes': classes,
            'image_count': image_count,
            'name': dataset.name,
            'description': dataset.description,
            'status': dataset.status
        })
    
    except Exception as e:
        print(f"❌ Error processing dataset: {e}")
        return jsonify({'error': f'Failed to process dataset: {str(e)}'}), 500

@app.route('/api/training/start', methods=['POST'])
@login_required
def start_training():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        dataset_id = data.get('dataset_id')
        if not dataset_id:
            return jsonify({'error': 'Dataset ID is required'}), 400
        
        model_name = data.get('model_name', 'crop_disease_model')
        epochs = int(data.get('epochs', 10))
        batch_size = int(data.get('batch_size', 32))
        
        # Validate parameters
        if epochs < 1 or epochs > 100:
            return jsonify({'error': 'Epochs must be between 1 and 100'}), 400
        if batch_size < 1 or batch_size > 128:
            return jsonify({'error': 'Batch size must be between 1 and 128'}), 400
        
        dataset = Dataset.query.get(dataset_id)
        if not dataset:
            return jsonify({'error': 'Dataset not found'}), 404
        
        # Verify dataset has data
        if not dataset.file_path or not os.path.exists(dataset.file_path):
            return jsonify({'error': 'Dataset files not found'}), 404
        
        # Check if there's already a training job running
        active_jobs = TrainingJob.query.filter(
            TrainingJob.status.in_(['queued', 'training'])
        ).count()
        
        if active_jobs > 0:
            return jsonify({
                'error': 'Another training job is already running',
                'message': 'Please wait for the current training to complete'
            }), 409
        
        # CRITICAL: Check if real training is available
        if not REAL_TRAINING_ENABLED:
            return jsonify({
                'error': 'Real training is not available',
                'message': 'TensorFlow is not properly installed. Please install: pip install tensorflow',
                'mode': 'demo_disabled'
            }), 503
        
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
    except ValueError as e:
        return jsonify({'error': f'Invalid parameter: {str(e)}'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to create training job: {str(e)}'}), 500
    
    # Start real training in background thread
    print(f"\n{'='*60}")
    print(f"🚀 Starting REAL training for job {job_id}")
    print(f"Dataset: {dataset.name}")
    print(f"Epochs: {epochs}, Batch Size: {batch_size}")
    print(f"{'='*60}\n")
    
    def train_in_background():
        """Background training function"""
        print(f"Background thread started for job {job_id}")
        
        with app.app_context():
            try:
                job = TrainingJob.query.filter_by(job_id=job_id).first()
                ds = Dataset.query.get(dataset_id)
                
                if not job or not ds:
                    print(f"❌ Job or dataset not found")
                    return
                
                classes = json.loads(ds.classes)
                print(f"Classes: {len(classes)} - {classes[:5]}...")
                
                model_path = os.path.join(app.config['MODELS_FOLDER'], f'{job_id}_model.h5')
                tflite_path = os.path.join(app.config['MODELS_FOLDER'], f'{job_id}_model.tflite')
                labels_path = os.path.join(app.config['MODELS_FOLDER'], f'{job_id}_labels.txt')
                
                # Train model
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
                    version = ModelVersion(
                        version=f'v{datetime.now().strftime("%Y%m%d_%H%M")}',
                        training_job_id=job.id,
                        accuracy=accuracy,
                        model_size_mb=model_size
                    )
                    db.session.add(version)
                    db.session.commit()
                    print(f"✅ Training completed successfully!")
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
    
    thread = threading.Thread(target=train_in_background, daemon=True)
    thread.start()
    
    return jsonify({
        'job_id': job_id,
        'message': 'Real training started in background',
        'epochs': epochs,
        'batch_size': batch_size,
        'mode': 'real'
    })

@app.route('/api/training/status/<job_id>')
@login_required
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
@login_required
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
@login_required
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
@login_required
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
@login_required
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
@login_required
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
    
    job = TrainingJob.query.get(active_model.training_job_id)
    if not job:
        return jsonify({'has_update': False})
    
    # Get dataset to find number of classes
    dataset = Dataset.query.get(job.dataset_id)
    num_classes = 0
    class_names = []
    
    if dataset and dataset.classes:
        try:
            class_names = json.loads(dataset.classes)
            num_classes = len(class_names)
        except:
            pass
    
    # If we can't get from dataset, try reading from labels file
    if num_classes == 0 and job.labels_path and os.path.exists(job.labels_path):
        try:
            with open(job.labels_path, 'r') as f:
                class_names = [line.strip() for line in f if line.strip()]
                num_classes = len(class_names)
        except:
            pass
    
    return jsonify({
        'has_update': True,
        'version': active_model.version,
        'model_size_mb': active_model.model_size_mb,
        'accuracy': active_model.accuracy,
        'num_classes': num_classes,
        'class_names': class_names[:10] if len(class_names) > 10 else class_names,
        'download_url': f'/api/android/download-model/{active_model.id}',
        'labels_url': f'/api/android/download-labels/{active_model.id}',
        'treatments_url': '/api/android/download-treatments'
    })

@app.route('/api/android/download-model/<int:model_id>')
def android_download_model(model_id):
    """API endpoint for Android app to download model"""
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
                    download_name=f'crop_disease_model.tflite')

@app.route('/api/android/download-labels/<int:model_id>')
def android_download_labels(model_id):
    """API endpoint for Android app to download labels"""
    model = ModelVersion.query.get(model_id)
    if not model:
        return jsonify({'error': 'Model not found'}), 404
    
    job = TrainingJob.query.get(model.training_job_id)
    if not job or not job.labels_path:
        return jsonify({'error': 'Labels file not found'}), 404
    
    return send_file(job.labels_path, as_attachment=True, 
                    download_name=f'labels.txt')

# Database Management Routes
@app.route('/api/database/export')
@login_required
def export_database():
    """Export database to JSON format"""
    try:
        # Get all data from database
        datasets = Dataset.query.all()
        training_jobs = TrainingJob.query.all()
        models = ModelVersion.query.all()
        
        # Convert to dictionaries
        export_data = {
            'export_date': datetime.now().isoformat(),
            'datasets': [{
                'id': d.id,
                'name': d.name,
                'description': d.description,
                'created_at': d.created_at.isoformat(),
                'status': d.status,
                'image_count': d.image_count,
                'classes': json.loads(d.classes) if d.classes else [],
                'file_path': d.file_path
            } for d in datasets],
            'training_jobs': [{
                'id': j.id,
                'job_id': j.job_id,
                'dataset_id': j.dataset_id,
                'model_name': j.model_name,
                'status': j.status,
                'progress': j.progress,
                'accuracy': j.accuracy,
                'loss': j.loss,
                'created_at': j.created_at.isoformat(),
                'completed_at': j.completed_at.isoformat() if j.completed_at else None,
                'tflite_path': j.tflite_path,
                'labels_path': j.labels_path
            } for j in training_jobs],
            'models': [{
                'id': m.id,
                'version': m.version,
                'training_job_id': m.training_job_id,
                'is_active': m.is_active,
                'created_at': m.created_at.isoformat(),
                'download_count': m.download_count,
                'accuracy': m.accuracy,
                'model_size_mb': m.model_size_mb
            } for m in models]
        }
        
        # Create JSON file
        export_filename = f'database_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
        export_path = os.path.join('exports', export_filename)
        os.makedirs('exports', exist_ok=True)
        
        with open(export_path, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        return send_file(export_path, as_attachment=True, download_name=export_filename)
    
    except Exception as e:
        return jsonify({'error': f'Export failed: {str(e)}'}), 500

@app.route('/api/database/stats')
@login_required
def database_stats():
    """Get database statistics"""
    try:
        stats = {
            'total_datasets': Dataset.query.count(),
            'total_images': db.session.query(db.func.sum(Dataset.image_count)).scalar() or 0,
            'total_training_jobs': TrainingJob.query.count(),
            'completed_jobs': TrainingJob.query.filter_by(status='completed').count(),
            'total_models': ModelVersion.query.count(),
            'active_models': ModelVersion.query.filter_by(is_active=True).count(),
            'total_downloads': db.session.query(db.func.sum(ModelVersion.download_count)).scalar() or 0,
            'database_size': os.path.getsize('instance/admin_panel.db') / (1024 * 1024) if os.path.exists('instance/admin_panel.db') else 0,
            'latest_dataset': Dataset.query.order_by(Dataset.created_at.desc()).first().name if Dataset.query.count() > 0 else None,
            'latest_model': ModelVersion.query.order_by(ModelVersion.created_at.desc()).first().version if ModelVersion.query.count() > 0 else None
        }
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': f'Failed to get stats: {str(e)}'}), 500

@app.route('/api/database/backup')
@login_required
def backup_database():
    """Create a backup of the database file"""
    try:
        db_path = 'instance/admin_panel.db'
        if not os.path.exists(db_path):
            return jsonify({'error': 'Database file not found'}), 404
        
        # Create backup directory
        backup_dir = 'backups'
        os.makedirs(backup_dir, exist_ok=True)
        
        # Create backup filename with timestamp
        backup_filename = f'admin_panel_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.db'
        backup_path = os.path.join(backup_dir, backup_filename)
        
        # Copy database file
        shutil.copy2(db_path, backup_path)
        
        return send_file(backup_path, as_attachment=True, download_name=backup_filename)
    
    except Exception as e:
        return jsonify({'error': f'Backup failed: {str(e)}'}), 500

@app.route('/api/database/clear', methods=['POST'])
@login_required
def clear_database():
    """Clear all data from database (use with caution!)"""
    try:
        # Delete all records
        ModelVersion.query.delete()
        TrainingJob.query.delete()
        Dataset.query.delete()
        db.session.commit()
        
        return jsonify({'message': 'Database cleared successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to clear database: {str(e)}'}), 500

# Delete endpoints
@app.route('/api/datasets/<int:dataset_id>', methods=['DELETE'])
@login_required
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
@login_required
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
@login_required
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

# Treatment Recommendations API
@app.route('/api/treatments', methods=['GET'])
@login_required
def get_treatments():
    """Get all treatment recommendations"""
    treatments = TreatmentRecommendation.query.all()
    return jsonify([{
        'id': t.id,
        'disease_name': t.disease_name,
        'crop_type': t.crop_type,
        'treatment': t.treatment,
        'created_at': t.created_at.isoformat(),
        'updated_at': t.updated_at.isoformat()
    } for t in treatments])

@app.route('/api/treatments', methods=['POST'])
@login_required
def add_treatment():
    """Add new treatment recommendation"""
    data = request.json
    
    if not data or not data.get('disease_name') or not data.get('treatment'):
        return jsonify({'error': 'Disease name and treatment are required'}), 400
    
    # Check if treatment already exists
    existing = TreatmentRecommendation.query.filter_by(disease_name=data['disease_name']).first()
    if existing:
        return jsonify({'error': 'Treatment for this disease already exists'}), 400
    
    treatment = TreatmentRecommendation(
        disease_name=data['disease_name'],
        crop_type=data.get('crop_type', 'Unknown'),
        treatment=data['treatment']
    )
    
    db.session.add(treatment)
    db.session.commit()
    
    return jsonify({'message': 'Treatment added successfully', 'id': treatment.id})

@app.route('/api/treatments/<int:treatment_id>', methods=['PUT'])
@login_required
def update_treatment(treatment_id):
    """Update treatment recommendation"""
    treatment = TreatmentRecommendation.query.get(treatment_id)
    if not treatment:
        return jsonify({'error': 'Treatment not found'}), 404
    
    data = request.json
    if data.get('disease_name'):
        treatment.disease_name = data['disease_name']
    if data.get('crop_type'):
        treatment.crop_type = data['crop_type']
    if data.get('treatment'):
        treatment.treatment = data['treatment']
    
    treatment.updated_at = datetime.now()
    db.session.commit()
    
    return jsonify({'message': 'Treatment updated successfully'})

@app.route('/api/treatments/<int:treatment_id>', methods=['DELETE'])
@login_required
def delete_treatment(treatment_id):
    """Delete treatment recommendation"""
    treatment = TreatmentRecommendation.query.get(treatment_id)
    if not treatment:
        return jsonify({'error': 'Treatment not found'}), 404
    
    db.session.delete(treatment)
    db.session.commit()
    
    return jsonify({'message': 'Treatment deleted successfully'})

# Android API for treatments
@app.route('/api/android/download-treatments')
def android_download_treatments():
    """API endpoint for Android app to download all treatments as JSON file for offline use"""
    treatments = TreatmentRecommendation.query.all()
    
    treatments_data = {
        'version': '1.0',
        'updated_at': datetime.now().isoformat(),
        'treatments': [{
            'disease_name': t.disease_name,
            'crop_type': t.crop_type,
            'treatment': t.treatment
        } for t in treatments]
    }
    
    # Create temporary JSON file
    import tempfile
    temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
    json.dump(treatments_data, temp_file, indent=2)
    temp_file.close()
    
    return send_file(temp_file.name, 
                    as_attachment=True,
                    download_name='treatments.json',
                    mimetype='application/json')

@app.route('/api/android/treatments')
def android_get_treatments():
    """API endpoint for Android app to get all treatment recommendations"""
    treatments = TreatmentRecommendation.query.all()
    return jsonify({
        'treatments': [{
            'disease_name': t.disease_name,
            'crop_type': t.crop_type,
            'treatment': t.treatment
        } for t in treatments]
    })

@app.route('/api/android/treatment/<disease_name>')
def android_get_treatment(disease_name):
    """API endpoint for Android app to get specific treatment"""
    # Normalize disease name (remove underscores, lowercase)
    normalized_name = disease_name.replace('_', ' ').lower()
    
    # Try exact match first
    treatment = TreatmentRecommendation.query.filter(
        db.func.lower(TreatmentRecommendation.disease_name) == normalized_name
    ).first()
    
    if treatment:
        return jsonify({
            'found': True,
            'disease_name': treatment.disease_name,
            'crop_type': treatment.crop_type,
            'treatment': treatment.treatment
        })
    
    # Try partial match
    treatment = TreatmentRecommendation.query.filter(
        db.func.lower(TreatmentRecommendation.disease_name).contains(normalized_name)
    ).first()
    
    if treatment:
        return jsonify({
            'found': True,
            'disease_name': treatment.disease_name,
            'crop_type': treatment.crop_type,
            'treatment': treatment.treatment
        })
    
    return jsonify({'found': False})

if __name__ == '__main__':
    print("🚀 Starting Crop Disease Detection Admin Panel")
    print("📊 Dashboard: http://localhost:5000")
    print("📱 Android API: http://localhost:5000/api/android/")
    if REAL_TRAINING_ENABLED:
        print("✅ Real ML training enabled with TensorFlow")
    else:
        print("❌ WARNING: TensorFlow not available - training disabled")
    app.run(debug=True, host='0.0.0.0', port=5000)
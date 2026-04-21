#!/usr/bin/env python3
"""
Background Training Worker
Handles actual model training with real data
"""

import os
import json
import time
from datetime import datetime
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import Callback
import numpy as np

class TrainingProgressCallback(Callback):
    """Callback to update training progress in database"""
    
    def __init__(self, job_id, db_session, training_job):
        super().__init__()
        self.job_id = job_id
        self.db_session = db_session
        self.training_job = training_job
        self.start_time = time.time()
        
    def on_epoch_end(self, epoch, logs=None):
        """Update progress after each epoch"""
        logs = logs or {}
        
        # Calculate progress (assuming total epochs is known)
        total_epochs = self.params.get('epochs', 10)
        progress = int(((epoch + 1) / total_epochs) * 100)
        
        # Update training job
        self.training_job.progress = progress
        self.training_job.accuracy = float(logs.get('val_accuracy', logs.get('accuracy', 0)))
        self.training_job.loss = float(logs.get('val_loss', logs.get('loss', 0)))
        
        # Calculate elapsed time
        elapsed = time.time() - self.start_time
        
        # Log progress
        print(f"Epoch {epoch + 1}/{total_epochs} - "
              f"Progress: {progress}% - "
              f"Accuracy: {self.training_job.accuracy:.4f} - "
              f"Loss: {self.training_job.loss:.4f} - "
              f"Time: {elapsed:.1f}s")
        
        try:
            self.db_session.commit()
        except Exception as e:
            print(f"Error updating progress: {e}")
            self.db_session.rollback()


def create_model(num_classes, input_shape=(224, 224, 3)):
    """Create a MobileNetV2-based model for transfer learning"""
    
    # Load pre-trained MobileNetV2
    base_model = tf.keras.applications.MobileNetV2(
        input_shape=input_shape,
        include_top=False,
        weights='imagenet'
    )
    
    # Freeze base model layers
    base_model.trainable = False
    
    # Build model
    model = tf.keras.Sequential([
        base_model,
        tf.keras.layers.GlobalAveragePooling2D(),
        tf.keras.layers.Dropout(0.2),
        tf.keras.layers.Dense(128, activation='relu'),
        tf.keras.layers.Dropout(0.2),
        tf.keras.layers.Dense(num_classes, activation='softmax')
    ])
    
    return model


def load_dataset(dataset_path, img_size=(224, 224), batch_size=32, validation_split=0.2):
    """Load and prepare dataset for training"""
    
    print(f"Loading dataset from: {dataset_path}")
    
    # Check if dataset path exists
    if not os.path.exists(dataset_path):
        raise ValueError(f"Dataset path does not exist: {dataset_path}")
    
    # Find the actual data directory (handle nested structures)
    data_dir = dataset_path
    subdirs = [d for d in os.listdir(dataset_path) if os.path.isdir(os.path.join(dataset_path, d))]
    
    # Filter out common non-class directories
    excluded_dirs = {'__pycache__', '.git', '.vscode', 'backups', 'exports'}
    subdirs = [d for d in subdirs if d not in excluded_dirs]
    
    # If there's only one subdirectory and it contains class folders, use it
    if len(subdirs) == 1:
        potential_dir = os.path.join(dataset_path, subdirs[0])
        if os.path.isdir(potential_dir):
            sub_subdirs = [d for d in os.listdir(potential_dir) 
                          if os.path.isdir(os.path.join(potential_dir, d)) and d not in excluded_dirs]
            if len(sub_subdirs) > 1:  # Multiple class folders found
                data_dir = potential_dir
                print(f"Using nested directory: {data_dir}")
    
    # Verify we have class directories
    class_dirs = [d for d in os.listdir(data_dir) 
                  if os.path.isdir(os.path.join(data_dir, d)) and d not in excluded_dirs]
    
    if len(class_dirs) < 2:
        raise ValueError(f"Dataset must contain at least 2 class folders. Found: {class_dirs}")
    
    # Data augmentation for training
    train_datagen = ImageDataGenerator(
        rescale=1./255,
        rotation_range=20,
        width_shift_range=0.2,
        height_shift_range=0.2,
        shear_range=0.2,
        zoom_range=0.2,
        horizontal_flip=True,
        fill_mode='nearest',
        validation_split=validation_split
    )
    
    # Only rescaling for validation
    val_datagen = ImageDataGenerator(
        rescale=1./255,
        validation_split=validation_split
    )
    
    # Load training data with categorical labels
    train_generator = train_datagen.flow_from_directory(
        data_dir,
        target_size=img_size,
        batch_size=batch_size,
        class_mode='categorical',  # This creates one-hot encoded labels
        subset='training',
        shuffle=True
    )
    
    # Load validation data with categorical labels
    val_generator = val_datagen.flow_from_directory(
        data_dir,
        target_size=img_size,
        batch_size=batch_size,
        class_mode='categorical',  # This creates one-hot encoded labels
        subset='validation',
        shuffle=False
    )
    
    print(f"Training samples: {train_generator.samples}")
    print(f"Validation samples: {val_generator.samples}")
    print(f"Number of classes: {train_generator.num_classes}")
    print(f"Classes found: {list(train_generator.class_indices.keys())[:10]}...")  # Show first 10
    
    # Verify we have enough samples
    if train_generator.samples == 0:
        raise ValueError(f"No training images found in {data_dir}")
    if val_generator.samples == 0:
        raise ValueError(f"No validation images found in {data_dir}")
    
    return train_generator, val_generator


def convert_to_tflite(model_path, tflite_path):
    """Convert Keras model to TensorFlow Lite format with minimal optimization"""
    
    print(f"Converting model to TFLite: {tflite_path}")
    
    model = tf.keras.models.load_model(model_path)
    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    
    # Use float16 quantization for better balance between size and accuracy
    # This typically results in 4-6 MB models (half the size of float32)
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    converter.target_spec.supported_types = [tf.float16]
    
    print("Using float16 quantization for optimal size/accuracy balance...")
    
    tflite_model = converter.convert()
    
    with open(tflite_path, 'wb') as f:
        f.write(tflite_model)
    
    size_mb = os.path.getsize(tflite_path) / (1024 * 1024)
    print(f"TFLite model size: {size_mb:.2f} MB")
    
    # Verify it's not too small (likely over-quantized)
    if size_mb < 3.0:
        print(f"⚠️  Warning: Model size is smaller than expected ({size_mb:.2f} MB)")
        print(f"   This may indicate aggressive quantization")
    
    return size_mb


def train_model(job_id, dataset_path, classes, model_path, tflite_path, labels_path, 
                db_session, training_job, epochs=10, batch_size=32):
    """
    Train a model on the provided dataset
    
    Args:
        job_id: Training job ID
        dataset_path: Path to dataset folder
        classes: List of class names
        model_path: Path to save Keras model
        tflite_path: Path to save TFLite model
        labels_path: Path to save labels file
        db_session: Database session
        training_job: TrainingJob object
        epochs: Number of training epochs
        batch_size: Batch size for training
    """
    
    print(f"\n{'='*60}")
    print(f"Starting Training Job: {job_id}")
    print(f"Dataset: {dataset_path}")
    print(f"Classes: {len(classes)}")
    print(f"Epochs: {epochs}")
    print(f"Batch Size: {batch_size}")
    print(f"{'='*60}\n")
    
    try:
        # Update status
        training_job.status = 'training'
        training_job.progress = 0
        db_session.commit()
        
        # Load dataset
        train_gen, val_gen = load_dataset(
            dataset_path,
            batch_size=batch_size,
            validation_split=0.2
        )
        
        num_classes = len(classes)
        
        # Create model
        print("\nCreating model...")
        model = create_model(num_classes)
        
        # Compile model
        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        print("\nModel Summary:")
        model.summary()
        
        # Create callbacks
        callbacks = [
            TrainingProgressCallback(job_id, db_session, training_job),
            tf.keras.callbacks.EarlyStopping(
                monitor='val_loss',
                patience=3,
                restore_best_weights=True
            ),
            tf.keras.callbacks.ReduceLROnPlateau(
                monitor='val_loss',
                factor=0.5,
                patience=2,
                min_lr=0.00001
            )
        ]
        
        # Train model
        print(f"\nStarting training for {epochs} epochs...")
        print(f"Training on {train_gen.samples} images")
        print(f"Validating on {val_gen.samples} images\n")
        
        history = model.fit(
            train_gen,
            epochs=epochs,
            validation_data=val_gen,
            callbacks=callbacks,
            verbose=1
        )
        
        # Save trained model
        print(f"\nSaving model to: {model_path}")
        model.save(model_path)
        
        # Convert to TFLite
        model_size = convert_to_tflite(model_path, tflite_path)
        
        # Save labels
        print(f"Saving labels to: {labels_path}")
        with open(labels_path, 'w') as f:
            for class_name in classes:
                f.write(f'{class_name}\n')
        
        # Get final metrics
        final_accuracy = float(history.history['val_accuracy'][-1])
        final_loss = float(history.history['val_loss'][-1])
        
        # Update training job
        training_job.status = 'completed'
        training_job.progress = 100
        training_job.accuracy = final_accuracy
        training_job.loss = final_loss
        training_job.completed_at = datetime.now()
        training_job.model_path = model_path
        training_job.tflite_path = tflite_path
        training_job.labels_path = labels_path
        
        db_session.commit()
        
        print(f"\n{'='*60}")
        print(f"Training Completed Successfully!")
        print(f"Final Accuracy: {final_accuracy:.4f}")
        print(f"Final Loss: {final_loss:.4f}")
        print(f"Model Size: {model_size:.2f} MB")
        print(f"{'='*60}\n")
        
        return True, final_accuracy, model_size
        
    except Exception as e:
        print(f"\n{'='*60}")
        print(f"Training Failed: {str(e)}")
        print(f"{'='*60}\n")
        
        training_job.status = 'failed'
        training_job.progress = 0
        db_session.commit()
        
        return False, 0, 0


if __name__ == '__main__':
    print("Training Worker Module")
    print("This module is imported by the main application")

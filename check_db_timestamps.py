#!/usr/bin/env python3
"""
Check Database Timestamps
Shows actual timestamp values in the database
"""

import sqlite3
import os

db_path = 'admin-panel/admin_panel.db'

if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("="*60)
    print("DATABASE TIMESTAMP CHECK")
    print("="*60)
    
    # Check training_job table
    cursor.execute("SELECT id, job_id, created_at, completed_at, status FROM training_job ORDER BY id DESC LIMIT 5")
    jobs = cursor.fetchall()
    
    print("\nTraining Jobs:")
    print("-"*60)
    for job in jobs:
        print(f"ID: {job[0]}")
        print(f"Job ID: {job[1]}")
        print(f"Created: {job[2]}")
        print(f"Completed: {job[3]}")
        print(f"Status: {job[4]}")
        print("-"*60)
    
    # Check dataset table
    cursor.execute("SELECT id, name, created_at FROM dataset ORDER BY id DESC LIMIT 3")
    datasets = cursor.fetchall()
    
    print("\nDatasets:")
    print("-"*60)
    for ds in datasets:
        print(f"ID: {ds[0]}")
        print(f"Name: {ds[1]}")
        print(f"Created: {ds[2]}")
        print("-"*60)
    
    conn.close()
else:
    print(f"Database not found: {db_path}")

#!/usr/bin/env python3
"""
Fix Existing Timestamps in Database
Converts UTC timestamps to local time for all existing records
"""

import sqlite3
import os
from datetime import datetime, timedelta
import time

def get_local_offset_hours():
    """Get local timezone offset in hours"""
    if time.daylight:
        offset_seconds = -time.altzone
    else:
        offset_seconds = -time.timezone
    return offset_seconds / 3600

def fix_timestamp(timestamp_str, offset_hours):
    """Add offset hours to timestamp string"""
    if not timestamp_str:
        return None
    
    try:
        # Parse the timestamp
        dt = datetime.fromisoformat(timestamp_str.replace('Z', ''))
        
        # Add the offset
        local_dt = dt + timedelta(hours=offset_hours)
        
        # Return as string
        return local_dt.strftime('%Y-%m-%d %H:%M:%S.%f')
    except Exception as e:
        print(f"Error converting {timestamp_str}: {e}")
        return timestamp_str

def main():
    db_path = 'admin-panel/admin_panel.db'
    
    if not os.path.exists(db_path):
        print(f"❌ Database not found: {db_path}")
        return
    
    # Get local offset
    offset_hours = get_local_offset_hours()
    
    print("="*60)
    print("FIX EXISTING TIMESTAMPS")
    print("="*60)
    print(f"Database: {db_path}")
    print(f"Local timezone offset: {offset_hours:+.1f} hours")
    print()
    
    # Create backup
    backup_path = f'admin-panel/backups/admin_panel_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.db'
    os.makedirs('admin-panel/backups', exist_ok=True)
    
    import shutil
    shutil.copy2(db_path, backup_path)
    print(f"✅ Backup created: {backup_path}")
    print()
    
    # Connect to database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    
    print(f"Tables found: {', '.join(tables)}")
    print()
    
    total_updated = 0
    
    # Fix each table
    for table in tables:
        # Get table info
        cursor.execute(f"PRAGMA table_info({table})")
        columns = cursor.fetchall()
        
        # Find datetime columns
        datetime_cols = []
        for col in columns:
            col_name = col[1]
            if 'created_at' in col_name or 'completed_at' in col_name or 'updated_at' in col_name:
                datetime_cols.append(col_name)
        
        if not datetime_cols:
            continue
        
        print(f"Table: {table}")
        print(f"  Datetime columns: {', '.join(datetime_cols)}")
        
        # Get all rows
        cursor.execute(f"SELECT * FROM {table}")
        rows = cursor.fetchall()
        col_names = [desc[0] for desc in cursor.description]
        
        updated_count = 0
        
        for row in rows:
            row_dict = dict(zip(col_names, row))
            row_id = row_dict.get('id')
            
            updates = []
            for col in datetime_cols:
                if col in row_dict and row_dict[col]:
                    old_value = row_dict[col]
                    new_value = fix_timestamp(old_value, offset_hours)
                    
                    if new_value and new_value != old_value:
                        updates.append((col, new_value))
                        print(f"    Row {row_id}: {col}")
                        print(f"      Old: {old_value}")
                        print(f"      New: {new_value}")
            
            if updates:
                # Build UPDATE query
                set_clause = ', '.join([f"{col} = ?" for col, _ in updates])
                values = [val for _, val in updates]
                values.append(row_id)
                
                cursor.execute(f"UPDATE {table} SET {set_clause} WHERE id = ?", values)
                updated_count += 1
        
        if updated_count > 0:
            print(f"  ✅ Updated {updated_count} rows")
            total_updated += updated_count
        else:
            print(f"  ℹ️  No updates needed")
        print()
    
    conn.commit()
    conn.close()
    
    print("="*60)
    print(f"✅ Successfully updated {total_updated} records")
    print("="*60)
    print()
    print("⚠️  Please restart the admin panel for changes to take effect")
    print()

if __name__ == '__main__':
    main()

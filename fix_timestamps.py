#!/usr/bin/env python3
"""
Fix Timestamps - Convert UTC to Local Time
Updates all existing database timestamps from UTC to local time
"""

import sqlite3
import os
from datetime import datetime, timezone
import time

def get_local_offset():
    """Get local timezone offset in seconds"""
    if time.daylight:
        offset = time.altzone
    else:
        offset = time.timezone
    return -offset  # Negative because time.timezone is opposite

def convert_utc_to_local(utc_str):
    """Convert UTC timestamp string to local time string"""
    if not utc_str:
        return None
    
    try:
        # Parse UTC timestamp
        utc_dt = datetime.fromisoformat(utc_str.replace('Z', '+00:00'))
        
        # Convert to local time
        local_dt = utc_dt.replace(tzinfo=timezone.utc).astimezone(tz=None)
        
        # Return as string without timezone info (naive datetime)
        return local_dt.strftime('%Y-%m-%d %H:%M:%S.%f')
    except Exception as e:
        print(f"Error converting timestamp {utc_str}: {e}")
        return utc_str

def fix_database_timestamps(db_path):
    """Fix all timestamps in the database"""
    
    if not os.path.exists(db_path):
        print(f"❌ Database not found: {db_path}")
        return False
    
    print(f"🔧 Fixing timestamps in: {db_path}")
    print(f"Local timezone offset: {get_local_offset() / 3600:.1f} hours")
    print()
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Get all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        total_updated = 0
        
        for table in tables:
            # Get table info
            cursor.execute(f"PRAGMA table_info({table})")
            columns = cursor.fetchall()
            
            # Find datetime columns
            datetime_cols = [col[1] for col in columns if 'created_at' in col[1] or 'completed_at' in col[1]]
            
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
                        new_value = convert_utc_to_local(old_value)
                        
                        if new_value and new_value != old_value:
                            updates.append((col, new_value))
                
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
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main function"""
    print("="*60)
    print("Timestamp Fix Utility")
    print("Converts UTC timestamps to local time")
    print("="*60)
    print()
    
    db_path = 'admin-panel/admin_panel.db'
    
    # Create backup first
    if os.path.exists(db_path):
        backup_path = f'admin-panel/backups/admin_panel_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.db'
        os.makedirs('admin-panel/backups', exist_ok=True)
        
        print(f"📦 Creating backup...")
        import shutil
        shutil.copy2(db_path, backup_path)
        print(f"✅ Backup created: {backup_path}")
        print()
    
    # Fix timestamps
    success = fix_database_timestamps(db_path)
    
    if success:
        print()
        print("✅ All timestamps have been converted to local time")
        print("⚠️  Please restart the admin panel for changes to take effect")
    else:
        print()
        print("❌ Failed to fix timestamps")
        print("💡 You can restore from backup if needed")

if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""
Database migration script to add new columns for access code functionality
"""

import sqlite3
import os
from datetime import datetime

def migrate_database():
    """Add new columns to existing database"""
    
    # Get the project root directory (parent of scripts)
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_path = os.path.join(project_root, 'instance', 'healthlens.db')
    
    if not os.path.exists(db_path):
        print("❌ Database file not found. Please run the app first to create the database.")
        return False
    
    print("🔄 Starting database migration...")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if columns already exist
        cursor.execute("PRAGMA table_info(user)")
        user_columns = [column[1] for column in cursor.fetchall()]
        
        cursor.execute("PRAGMA table_info(family_member)")
        family_columns = [column[1] for column in cursor.fetchall()]
        
        # Add access_code column to user table if it doesn't exist
        if 'access_code' not in user_columns:
            print("➕ Adding access_code column to user table...")
            cursor.execute("ALTER TABLE user ADD COLUMN access_code VARCHAR(20)")
            print("✅ Added access_code column")
        else:
            print("ℹ️  access_code column already exists in user table")
        
        # Add access_code_expires column to user table if it doesn't exist
        if 'access_code_expires' not in user_columns:
            print("➕ Adding access_code_expires column to user table...")
            cursor.execute("ALTER TABLE user ADD COLUMN access_code_expires DATETIME")
            print("✅ Added access_code_expires column")
        else:
            print("ℹ️  access_code_expires column already exists in user table")
        
        # Add connection_completed column to family_member table if it doesn't exist
        if 'connection_completed' not in family_columns:
            print("➕ Adding connection_completed column to family_member table...")
            cursor.execute("ALTER TABLE family_member ADD COLUMN connection_completed BOOLEAN DEFAULT 0")
            print("✅ Added connection_completed column")
        else:
            print("ℹ️  connection_completed column already exists in family_member table")
        
        # Commit changes
        conn.commit()
        print("✅ Database migration completed successfully!")
        
        # Verify the changes
        print("\n🔍 Verifying migration...")
        cursor.execute("PRAGMA table_info(user)")
        user_columns_after = [column[1] for column in cursor.fetchall()]
        
        cursor.execute("PRAGMA table_info(family_member)")
        family_columns_after = [column[1] for column in cursor.fetchall()]
        
        print(f"User table columns: {user_columns_after}")
        print(f"Family member table columns: {family_columns_after}")
        
        # Check if all required columns are present
        required_user_columns = ['access_code', 'access_code_expires']
        required_family_columns = ['connection_completed']
        
        missing_user = [col for col in required_user_columns if col not in user_columns_after]
        missing_family = [col for col in required_family_columns if col not in family_columns_after]
        
        if missing_user:
            print(f"❌ Missing user columns: {missing_user}")
            return False
        
        if missing_family:
            print(f"❌ Missing family member columns: {missing_family}")
            return False
        
        print("✅ All required columns are present!")
        return True
        
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False
    finally:
        if conn:
            conn.close()

def backup_database():
    """Create a backup of the current database"""
    # Get the project root directory (parent of scripts)
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_path = os.path.join(project_root, 'instance', 'healthlens.db')
    
    if not os.path.exists(db_path):
        print("ℹ️  No existing database to backup")
        return True
    
    backup_path = f'healthlens_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.db'
    
    try:
        import shutil
        shutil.copy2(db_path, backup_path)
        print(f"✅ Database backed up to: {backup_path}")
        return True
    except Exception as e:
        print(f"❌ Failed to backup database: {e}")
        return False

if __name__ == "__main__":
    print("🏥 Health Lens Database Migration")
    print("=" * 40)
    
    # Create backup first
    if backup_database():
        # Run migration
        if migrate_database():
            print("\n🎉 Migration completed successfully!")
            print("You can now start the application.")
        else:
            print("\n❌ Migration failed!")
    else:
        print("\n❌ Backup failed! Aborting migration for safety.")
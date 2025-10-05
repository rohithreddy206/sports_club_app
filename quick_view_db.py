#!/usr/bin/env python3
"""
Quick Database Display for Sports Club Application
This script quickly shows all data in the database.
"""

import sqlite3
import os

# Database configuration
DB_FILE = "sports_club.db"

def quick_view_all_data():
    """Quickly display all data from both tables"""
    
    # Check if database exists
    if not os.path.exists(DB_FILE):
        print(f"❌ Database file '{DB_FILE}' not found!")
        print("Make sure you're running this from the correct directory.")
        return
    
    try:
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        print("🏆 SPORTS CLUB DATABASE CONTENTS")
        print("=" * 60)
        
        # Show users table
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]
        print(f"\n👥 USERS TABLE ({user_count} records)")
        print("-" * 40)
        
        if user_count > 0:
            cursor.execute("SELECT id, email, created_at FROM users ORDER BY created_at DESC")
            users = cursor.fetchall()
            for user in users:
                print(f"ID: {user['id']} | Email: {user['email']} | Created: {user['created_at']}")
        else:
            print("No users found.")
        
        # Show sports members table
        cursor.execute("SELECT COUNT(*) FROM sports_members")
        member_count = cursor.fetchone()[0]
        print(f"\n🏃 SPORTS MEMBERS TABLE ({member_count} records)")
        print("-" * 40)
        
        if member_count > 0:
            cursor.execute("SELECT * FROM sports_members ORDER BY created_at DESC")
            members = cursor.fetchall()
            
            for i, member in enumerate(members, 1):
                print(f"\n📋 Member #{i}:")
                print(f"   Name: {member['first_name']} {member['last_name']}")
                print(f"   Email: {member['email']}")
                print(f"   Phone: {member['phone']}")
                if member['date_of_birth']:
                    print(f"   DOB: {member['date_of_birth']}")
                if member['sport_preference']:
                    print(f"   Sport: {member['sport_preference']}")
                if member['membership_type']:
                    print(f"   Membership: {member['membership_type']}")
                if member['emergency_contact']:
                    print(f"   Emergency Contact: {member['emergency_contact']}")
                if member['address']:
                    print(f"   Address: {member['address']}")
                print(f"   Registered: {member['created_at']}")
        else:
            print("No sports members found.")
        
        print(f"\n📊 SUMMARY:")
        print(f"   Total Users: {user_count}")
        print(f"   Total Sports Members: {member_count}")
        print("=" * 60)
        
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    quick_view_all_data()
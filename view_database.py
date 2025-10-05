#!/usr/bin/env python3
"""
Database Viewer for Sports Club Application
This script allows you to view all data stored in the sports_club.db database.
"""

import sqlite3
import sys
from datetime import datetime

# Database configuration
DB_FILE = "sports_club.db"

def get_db_connection():
    """Get database connection"""
    try:
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row  # This allows us to access columns by name
        return conn
    except sqlite3.Error as e:
        print(f"Error connecting to database: {e}")
        return None

def print_separator(title=""):
    """Print a separator line with optional title"""
    if title:
        print(f"\n{'='*20} {title} {'='*20}")
    else:
        print("="*60)

def view_users_table():
    """View all users in the users table"""
    conn = get_db_connection()
    if not conn:
        return
    
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users ORDER BY created_at DESC")
        users = cursor.fetchall()
        
        print_separator("USERS TABLE")
        
        if not users:
            print("No users found in the database.")
            return
        
        print(f"Total users: {len(users)}")
        print("\nUser Details:")
        print("-" * 80)
        print(f"{'ID':<5} {'Email':<30} {'Created At':<20} {'Password Hash':<20}")
        print("-" * 80)
        
        for user in users:
            # Truncate password hash for display
            hash_display = user['password_hash'][:20] + "..." if len(user['password_hash']) > 20 else user['password_hash']
            print(f"{user['id']:<5} {user['email']:<30} {user['created_at']:<20} {hash_display:<20}")
            
    except sqlite3.Error as e:
        print(f"Error reading users table: {e}")
    finally:
        conn.close()

def view_sports_members_table():
    """View all sports members in the sports_members table"""
    conn = get_db_connection()
    if not conn:
        return
    
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM sports_members ORDER BY created_at DESC")
        members = cursor.fetchall()
        
        print_separator("SPORTS MEMBERS TABLE")
        
        if not members:
            print("No sports members found in the database.")
            return
        
        print(f"Total members: {len(members)}")
        print("\nMember Details:")
        print("-" * 120)
        
        for i, member in enumerate(members, 1):
            print(f"\nMember #{i}:")
            print(f"  ID: {member['id']}")
            print(f"  Name: {member['first_name']} {member['last_name']}")
            print(f"  Email: {member['email']}")
            print(f"  Phone: {member['phone']}")
            print(f"  Date of Birth: {member['date_of_birth'] or 'Not provided'}")
            print(f"  Sport Preference: {member['sport_preference'] or 'Not specified'}")
            print(f"  Membership Type: {member['membership_type'] or 'Not specified'}")
            print(f"  Emergency Contact: {member['emergency_contact'] or 'Not provided'}")
            print(f"  Address: {member['address'] or 'Not provided'}")
            print(f"  Created At: {member['created_at']}")
            print("-" * 60)
            
    except sqlite3.Error as e:
        print(f"Error reading sports_members table: {e}")
    finally:
        conn.close()

def get_table_info():
    """Get information about all tables in the database"""
    conn = get_db_connection()
    if not conn:
        return
    
    try:
        cursor = conn.cursor()
        
        # Get all table names
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        print_separator("DATABASE INFORMATION")
        print(f"Database file: {DB_FILE}")
        print(f"Number of tables: {len(tables)}")
        
        for table in tables:
            table_name = table['name']
            print(f"\nTable: {table_name}")
            
            # Get column information
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            
            print("  Columns:")
            for col in columns:
                nullable = "NOT NULL" if col[3] else "NULL"
                default = f" DEFAULT {col[4]}" if col[4] else ""
                primary_key = " PRIMARY KEY" if col[5] else ""
                print(f"    - {col[1]} ({col[2]}){primary_key} {nullable}{default}")
            
            # Get row count
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            print(f"  Row count: {count}")
            
    except sqlite3.Error as e:
        print(f"Error getting table information: {e}")
    finally:
        conn.close()

def main():
    """Main function to display menu and handle user choice"""
    if not sqlite3.connect(DB_FILE):
        print(f"Error: Cannot connect to database file '{DB_FILE}'")
        print("Make sure the database file exists in the current directory.")
        return
    
    while True:
        print("\n" + "="*50)
        print("SPORTS CLUB DATABASE VIEWER")
        print("="*50)
        print("1. View all users")
        print("2. View all sports members")
        print("3. View database information")
        print("4. View all data (users + members)")
        print("5. Exit")
        print("-"*50)
        
        try:
            choice = input("Enter your choice (1-5): ").strip()
            
            if choice == '1':
                view_users_table()
            elif choice == '2':
                view_sports_members_table()
            elif choice == '3':
                get_table_info()
            elif choice == '4':
                view_users_table()
                view_sports_members_table()
            elif choice == '5':
                print("Thank you for using the database viewer!")
                break
            else:
                print("Invalid choice. Please enter a number between 1-5.")
                
        except KeyboardInterrupt:
            print("\n\nExiting database viewer...")
            break
        except Exception as e:
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
CSV Export for Sports Club Database (No external dependencies)
This script exports all sports member data to CSV format that can be opened in Excel.
"""

import sqlite3
import csv
import os
from datetime import datetime

# Database configuration
DB_FILE = "sports_club.db"

def export_to_csv():
    """Export all sports member data to CSV file"""
    
    # Check if database exists
    if not os.path.exists(DB_FILE):
        print(f"❌ Database file '{DB_FILE}' not found!")
        print("Make sure you're running this from the correct directory.")
        return
    
    try:
        # Connect to database
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row  # This allows us to access columns by name
        cursor = conn.cursor()
        
        print("📊 Exporting Sports Club Data to CSV...")
        print("=" * 50)
        
        # Query sports members data
        cursor.execute("""
        SELECT 
            id,
            first_name,
            last_name,
            email,
            phone,
            date_of_birth,
            sport_preference,
            membership_type,
            emergency_contact,
            address,
            created_at
        FROM sports_members 
        ORDER BY created_at DESC
        """)
        
        sports_members = cursor.fetchall()
        
        # Query users data
        cursor.execute("""
        SELECT 
            id,
            email,
            created_at
        FROM users 
        ORDER BY created_at DESC
        """)
        
        users = cursor.fetchall()
        
        # Generate filenames with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        sports_csv_filename = f"sports_members_{timestamp}.csv"
        users_csv_filename = f"users_{timestamp}.csv"
        
        # Export sports members to CSV
        with open(sports_csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            if sports_members:
                fieldnames = [
                    'Member ID', 'First Name', 'Last Name', 'Email Address', 
                    'Phone Number', 'Date of Birth', 'Sport Preference', 
                    'Membership Type', 'Emergency Contact', 'Address', 
                    'Registration Date'
                ]
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                
                for member in sports_members:
                    writer.writerow({
                        'Member ID': member['id'],
                        'First Name': member['first_name'],
                        'Last Name': member['last_name'],
                        'Email Address': member['email'],
                        'Phone Number': member['phone'],
                        'Date of Birth': member['date_of_birth'] or '',
                        'Sport Preference': member['sport_preference'] or '',
                        'Membership Type': member['membership_type'] or '',
                        'Emergency Contact': member['emergency_contact'] or '',
                        'Address': member['address'] or '',
                        'Registration Date': member['created_at']
                    })
            else:
                # Create empty file with headers
                fieldnames = [
                    'Member ID', 'First Name', 'Last Name', 'Email Address', 
                    'Phone Number', 'Date of Birth', 'Sport Preference', 
                    'Membership Type', 'Emergency Contact', 'Address', 
                    'Registration Date'
                ]
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
        
        # Export users to CSV
        with open(users_csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            if users:
                fieldnames = ['User ID', 'Email Address', 'Account Created']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                
                for user in users:
                    writer.writerow({
                        'User ID': user['id'],
                        'Email Address': user['email'],
                        'Account Created': user['created_at']
                    })
            else:
                fieldnames = ['User ID', 'Email Address', 'Account Created']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
        
        # Display results
        sports_count = len(sports_members)
        users_count = len(users)
        
        print(f"✅ Export completed successfully!")
        print(f"📁 Files created:")
        print(f"   • Sports Members: {sports_csv_filename}")
        print(f"   • Users: {users_csv_filename}")
        print(f"📋 Sports Members exported: {sports_count}")
        print(f"👥 Users exported: {users_count}")
        
        if sports_count > 0:
            print(f"\n📊 Sports Members Data:")
            for i, member in enumerate(sports_members[:3], 1):  # Show first 3 members
                print(f"   {i}. {member['first_name']} {member['last_name']} - {member['email']}")
                if member['sport_preference']:
                    print(f"      Sport: {member['sport_preference']}")
                if member['membership_type']:
                    print(f"      Membership: {member['membership_type']}")
                print(f"      Registered: {member['created_at']}")
                print()
            
            if sports_count > 3:
                print(f"   ... and {sports_count - 3} more members")
        else:
            print(f"\n💡 No sports members found in database.")
            print(f"   Members will appear here once they register through your form.")
        
        print(f"\n🎯 You can now open these CSV files in Excel!")
        print(f"   💡 Tip: In Excel, use 'Data' → 'From Text/CSV' for best formatting")
        
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
    except Exception as e:
        print(f"❌ Error during export: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

def export_all_in_one_csv():
    """Export all data to a single CSV file with multiple sections"""
    
    if not os.path.exists(DB_FILE):
        print(f"❌ Database file '{DB_FILE}' not found!")
        return
    
    try:
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        csv_filename = f"sports_club_complete_data_{timestamp}.csv"
        
        # Get all data
        cursor.execute("SELECT * FROM sports_members ORDER BY created_at DESC")
        sports_members = cursor.fetchall()
        
        cursor.execute("SELECT * FROM users ORDER BY created_at DESC")
        users = cursor.fetchall()
        
        with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Write header
            writer.writerow([f"SPORTS CLUB DATABASE EXPORT - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"])
            writer.writerow([])
            
            # Sports Members Section
            writer.writerow(["SPORTS MEMBERS"])
            writer.writerow(["-" * 50])
            
            if sports_members:
                # Headers
                writer.writerow([
                    'Member ID', 'First Name', 'Last Name', 'Email Address', 
                    'Phone Number', 'Date of Birth', 'Sport Preference', 
                    'Membership Type', 'Emergency Contact', 'Address', 
                    'Registration Date'
                ])
                
                # Data
                for member in sports_members:
                    writer.writerow([
                        member['id'], member['first_name'], member['last_name'],
                        member['email'], member['phone'], member['date_of_birth'] or '',
                        member['sport_preference'] or '', member['membership_type'] or '',
                        member['emergency_contact'] or '', member['address'] or '',
                        member['created_at']
                    ])
            else:
                writer.writerow(["No sports members found"])
            
            writer.writerow([])
            writer.writerow([])
            
            # Users Section
            writer.writerow(["REGISTERED USERS"])
            writer.writerow(["-" * 30])
            
            if users:
                writer.writerow(['User ID', 'Email Address', 'Account Created'])
                for user in users:
                    writer.writerow([user['id'], user['email'], user['created_at']])
            else:
                writer.writerow(["No users found"])
            
            # Summary section
            writer.writerow([])
            writer.writerow([])
            writer.writerow(["SUMMARY"])
            writer.writerow(["-" * 20])
            writer.writerow([f"Total Sports Members: {len(sports_members)}"])
            writer.writerow([f"Total Users: {len(users)}"])
            writer.writerow([f"Export Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"])
        
        print(f"✅ All data exported to: {csv_filename}")
        print(f"📊 Summary: {len(sports_members)} members, {len(users)} users")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

def main():
    """Main function with export options"""
    print("🏆 SPORTS CLUB DATA EXPORT")
    print("=" * 40)
    print("1. Export to separate CSV files (Members + Users)")
    print("2. Export to single CSV file (All data)")
    print("3. Export to Excel (requires pandas/openpyxl)")
    print("4. Exit")
    print("-" * 40)
    
    try:
        choice = input("Choose export format (1-4): ").strip()
        
        if choice == '1':
            export_to_csv()
        elif choice == '2':
            export_all_in_one_csv()
        elif choice == '3':
            try:
                import pandas as pd
                print("📊 Running Excel export...")
                # Run the Excel export script
                os.system(f"C:/Users/kotta_altv0za/OneDrive/Desktop/sports_club_app/.venv/Scripts/python.exe export_to_excel.py")
            except ImportError:
                print("❌ Pandas not installed. Please install with:")
                print("pip install pandas openpyxl")
        elif choice == '4':
            print("👋 Goodbye!")
        else:
            print("❌ Invalid choice. Running CSV export...")
            export_to_csv()
            
    except KeyboardInterrupt:
        print("\n👋 Export cancelled.")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
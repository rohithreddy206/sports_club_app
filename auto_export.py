#!/usr/bin/env python3
"""
Auto Export Script for Sports Club Database
Quick one-click export of all data to both Excel and CSV formats.
"""

import sqlite3
import pandas as pd
import csv
import os
from datetime import datetime

DB_FILE = "sports_club.db"

def auto_export_all():
    """Automatically export to both Excel and CSV formats"""
    
    print("🚀 AUTO-EXPORTING SPORTS CLUB DATA")
    print("=" * 50)
    
    if not os.path.exists(DB_FILE):
        print(f"❌ Database file '{DB_FILE}' not found!")
        return
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    try:
        # Connect to database
        conn = sqlite3.connect(DB_FILE)
        
        # Get counts first
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM sports_members")
        member_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]
        
        print(f"📊 Found {member_count} sports members and {user_count} users")
        
        # 1. Export to Excel
        print("📗 Creating Excel file...")
        excel_filename = f"sports_club_data_{timestamp}.xlsx"
        
        sports_query = """
        SELECT 
            id as 'Member ID',
            first_name as 'First Name',
            last_name as 'Last Name',
            email as 'Email Address',
            phone as 'Phone Number',
            date_of_birth as 'Date of Birth',
            sport_preference as 'Sport Preference',
            membership_type as 'Membership Type',
            emergency_contact as 'Emergency Contact',
            address as 'Address',
            created_at as 'Registration Date'
        FROM sports_members 
        ORDER BY created_at DESC
        """
        
        users_query = """
        SELECT 
            id as 'User ID',
            email as 'Email Address',
            created_at as 'Account Created'
        FROM users 
        ORDER BY created_at DESC
        """
        
        sports_df = pd.read_sql_query(sports_query, conn)
        users_df = pd.read_sql_query(users_query, conn)
        
        with pd.ExcelWriter(excel_filename, engine='openpyxl') as writer:
            sports_df.to_excel(writer, sheet_name='Sports Members', index=False)
            users_df.to_excel(writer, sheet_name='Users', index=False)
            
            # Auto-adjust column widths
            for sheet_name in writer.sheets:
                worksheet = writer.sheets[sheet_name]
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    adjusted_width = min(max_length + 2, 50)
                    worksheet.column_dimensions[column_letter].width = adjusted_width
        
        print(f"✅ Excel file created: {excel_filename}")
        
        # 2. Export to CSV
        print("📄 Creating CSV files...")
        sports_csv = f"sports_members_{timestamp}.csv"
        users_csv = f"users_{timestamp}.csv"
        
        # Sports members CSV
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM sports_members ORDER BY created_at DESC")
        sports_members = cursor.fetchall()
        
        with open(sports_csv, 'w', newline='', encoding='utf-8') as csvfile:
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
        
        # Users CSV
        cursor.execute("SELECT * FROM users ORDER BY created_at DESC")
        users = cursor.fetchall()
        
        with open(users_csv, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['User ID', 'Email Address', 'Account Created']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for user in users:
                writer.writerow({
                    'User ID': user['id'],
                    'Email Address': user['email'],
                    'Account Created': user['created_at']
                })
        
        print(f"✅ CSV files created: {sports_csv}, {users_csv}")
        
        # Summary
        print(f"\n🎯 EXPORT COMPLETE!")
        print(f"📁 Files created:")
        print(f"   • Excel: {excel_filename}")
        print(f"   • CSV (Members): {sports_csv}")
        print(f"   • CSV (Users): {users_csv}")
        print(f"📊 Data exported:")
        print(f"   • {member_count} sports members")
        print(f"   • {user_count} users")
        
        if member_count > 0:
            print(f"\n📋 Sample member data:")
            cursor.execute("SELECT first_name, last_name, email, sport_preference FROM sports_members LIMIT 3")
            sample_members = cursor.fetchall()
            for i, member in enumerate(sample_members, 1):
                sport = f" - {member['sport_preference']}" if member['sport_preference'] else ""
                print(f"   {i}. {member['first_name']} {member['last_name']} ({member['email']}){sport}")
        
        print(f"\n💡 You can open these files in Excel, Google Sheets, or any spreadsheet application!")
        
    except Exception as e:
        print(f"❌ Error during export: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    auto_export_all()
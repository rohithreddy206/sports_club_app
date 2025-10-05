#!/usr/bin/env python3
"""
Excel Export for Sports Club Database
This script exports all sports member data to an Excel file with proper formatting.
"""

import sqlite3
import pandas as pd
import os
from datetime import datetime

# Database configuration
DB_FILE = "sports_club.db"

def export_to_excel():
    """Export all sports member data to Excel file"""
    
    # Check if database exists
    if not os.path.exists(DB_FILE):
        print(f"❌ Database file '{DB_FILE}' not found!")
        print("Make sure you're running this from the correct directory.")
        return
    
    try:
        # Connect to database
        conn = sqlite3.connect(DB_FILE)
        
        print("📊 Exporting Sports Club Data to Excel...")
        print("=" * 50)
        
        # Query sports members data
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
        
        # Query users data
        users_query = """
        SELECT 
            id as 'User ID',
            email as 'Email Address',
            created_at as 'Account Created'
        FROM users 
        ORDER BY created_at DESC
        """
        
        # Read data into DataFrames
        sports_df = pd.read_sql_query(sports_query, conn)
        users_df = pd.read_sql_query(users_query, conn)
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        excel_filename = f"sports_club_data_{timestamp}.xlsx"
        
        # Create Excel writer object
        with pd.ExcelWriter(excel_filename, engine='openpyxl') as writer:
            # Write sports members data
            sports_df.to_excel(writer, sheet_name='Sports Members', index=False)
            
            # Write users data
            users_df.to_excel(writer, sheet_name='Users', index=False)
            
            # Get workbook and worksheets for formatting
            workbook = writer.book
            sports_sheet = writer.sheets['Sports Members']
            users_sheet = writer.sheets['Users']
            
            # Auto-adjust column widths for sports members sheet
            for column in sports_sheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                
                adjusted_width = min(max_length + 2, 50)  # Cap at 50 characters
                sports_sheet.column_dimensions[column_letter].width = adjusted_width
            
            # Auto-adjust column widths for users sheet
            for column in users_sheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                
                adjusted_width = min(max_length + 2, 50)
                users_sheet.column_dimensions[column_letter].width = adjusted_width
        
        # Display results
        sports_count = len(sports_df)
        users_count = len(users_df)
        
        print(f"✅ Export completed successfully!")
        print(f"📁 File saved as: {excel_filename}")
        print(f"📋 Sports Members exported: {sports_count}")
        print(f"👥 Users exported: {users_count}")
        
        if sports_count > 0:
            print(f"\n📊 Sports Members Data Summary:")
            print(f"   • First member: {sports_df.iloc[0]['First Name']} {sports_df.iloc[0]['Last Name']}")
            print(f"   • Latest registration: {sports_df.iloc[0]['Registration Date']}")
            
            # Show sport preferences summary
            sport_counts = sports_df['Sport Preference'].value_counts()
            if not sport_counts.empty:
                print(f"   • Popular sports: {', '.join(sport_counts.head(3).index.tolist())}")
        else:
            print(f"\n💡 No sports members found in database.")
            print(f"   Members will appear here once they register through your form.")
        
        print(f"\n🎯 You can now open '{excel_filename}' in Excel or any spreadsheet application!")
        
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
    except Exception as e:
        print(f"❌ Error during export: {e}")
        print("Make sure you have pandas and openpyxl installed:")
        print("pip install pandas openpyxl")
    finally:
        if 'conn' in locals():
            conn.close()

def export_with_summary():
    """Export data with additional summary information"""
    
    try:
        conn = sqlite3.connect(DB_FILE)
        
        # Get detailed summary data
        cursor = conn.cursor()
        
        # Count by sport preference
        cursor.execute("""
        SELECT sport_preference, COUNT(*) as count 
        FROM sports_members 
        WHERE sport_preference IS NOT NULL 
        GROUP BY sport_preference
        """)
        sport_summary = cursor.fetchall()
        
        # Count by membership type
        cursor.execute("""
        SELECT membership_type, COUNT(*) as count 
        FROM sports_members 
        WHERE membership_type IS NOT NULL 
        GROUP BY membership_type
        """)
        membership_summary = cursor.fetchall()
        
        # Registration trends (by date)
        cursor.execute("""
        SELECT DATE(created_at) as registration_date, COUNT(*) as daily_registrations
        FROM sports_members 
        GROUP BY DATE(created_at)
        ORDER BY registration_date DESC
        """)
        registration_trends = cursor.fetchall()
        
        # Create summary DataFrames
        sport_summary_df = pd.DataFrame(sport_summary, columns=['Sport Preference', 'Count'])
        membership_summary_df = pd.DataFrame(membership_summary, columns=['Membership Type', 'Count'])
        trends_df = pd.DataFrame(registration_trends, columns=['Registration Date', 'Daily Registrations'])
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        excel_filename = f"sports_club_complete_report_{timestamp}.xlsx"
        
        # Main data queries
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
        
        # Create Excel with multiple sheets
        with pd.ExcelWriter(excel_filename, engine='openpyxl') as writer:
            # Main data sheets
            sports_df.to_excel(writer, sheet_name='Sports Members', index=False)
            users_df.to_excel(writer, sheet_name='Users', index=False)
            
            # Summary sheets
            if not sport_summary_df.empty:
                sport_summary_df.to_excel(writer, sheet_name='Sports Summary', index=False)
            
            if not membership_summary_df.empty:
                membership_summary_df.to_excel(writer, sheet_name='Membership Summary', index=False)
            
            if not trends_df.empty:
                trends_df.to_excel(writer, sheet_name='Registration Trends', index=False)
            
            # Auto-adjust all sheets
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
        
        print(f"✅ Complete report exported: {excel_filename}")
        return excel_filename
        
    except Exception as e:
        print(f"❌ Error creating summary report: {e}")
        return None
    finally:
        if 'conn' in locals():
            conn.close()

def main():
    """Main function with options"""
    print("🏆 SPORTS CLUB DATA EXPORT TO EXCEL")
    print("=" * 50)
    print("1. Basic export (Members + Users)")
    print("2. Complete report (with summaries)")
    print("3. Exit")
    print("-" * 50)
    
    try:
        choice = input("Choose export type (1-3): ").strip()
        
        if choice == '1':
            export_to_excel()
        elif choice == '2':
            filename = export_with_summary()
            if filename:
                print(f"📈 Complete report with summaries created!")
        elif choice == '3':
            print("👋 Goodbye!")
        else:
            print("❌ Invalid choice. Running basic export...")
            export_to_excel()
            
    except KeyboardInterrupt:
        print("\n👋 Export cancelled.")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
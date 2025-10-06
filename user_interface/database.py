import sqlite3
import os

# Database configuration - ensure it's in the same directory as this file
DB_FILE = os.path.join(os.path.dirname(__file__), "sports_club.db")

def get_db_connection():
    """Get database connection with row factory"""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    """Create all necessary tables"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create sports club members table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sports_members(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name VARCHAR(50) NOT NULL,
            last_name VARCHAR(50) NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone VARCHAR(15) NOT NULL,
            date_of_birth DATE,
            sport_preference VARCHAR(100),
            membership_type VARCHAR(50),
            emergency_contact VARCHAR(15),
            address TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()

def create_user(email, password_hash):
    """Create a new user"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Check if user already exists first
        cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
        if cursor.fetchone():
            return False
            
        cursor.execute("INSERT INTO users (email, password_hash) VALUES (?, ?)", (email, password_hash))
        conn.commit()
        print(f"User created successfully: {email}")  # Debug print
        return True
    except sqlite3.Error as e:
        print(f"Database error creating user: {e}")  # Debug print
        return False
    finally:
        conn.close()

def get_user_by_email(email):
    """Get user by email"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()
    conn.close()
    return user

def create_sports_member(first_name, last_name, email, phone, date_of_birth=None, 
                        sport_preference=None, membership_type=None, emergency_contact=None, address=None):
    """Create a new sports member"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT INTO sports_members 
            (first_name, last_name, email, phone, date_of_birth, sport_preference, 
             membership_type, emergency_contact, address) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (first_name, last_name, email, phone, date_of_birth, sport_preference, 
              membership_type, emergency_contact, address))
        
        conn.commit()
        member_id = cursor.lastrowid
        print(f"Sports member created successfully: {first_name} {last_name}")  # Debug print
        return member_id
    except sqlite3.Error as e:
        print(f"Database error creating sports member: {e}")  # Debug print
        return None
    finally:
        conn.close()

# Initialize database when module is imported
try:
    create_tables()
    print(f"Database initialized at: {DB_FILE}")  # Debug print
except Exception as e:
    print(f"Error initializing database: {e}")

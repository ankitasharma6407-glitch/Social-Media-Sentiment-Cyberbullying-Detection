import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import os
import re

DB_PATH = 'social_media_analyzer.db'

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def init_auth_db():
    """Initialize user authentication database"""
    if not os.path.exists(DB_PATH):
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()
        print("User database initialized")

def register_user(email, username, password):
    """Register a new user"""
    # Validate email format
    if not validate_email(email):
        return False, "Invalid email format"
    
    # Validate username length
    if len(username) < 3:
        return False, "Username must be at least 3 characters"
    
    # Validate password length
    if len(password) < 6:
        return False, "Password must be at least 6 characters"
    
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        hashed_password = generate_password_hash(password)
        
        c.execute('''
            INSERT INTO users (email, username, password)
            VALUES (?, ?, ?)
        ''', (email, username, hashed_password))
        
        conn.commit()
        conn.close()
        return True, "Registration successful!"
    except sqlite3.IntegrityError as e:
        if 'email' in str(e):
            return False, "Email already registered"
        elif 'username' in str(e):
            return False, "Username already taken"
        else:
            return False, str(e)
    except Exception as e:
        return False, f"Error: {str(e)}"

def login_user(email, password):
    """Authenticate a user"""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        c.execute('SELECT id, username, password FROM users WHERE email = ?', (email,))
        result = c.fetchone()
        conn.close()
        
        if result:
            user_id, username, stored_password = result
            if check_password_hash(stored_password, password):
                return True, {"id": user_id, "username": username, "email": email}
            else:
                return False, "Invalid password"
        else:
            return False, "Email not found"
    except Exception as e:
        return False, f"Error: {str(e)}"

def get_user_by_id(user_id):
    """Get user info by ID"""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        c.execute('SELECT id, email, username, created_at FROM users WHERE id = ?', (user_id,))
        result = c.fetchone()
        conn.close()
        
        if result:
            return {"id": result[0], "email": result[1], "username": result[2], "created_at": result[3]}
        return None
    except Exception as e:
        print(f"Error: {str(e)}")
        return None

def update_user(user_id, username=None, password=None):
    """Update user profile"""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        if username and password:
            if len(password) < 6:
                return False, "Password must be at least 6 characters"
            hashed_password = generate_password_hash(password)
            c.execute('UPDATE users SET username = ?, password = ? WHERE id = ?', 
                     (username, hashed_password, user_id))
        elif username:
            c.execute('UPDATE users SET username = ? WHERE id = ?', (username, user_id))
        elif password:
            if len(password) < 6:
                return False, "Password must be at least 6 characters"
            hashed_password = generate_password_hash(password)
            c.execute('UPDATE users SET password = ? WHERE id = ?', (hashed_password, user_id))
        
        conn.commit()
        conn.close()
        return True, "Profile updated successfully"
    except sqlite3.IntegrityError as e:
        if 'username' in str(e):
            return False, "Username already taken"
        return False, str(e)
    except Exception as e:
        return False, f"Error: {str(e)}"

def delete_user(user_id):
    """Delete user account"""
    try:
        # Delete analyses from analysis_history.db
        try:
            from database import DB_PATH as ANALYSIS_DB_PATH
            analysis_conn = sqlite3.connect('analysis_history.db')
            analysis_c = analysis_conn.cursor()
            analysis_c.execute('DELETE FROM analyses WHERE user_id = ?', (user_id,))
            analysis_conn.commit()
            analysis_conn.close()
        except Exception as analysis_error:
            print(f"Note: Could not delete analyses - {str(analysis_error)}")
        
        # Delete user from users database
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('DELETE FROM users WHERE id = ?', (user_id,))
        conn.commit()
        conn.close()
        
        return True, "Account deleted successfully"
    except Exception as e:
        return False, f"Error: {str(e)}"

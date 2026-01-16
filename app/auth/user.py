"""
User Authentication Model
Handles user data, password hashing, and role management
"""

import sqlite3
import hashlib
import os
from datetime import datetime
from pathlib import Path

# User roles with permission levels
USER_ROLES = {
    'admin': {
        'level': 3,
        'permissions': ['view_cvs', 'parse_cvs', 'upload_cvs', 'search_cvs', 'delete_cvs', 'manage_users', 'view_stats', 'export_data'],
        'description': 'Full access to all features'
    },
    'analyst': {
        'level': 2,
        'permissions': ['view_cvs', 'parse_cvs', 'upload_cvs', 'search_cvs', 'view_stats', 'export_data'],
        'description': 'Can view, parse, and analyze CVs'
    },
    'viewer': {
        'level': 1,
        'permissions': ['view_cvs', 'search_cvs', 'view_stats'],
        'description': 'Can only view CVs and search'
    },
    'recruiter': {
        'level': 2,
        'permissions': ['view_cvs', 'parse_cvs', 'upload_cvs', 'search_cvs', 'view_stats'],
        'description': 'Can recruit and analyze candidates'
    }
}


class User:
    """User class for authentication and role management"""
    
    def __init__(self, username, password=None, email=None, role='viewer', created_at=None, last_login=None, is_active=True, user_id=None):
        """Initialize user object"""
        self.user_id = user_id
        self.username = username
        self.email = email
        self.role = role
        self.created_at = created_at or datetime.now().isoformat()
        self.last_login = last_login
        self.is_active = is_active
        
        if password:
            self.password_hash = self._hash_password(password)
        else:
            self.password_hash = None
    
    @staticmethod
    def _hash_password(password):
        """Hash password using PBKDF2 with SHA256"""
        salt = os.urandom(32)
        pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
        return salt.hex() + pwd_hash.hex()
    
    @staticmethod
    def _verify_password(stored_hash, provided_password):
        """Verify password against stored hash"""
        salt = bytes.fromhex(stored_hash[:64])
        stored_pwd_hash = stored_hash[64:]
        pwd_hash = hashlib.pbkdf2_hmac('sha256', provided_password.encode('utf-8'), salt, 100000)
        return pwd_hash.hex() == stored_pwd_hash
    
    def has_permission(self, permission):
        """Check if user has specific permission"""
        if self.role not in USER_ROLES:
            return False
        return permission in USER_ROLES[self.role]['permissions']
    
    def get_permissions(self):
        """Get all permissions for user's role"""
        if self.role not in USER_ROLES:
            return []
        return USER_ROLES[self.role]['permissions']
    
    def get_role_level(self):
        """Get numeric level of user's role"""
        if self.role not in USER_ROLES:
            return 0
        return USER_ROLES[self.role]['level']
    
    def to_dict(self):
        """Convert user to dictionary"""
        return {
            'user_id': self.user_id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'created_at': self.created_at,
            'last_login': self.last_login,
            'is_active': self.is_active,
            'permissions': self.get_permissions()
        }


class UserDatabase:
    """Database operations for users"""
    
    def __init__(self, db_path='cvs.db'):
        """Initialize user database"""
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize users table"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'viewer',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                is_active BOOLEAN DEFAULT 1,
                UNIQUE(username)
            )
        ''')
        
        # Create indexes for faster queries
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_username ON users(username)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_email ON users(email)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_role ON users(role)')
        
        conn.commit()
        conn.close()
    
    def create_user(self, username, email, password, role='viewer'):
        """Create new user"""
        try:
            user = User(username, password, email, role)
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO users (username, email, password_hash, role, is_active)
                VALUES (?, ?, ?, ?, 1)
            ''', (username, email, user.password_hash, role))
            
            conn.commit()
            user.user_id = cursor.lastrowid
            conn.close()
            
            return user
        except sqlite3.IntegrityError as e:
            raise ValueError(f"User creation failed: {str(e)}")
    
    def get_user_by_username(self, username):
        """Get user by username"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT user_id, username, email, password_hash, role, created_at, last_login, is_active
            FROM users WHERE username = ?
        ''', (username,))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        user = User(row[1], email=row[2], role=row[4], created_at=row[5], last_login=row[6], is_active=row[7], user_id=row[0])
        user.password_hash = row[3]
        return user
    
    def get_user_by_email(self, email):
        """Get user by email"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT user_id, username, email, password_hash, role, created_at, last_login, is_active
            FROM users WHERE email = ?
        ''', (email,))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        user = User(row[1], email=row[2], role=row[4], created_at=row[5], last_login=row[6], is_active=row[7], user_id=row[0])
        user.password_hash = row[3]
        return user
    
    def get_user_by_id(self, user_id):
        """Get user by ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT user_id, username, email, password_hash, role, created_at, last_login, is_active
            FROM users WHERE user_id = ?
        ''', (user_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        user = User(row[1], email=row[2], role=row[4], created_at=row[5], last_login=row[6], is_active=row[7], user_id=row[0])
        user.password_hash = row[3]
        return user
    
    def authenticate_user(self, username, password):
        """Authenticate user with username and password"""
        user = self.get_user_by_username(username)
        
        if not user:
            return None
        
        if not user.is_active:
            raise ValueError("User account is inactive")
        
        if User._verify_password(user.password_hash, password):
            # Update last login
            self.update_last_login(user.user_id)
            return user
        
        return None
    
    def update_last_login(self, user_id):
        """Update user's last login timestamp"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE user_id = ?
        ''', (user_id,))
        
        conn.commit()
        conn.close()
    
    def update_user_role(self, user_id, new_role):
        """Update user's role"""
        if new_role not in USER_ROLES:
            raise ValueError(f"Invalid role: {new_role}")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE users SET role = ? WHERE user_id = ?
        ''', (new_role, user_id))
        
        conn.commit()
        conn.close()
    
    def deactivate_user(self, user_id):
        """Deactivate user account"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE users SET is_active = 0 WHERE user_id = ?
        ''', (user_id,))
        
        conn.commit()
        conn.close()
    
    def activate_user(self, user_id):
        """Activate user account"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE users SET is_active = 1 WHERE user_id = ?
        ''', (user_id,))
        
        conn.commit()
        conn.close()
    
    def get_all_users(self):
        """Get all users"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT user_id, username, email, role, created_at, last_login, is_active
            FROM users ORDER BY created_at DESC
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        users = []
        for row in rows:
            user = User(row[1], email=row[2], role=row[3], created_at=row[4], last_login=row[5], is_active=row[6], user_id=row[0])
            users.append(user)
        
        return users
    
    def get_user_count(self):
        """Get total number of users"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM users')
        count = cursor.fetchone()[0]
        conn.close()
        
        return count

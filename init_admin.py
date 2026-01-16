#!/usr/bin/env python3
"""
Initialize Admin User for CV Parsing System

This script creates an initial admin user for the CV Parsing System.
Run this once after deployment to create your admin account.

Usage:
    python init_admin.py
"""

import sys
import os
from getpass import getpass

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.auth.user import UserDatabase


def create_admin_user():
    """Create an admin user with user input."""
    print("\n" + "="*60)
    print("CV Parsing System - Admin User Setup")
    print("="*60 + "\n")
    
    user_db = UserDatabase()
    
    # Get admin credentials
    username = input("Enter admin username: ").strip()
    if not username:
        print("❌ Username cannot be empty!")
        return False
    
    # Check if username already exists
    existing_user = user_db.get_user_by_username(username)
    if existing_user:
        print(f"❌ Username '{username}' already exists!")
        return False
    
    email = input("Enter admin email: ").strip()
    if not email or '@' not in email:
        print("❌ Invalid email address!")
        return False
    
    # Check if email already exists
    existing_email = user_db.get_user_by_email(email)
    if existing_email:
        print(f"❌ Email '{email}' already registered!")
        return False
    
    while True:
        password = getpass("Enter admin password (min 8 characters): ")
        if len(password) < 8:
            print("❌ Password must be at least 8 characters!")
            continue
        
        confirm_password = getpass("Confirm password: ")
        if password != confirm_password:
            print("❌ Passwords don't match!")
            continue
        
        break
    
    # Create the admin user
    try:
        user = user_db.create_user(
            username=username,
            email=email,
            password=password,
            role='admin'
        )
        
        if user:
            print("\n" + "="*60)
            print("✅ Admin user created successfully!")
            print("="*60)
            print(f"\n📊 User Details:")
            print(f"   Username: {user.username}")
            print(f"   Email: {user.email}")
            print(f"   Role: {user.role}")
            print(f"   Status: {'Active' if user.is_active else 'Inactive'}")
            print(f"\n💡 You can now login at: http://localhost:5000/auth/login")
            print(f"\n✨ Features available to admin:")
            print(f"   • View and parse CVs")
            print(f"   • Upload CVs")
            print(f"   • Search and filter CVs")
            print(f"   • Delete CVs")
            print(f"   • View statistics and reports")
            print(f"   • Manage user roles and permissions")
            print(f"   • Export data")
            print("\n" + "="*60 + "\n")
            return True
        else:
            print("❌ Failed to create admin user!")
            return False
            
    except Exception as e:
        print(f"❌ Error creating admin user: {str(e)}")
        return False


def main():
    """Main entry point."""
    try:
        success = create_admin_user()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️ Setup cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    main()

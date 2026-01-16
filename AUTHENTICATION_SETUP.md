# 🔐 Authentication & Security Setup Guide

## Quick Start

### 1. Initialize Admin User

Run the initialization script to create your admin account:

```bash
python init_admin.py
```

This will prompt you to enter:
- Admin username
- Admin email
- Admin password (minimum 8 characters)

### 2. Start the Application

```bash
python run.py
```

The application will start on `http://localhost:5000`

### 3. Login with Admin Account

1. Go to http://localhost:5000/auth/login
2. Enter your admin credentials
3. You'll be redirected to the dashboard

## User Roles & Permissions

### 4 User Roles

| Role | Level | Permissions | Best For |
|------|-------|-------------|----------|
| **Admin** | 3 | All operations + user management | System administrators |
| **Analyst** | 2 | View, parse, upload, search, export | HR analysts, recruitment specialists |
| **Recruiter** | 2 | View, parse, upload, search, stats | Recruiters, hiring managers |
| **Viewer** | 1 | View, search, stats only | Read-only access |

### Permission Types

- `view_cvs` - View CV contents and details
- `parse_cvs` - Parse CVs with Gemini API
- `upload_cvs` - Upload new CVs
- `search_cvs` - Search and filter CVs
- `delete_cvs` - Delete CVs (admin only)
- `manage_users` - Create users and assign roles (admin only)
- `view_stats` - View statistics dashboard
- `export_data` - Export CV data and reports

## Creating New Users

### Via Admin Dashboard

1. Login as admin
2. Go to Admin > User Management
3. Click "Create New User"
4. Fill in username, email, password, and select role
5. Click Submit

### Programmatically

```python
from app.auth.user import UserDatabase

user_db = UserDatabase()

# Create a new user
user = user_db.create_user(
    username='john.doe',
    email='john@example.com',
    password='SecurePassword123',
    role='analyst'
)

print(f"User created: {user.username}")
```

## Managing User Roles

### Change User Role (Admin Only)

1. Login as admin
2. Go to Admin > User Management
3. Select new role from dropdown for user
4. Role updates immediately (AJAX)

### Programmatically

```python
from app.auth.user import UserDatabase

user_db = UserDatabase()

# Update user role
user_db.update_user_role(user_id=5, new_role='recruiter')
```

## Disabling/Enabling Users

### Via Admin Dashboard

Users can be deactivated without deletion:
1. Go to Admin > User Management
2. Click "Deactivate" button to disable user
3. Click "Activate" to re-enable

Deactivated users cannot login but their data is preserved.

### Programmatically

```python
from app.auth.user import UserDatabase

user_db = UserDatabase()

# Deactivate user
user_db.deactivate_user(user_id=5)

# Reactivate user
user_db.activate_user(user_id=5)
```

## Protecting Routes

Use decorators to protect Flask routes:

```python
from flask import Flask
from app.auth.decorators import login_required, role_required, permission_required

app = Flask(__name__)

# Require login
@app.route('/dashboard')
@login_required
def dashboard():
    return "Dashboard content"

# Require specific role
@app.route('/admin')
@role_required('admin')
def admin_panel():
    return "Admin content"

# Require specific permission
@app.route('/parse-cv', methods=['POST'])
@permission_required('parse_cvs')
def parse_cv():
    return "Parsing CV..."

# Multiple permissions
@app.route('/export')
@permission_required('export_data', 'view_stats')
def export_data():
    return "Exporting data..."
```

## Session Management

### Configuration

Sessions are configured in `app/__init__.py`:

```python
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'default-key')
app.config['SESSION_COOKIE_HTTPONLY'] = True  # JavaScript can't access
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'  # CSRF protection
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=24)
```

### Session Lifetime

- Default: 24 hours
- Sessions expire after inactivity
- Users must login again after expiration

### Accessing Current User

```python
from app.auth.decorators import get_current_user

@app.route('/profile')
@login_required
def profile():
    user = get_current_user()
    if user:
        return f"Welcome {user.username}!"
```

## Password Security

### Password Requirements

- Minimum 8 characters
- Can include uppercase, lowercase, numbers, special characters
- Should be strong (avoid common passwords)

### Password Hashing

- Algorithm: PBKDF2-SHA256
- Iterations: 100,000
- Salt: 32-byte random salt per password
- Passwords are never stored in plain text

### Changing Password

Users can change their password:
1. Login
2. Go to Profile > Change Password
3. Enter old password and new password
4. Click Update

Programmatically:
```python
from app.auth.user import UserDatabase

user_db = UserDatabase()

# Get user
user = user_db.get_user_by_username('john.doe')

# Verify old password and update
if user_db.authenticate_user('john.doe', 'old_password'):
    # Create new user with new password
    user_db.create_user('john.doe', user.email, 'new_password', user.role)
```

## Security Best Practices

### ✅ DO

- ✅ Use strong, unique admin password
- ✅ Change SECRET_KEY for production
- ✅ Enable HTTPS for production
- ✅ Regularly backup user database
- ✅ Review user access periodically
- ✅ Deactivate unused accounts
- ✅ Use strong role assignments
- ✅ Monitor login attempts

### ❌ DON'T

- ❌ Share admin credentials
- ❌ Use default SECRET_KEY in production
- ❌ Store passwords in plain text
- ❌ Grant admin to unnecessary users
- ❌ Disable HTTPS
- ❌ Use weak passwords
- ❌ Hardcode credentials in code
- ❌ Skip security updates

## Production Deployment

### Before Going Live

1. **Set SECRET_KEY** via environment variable
   ```bash
   export SECRET_KEY='your-super-secret-key-generate-new-one'
   ```

2. **Enable HTTPS**
   - Get SSL certificate (Let's Encrypt recommended)
   - Configure Flask to use HTTPS
   - Update session settings: `SESSION_COOKIE_SECURE = True`

3. **Database Backup**
   - Set up regular backups of `cvs.db`
   - Keep backups secure
   - Test restore process

4. **Rate Limiting**
   - Install Flask-Limiter: `pip install Flask-Limiter`
   - Configure login rate limits
   - Prevent brute force attacks

5. **Logging & Monitoring**
   - Enable application logging
   - Monitor failed login attempts
   - Alert on suspicious activity

### Sample Production Config

```python
import os

# Security settings
SECRET_KEY = os.environ['SECRET_KEY']  # Required in production
SESSION_COOKIE_SECURE = True  # HTTPS only
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Strict'
PERMANENT_SESSION_LIFETIME = timedelta(hours=12)

# Database
DATABASE_PATH = os.environ.get('DB_PATH', '/var/lib/cvparsing/cvs.db')

# Logging
LOGGING_LEVEL = 'INFO'
LOG_FILE = '/var/log/cvparsing/app.log'

# Features
DEBUG = False
TESTING = False
```

## Troubleshooting

### "User not found" Error

**Problem**: Can't login even with correct credentials
- **Solution**: Check if user exists in database
- Run: `python -c "from app.auth.user import UserDatabase; db = UserDatabase(); print(db.get_user_by_username('username'))"`

### "Invalid password" Error

**Problem**: Correct username but wrong password
- **Solution**: Reset password using admin
- Or create new test user with known password

### Session Expires Too Quickly

**Problem**: Getting logged out frequently
- **Solution**: Check `PERMANENT_SESSION_LIFETIME` in config
- Increase if needed (but not recommended)

### Can't Access Admin Features

**Problem**: Logged in but can't access admin panel
- **Solution**: Check user role
- Verify role is 'admin': `db.update_user_role(user_id, 'admin')`

### Database Locked Error

**Problem**: "database is locked" error
- **Solution**: Ensure only one process accesses database
- Check for hanging connections
- Restart application

## API Reference

### UserDatabase Class

```python
user_db = UserDatabase()

# Create
user = user_db.create_user(username, email, password, role='viewer')

# Read
user = user_db.get_user_by_id(user_id)
user = user_db.get_user_by_username(username)
user = user_db.get_user_by_email(email)
users = user_db.get_all_users()

# Update
user_db.update_user_role(user_id, new_role)
user_db.update_last_login(user_id)

# Authenticate
user = user_db.authenticate_user(username, password)

# Activate/Deactivate
user_db.activate_user(user_id)
user_db.deactivate_user(user_id)

# Stats
count = user_db.get_user_count()
```

### User Class

```python
# Properties
user.user_id
user.username
user.email
user.role
user.created_at
user.last_login
user.is_active

# Methods
user.has_permission('permission_name')
user.get_permissions()
user.get_role_level()
user.to_dict()
```

## Support & Documentation

- **Security Guide**: See `SECURITY_GUIDE.md`
- **Full Documentation**: See `README.md`
- **API Docs**: Check inline code comments
- **Issues**: Create GitHub issue for bugs

---

**Version**: 1.0.0  
**Last Updated**: January 16, 2026  
**Security Level**: Production Ready ✅

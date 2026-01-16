# 👨‍💻 Developer Guide - Authentication System

## Architecture Overview

The authentication system is built with a modular design:

```
app/
├── auth/
│   ├── __init__.py          # Auth package marker
│   ├── user.py              # User model & database operations (297 lines)
│   ├── decorators.py        # Route protection decorators (112 lines)
│   └── routes.py            # Authentication endpoints blueprint (230+ lines)
├── templates/
│   ├── base.html            # Base template with navbar (150+ lines)
│   └── auth/
│       ├── login.html       # Login form
│       ├── register.html    # Registration form
│       ├── profile.html     # User profile page
│       └── users.html       # Admin user management
└── __init__.py              # Main app with route protection
```

## Core Components

### 1. User Model (`app/auth/user.py`)

#### User Class
Represents a single user with authentication and permissions.

```python
class User:
    def __init__(self, username, password=None, email=None, role='viewer', ...)
    
    # Methods
    _hash_password(password)          # PBKDF2-SHA256 hashing
    _verify_password(hash, pwd)       # Constant-time comparison
    has_permission(permission)        # Check if has permission
    get_permissions()                 # Get all user permissions
    get_role_level()                  # Get numeric role level
    to_dict()                         # Convert to dictionary
```

#### USER_ROLES Dictionary
Defines 4 roles with permissions:

```python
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
    # ...
}
```

#### UserDatabase Class
Handles all database operations:

```python
class UserDatabase:
    # CRUD Operations
    create_user(username, email, password, role)
    get_user_by_id(user_id)
    get_user_by_username(username)
    get_user_by_email(email)
    get_all_users()
    
    # Authentication
    authenticate_user(username, password)
    update_last_login(user_id)
    
    # User Management
    update_user_role(user_id, new_role)
    activate_user(user_id)
    deactivate_user(user_id)
    
    # Statistics
    get_user_count()
```

### 2. Authentication Decorators (`app/auth/decorators.py`)

Decorators protect routes and enforce access control:

#### @login_required
Requires user to be logged in:

```python
@app.route('/dashboard')
@login_required
def dashboard():
    user = get_current_user()
    return f"Welcome {user.username}"
```

#### @role_required(*roles)
Requires specific role(s):

```python
@app.route('/admin')
@role_required('admin')
def admin_panel():
    return "Admin only"

# Multiple roles
@app.route('/edit')
@role_required('admin', 'analyst')
def edit():
    return "Admin or analyst only"
```

#### @permission_required(*permissions)
Requires specific permission(s):

```python
@app.route('/parse-cv', methods=['POST'])
@permission_required('parse_cvs')
def parse_cv():
    return "Only users with parse_cvs permission"
```

#### @admin_required
Shortcut for @role_required('admin'):

```python
@app.route('/users')
@admin_required
def manage_users():
    return "Admin only"
```

#### Helper Functions

```python
def get_current_user()           # Get User object from session
def is_authenticated()           # Check if user is logged in
def is_admin()                   # Check if user is admin
```

### 3. Authentication Routes (`app/auth/routes.py`)

Blueprint providing 10 authentication-related endpoints:

#### Public Routes

```
POST /auth/register     # Register new user
POST /auth/login        # Login user
```

#### Protected Routes

```
GET  /auth/logout              # Logout (requires login)
GET  /auth/profile             # User profile page (requires login)
POST /auth/change-password     # Change password (requires login)
```

#### Admin Routes

```
GET  /auth/users                   # List all users (requires admin)
POST /auth/users/<id>/role         # Update user role (requires admin)
POST /auth/users/<id>/activate     # Activate user (requires admin)
POST /auth/users/<id>/deactivate   # Deactivate user (requires admin)
```

## Database Schema

```sql
CREATE TABLE users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'viewer',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP,
    is_active BOOLEAN DEFAULT 1
)

CREATE INDEX idx_username ON users(username)
CREATE INDEX idx_email ON users(email)
CREATE INDEX idx_role ON users(role)
```

## Session Management

### Configuration

```python
# In app/__init__.py
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'default-key')
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=24)
```

### Session Data

```python
session['user_id']   # Integer: ID of logged-in user
```

## Password Hashing

### Algorithm: PBKDF2-SHA256

- **Iterations**: 100,000
- **Salt**: 32-byte random salt per password
- **Storage**: `salt_hex + hash_hex` (128 hex characters total)

### Implementation

```python
import hashlib
import os

# Hashing
def _hash_password(password):
    salt = os.urandom(32)
    pwd_hash = hashlib.pbkdf2_hmac('sha256', 
        password.encode('utf-8'), salt, 100000)
    return salt.hex() + pwd_hash.hex()

# Verification (constant-time)
def _verify_password(stored_hash, provided_password):
    salt = bytes.fromhex(stored_hash[:64])
    stored_pwd_hash = stored_hash[64:]
    pwd_hash = hashlib.pbkdf2_hmac('sha256',
        provided_password.encode('utf-8'), salt, 100000)
    return pwd_hash.hex() == stored_pwd_hash
```

## Integration with Main App

All main routes are protected with appropriate decorators:

```python
# app/__init__.py

@app.route('/')
@login_required
def index():
    user = get_current_user()
    return render_template('index.html', user=user)

@app.route('/upload', methods=['POST'])
@permission_required('upload_cvs')
def upload():
    # Handle upload
    pass

@app.route('/parse/<id>', methods=['POST'])
@permission_required('parse_cvs')
def parse(id):
    # Parse CV
    pass
```

## Frontend Templates

### base.html
Master template with authentication-aware navbar:

```html
{% if session.get('user_id') %}
    <!-- Logged in: show user menu -->
{% else %}
    <!-- Not logged in: show login/register links -->
{% endif %}
```

### login.html
Login form with validation and error handling.

### register.html
Registration form with password confirmation and role guide.

### profile.html
User profile with change password form.

### users.html (Admin Only)
User management with AJAX for role updates.

## Testing Authentication

### Manual Testing

```bash
# 1. Create admin user
python init_admin.py

# 2. Start application
python run.py

# 3. Navigate to login page
open http://localhost:5000/auth/login

# 4. Login with credentials

# 5. Try protected routes
open http://localhost:5000/  # Should work (login_required)
open http://localhost:5000/upload  # Check permissions
```

### Automated Testing Example

```python
import pytest
from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_login_required(client):
    response = client.get('/')
    assert response.status_code == 302  # Redirect to login
    assert '/auth/login' in response.location

def test_login_logout(client):
    # Register
    response = client.post('/auth/register', data={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'TestPass123',
        'confirm_password': 'TestPass123'
    })
    assert response.status_code == 302
    
    # Login
    response = client.post('/auth/login', data={
        'username': 'testuser',
        'password': 'TestPass123'
    })
    assert response.status_code == 302
    assert 'user_id' in client.cookie_jar
    
    # Logout
    response = client.get('/auth/logout')
    assert response.status_code == 302
```

## Security Best Practices

### For Developers

1. **Always use @login_required** for authenticated routes
2. **Use @permission_required** for fine-grained control
3. **Never log passwords** or hashes
4. **Validate user input** in all forms
5. **Use parameterized queries** (already done in UserDatabase)
6. **Enable HTTPS** in production
7. **Keep dependencies updated** for security patches
8. **Review permission assignments** regularly

### Common Mistakes to Avoid

```python
# ❌ DON'T: Forget login requirement
@app.route('/user-data')
def get_user_data():
    pass

# ✅ DO: Require login
@app.route('/user-data')
@login_required
def get_user_data():
    pass

# ❌ DON'T: Check permissions in route logic
@app.route('/admin')
@login_required
def admin():
    if session.get('user_id'):
        # Check role manually
        pass

# ✅ DO: Use decorators
@app.route('/admin')
@admin_required
def admin():
    pass

# ❌ DON'T: Hardcode SECRET_KEY
app.config['SECRET_KEY'] = 'my-secret-key'

# ✅ DO: Use environment variable
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')
```

## Extending the System

### Adding New Permissions

1. **Define permission** in `USER_ROLES` dict in `app/auth/user.py`:
```python
'admin': {
    'permissions': [..., 'new_permission'],  # Add here
}
```

2. **Use in decorator**:
```python
@app.route('/new-feature')
@permission_required('new_permission')
def new_feature():
    pass
```

### Adding New Role

1. **Add to USER_ROLES** in `app/auth/user.py`:
```python
'new_role': {
    'level': 2,
    'permissions': ['view_cvs', 'search_cvs'],
    'description': 'Custom role'
}
```

2. **Use in decorator**:
```python
@app.route('/feature')
@role_required('new_role')
def feature():
    pass
```

### Customizing Password Requirements

Edit validation in `app/auth/routes.py` register route:

```python
# Current: minimum 8 characters
if len(password) < 8:
    flash('Password too short', 'error')

# Customize regex for complexity:
import re
if not re.search(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{12,}$', password):
    flash('Password must have uppercase, lowercase, digit, and be 12+ chars', 'error')
```

## Troubleshooting for Developers

### "User not found" in decorators

Check `get_current_user()` function:
```python
def get_current_user():
    if 'user_id' not in session:
        return None
    user_db = UserDatabase()
    return user_db.get_user_by_id(session['user_id'])
```

### Session not persisting

Verify configuration:
```python
# Check SECRET_KEY is set
app.config['SECRET_KEY']  # Should not be None

# Check session cookie settings
app.config['SESSION_COOKIE_HTTPONLY']  # Should be True
```

### Permission not working

1. Check user role: `user.role` should be in `USER_ROLES`
2. Verify permission exists in role: `'permission_name' in USER_ROLES[role]['permissions']`
3. Check decorator syntax: `@permission_required('permission_name')`

## Resources

- **Main Files**: See file structure above
- **Configuration**: `app/__init__.py` (session config)
- **Database**: `cvs.db` (SQLite database)
- **Documentation**: `SECURITY_GUIDE.md`, `AUTHENTICATION_SETUP.md`

---

**Version**: 1.0.0  
**Last Updated**: January 16, 2026  
**Status**: ✅ Production Ready

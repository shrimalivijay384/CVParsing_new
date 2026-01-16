# 🔐 User Authentication & Role-Based Access Control

## Overview

The CV Parsing System now includes a comprehensive user authentication and role-based access control (RBAC) system to securely manage user access and permissions.

## Features

### 1. User Authentication
- **Secure Password Hashing**: Uses PBKDF2 with SHA256 (100,000 iterations)
- **Session Management**: Secure HTTP-only cookies with session tracking
- **Login/Registration**: User-friendly registration and login interface
- **Password Security**: Minimum 8 characters, supports strong passwords
- **Account Activation**: Admin can activate/deactivate user accounts

### 2. Role-Based Access Control (RBAC)

Four predefined roles with different permission levels:

#### **Admin** (Level 3)
- **Permissions**: All permissions
- **Capabilities**:
  - View all CVs
  - Parse CVs with Gemini API
  - Upload CVs
  - Search CVs
  - Delete CVs
  - Manage user roles and accounts
  - View statistics
  - Export data
- **Use Case**: System administrators and super users

#### **Analyst** (Level 2)
- **Permissions**: view_cvs, parse_cvs, upload_cvs, search_cvs, view_stats, export_data
- **Capabilities**:
  - Upload and analyze CVs
  - Parse with AI
  - Search and filter candidates
  - View statistics
  - Export reports
- **Use Case**: HR analysts and recruitment specialists

#### **Recruiter** (Level 2)
- **Permissions**: view_cvs, parse_cvs, upload_cvs, search_cvs, view_stats
- **Capabilities**:
  - Manage candidate data
  - Upload resumes
  - Parse and analyze
  - Search candidates
  - View statistics
- **Use Case**: Recruiters and hiring managers

#### **Viewer** (Level 1 - Default)
- **Permissions**: view_cvs, search_cvs, view_stats
- **Capabilities**:
  - View CVs
  - Search candidates
  - View statistics
- **Use Case**: General users and read-only access

## Architecture

### Database Schema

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
```

### Key Components

1. **User Model** (`app/auth/user.py`)
   - User class for representing users
   - Password hashing and verification
   - Permission checking methods
   - UserDatabase class for CRUD operations

2. **Authentication Decorators** (`app/auth/decorators.py`)
   - `@login_required`: Requires user to be logged in
   - `@role_required(*roles)`: Requires specific role(s)
   - `@permission_required(*permissions)`: Requires specific permission(s)
   - `@admin_required`: Shortcut for admin role requirement

3. **Authentication Routes** (`app/auth/routes.py`)
   - `/auth/register`: User registration
   - `/auth/login`: User login
   - `/auth/logout`: User logout
   - `/auth/profile`: User profile page
   - `/auth/change-password`: Change password
   - `/auth/users`: User management (admin only)
   - `/auth/users/<id>/role`: Update user role (admin only)
   - `/auth/users/<id>/deactivate`: Deactivate user (admin only)
   - `/auth/users/<id>/activate`: Activate user (admin only)

## Security Features

### Password Security
- **Hashing Algorithm**: PBKDF2-SHA256
- **Iterations**: 100,000 iterations
- **Salt**: Random 32-byte salt per password
- **Storage**: Salted hash stored, never plain text

### Session Security
- **Session Cookie**: HttpOnly flag prevents JavaScript access
- **Session Timeout**: 24-hour expiration
- **Secure Cookies**: HTTPS only in production
- **SameSite**: Lax SameSite attribute for CSRF protection

### Access Control
- **Route Protection**: All sensitive routes require login
- **Permission Validation**: Endpoints verify user permissions
- **Admin Functions**: User management requires admin role
- **Action Logging**: All admin actions are logged

## Installation & Setup

### 1. Database Initialization

Users table is automatically created on first run:

```python
from app.auth.user import UserDatabase

user_db = UserDatabase()
# Table created automatically
```

### 2. Environment Configuration

Set in `.env` file:

```
SECRET_KEY=your-super-secret-key-change-in-production
FLASK_ENV=development  # or production
```

### 3. Create Admin User

```python
from app.auth.user import UserDatabase

user_db = UserDatabase()
admin_user = user_db.create_user(
    username='admin',
    email='admin@example.com',
    password='strong-password-123',
    role='admin'
)
```

## Usage Examples

### 1. Login

```
POST /auth/login
Form Data:
  - username: john_doe
  - password: securepass123
```

### 2. Register

```
POST /auth/register
Form Data:
  - username: john_doe
  - email: john@example.com
  - password: securepass123
  - confirm_password: securepass123
```

### 3. Protect a Route

```python
from app.auth.decorators import login_required, permission_required, admin_required

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    return render_template('admin/dashboard.html')

@app.route('/parse-cv', methods=['POST'])
@permission_required('parse_cvs')
def parse_cv():
    # Only users with parse_cvs permission
    pass

@app.route('/my-cvs')
@login_required
def my_cvs():
    # Any logged-in user
    pass
```

### 4. Check Current User

```python
from app.auth.decorators import get_current_user

@app.route('/profile')
def profile():
    user = get_current_user()
    if user:
        return f"Welcome {user.username}!"
    return "Not logged in"
```

## API Endpoints with Authentication

All CV-related endpoints now require authentication:

### Public Endpoints (No Auth Required)
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login user

### Protected Endpoints

| Endpoint | Method | Required Permission | Min Role |
|----------|--------|--------------------|----|
| `/` | GET | login | Any |
| `/upload` | POST | upload_cvs | Analyst/Recruiter/Admin |
| `/parse/<id>` | POST | parse_cvs | Analyst/Recruiter/Admin |
| `/cv/<id>` | GET | view_cvs | Viewer+ |
| `/search` | GET | search_cvs | Viewer+ |
| `/delete/<id>` | DELETE | delete_cvs | Admin |
| `/stats` | GET | view_stats | Viewer+ |
| `/cvs` | GET | view_cvs | Viewer+ |
| `/auth/profile` | GET | login | Any |
| `/auth/users` | GET | admin | Admin |

## Best Practices

### For Users
1. **Strong Passwords**: Use 12+ characters with mixed case and numbers
2. **Keep Sessions Secure**: Don't share session cookies
3. **Logout**: Always logout on shared computers
4. **Update Password**: Change password regularly
5. **Enable 2FA**: When available

### For Administrators
1. **Principle of Least Privilege**: Assign minimum necessary role
2. **Regular Audits**: Review user access periodically
3. **Deactivate Unused Accounts**: Remove inactive users
4. **Monitor Logs**: Check login and action logs
5. **Backup Database**: Regularly backup user database
6. **Update Secrets**: Change SECRET_KEY in production
7. **HTTPS Only**: Always use HTTPS in production

### For Developers
1. **Never Log Passwords**: Don't log password hashes or plain passwords
2. **Rate Limiting**: Implement login attempt rate limiting
3. **SQL Injection**: Use parameterized queries (already done)
4. **CSRF Protection**: Use Flask-WTF for form protection
5. **HTTPS**: Enforce HTTPS in production
6. **Audit Trail**: Log all security-relevant events

## Security Considerations

### Current Implementation
✅ Password hashing with salt
✅ Session management
✅ Login/Logout functionality
✅ Role-based access control
✅ Permission checking
✅ User activation/deactivation
✅ Password change functionality
✅ Secure decorators

### Recommended Enhancements
- 🔒 Two-factor authentication (2FA)
- 🔒 Email verification for new accounts
- 🔒 Password reset functionality
- 🔒 Login attempt rate limiting
- 🔒 HTTPS enforcement
- 🔒 CSRF protection tokens
- 🔒 Audit logging
- 🔒 OAuth/SSO integration

## Troubleshooting

### User Can't Login
1. Check username and password
2. Verify account is active: `user.is_active == True`
3. Check if role has permissions
4. Review error logs

### Permission Denied Error
1. Check user's role
2. Verify role has required permission
3. Check decorator usage on route
4. Verify session is valid

### Session Expires Too Quickly
1. Check `PERMANENT_SESSION_LIFETIME` config
2. Verify session cookie settings
3. Check for automatic session clearing

## Testing

### Test Login/Registration Flow

```python
def test_auth_flow():
    # Register
    response = client.post('/auth/register', data={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'TestPass123',
        'confirm_password': 'TestPass123'
    })
    assert response.status_code == 302  # Redirect to login
    
    # Login
    response = client.post('/auth/login', data={
        'username': 'testuser',
        'password': 'TestPass123'
    })
    assert response.status_code == 302  # Redirect to home
    
    # Check session
    assert 'user_id' in session
```

## Additional Resources

- OWASP Authentication Cheat Sheet
- NIST Password Guidelines
- OWASP Role-Based Access Control
- Flask Security Best Practices

## Support

For security issues or questions:
1. Check documentation first
2. Review code comments
3. Enable debug logging
4. Check application logs

---

**Version**: 1.0.0  
**Last Updated**: January 16, 2026  
**Status**: ✅ Production Ready

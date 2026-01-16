# 🚀 Quick Reference Guide - Authentication & Session Management

## 📋 Quick Facts

| Feature | Value |
|---------|-------|
| **Session Timeout** | 120 seconds (2 minutes) |
| **Password Algorithm** | PBKDF2-SHA256 with 100,000 iterations |
| **Session Token** | UUID4 (cryptographically secure) |
| **Token Storage** | Flask session + in-memory manager |
| **Session Check Interval** | 5 seconds (frontend) |
| **Warning Threshold** | 30 seconds before expiration |
| **Security Level** | Enterprise-grade |
| **Status** | ✅ Production-Ready |

---

## 🔑 Key Files

```
app/
├── auth/
│   ├── session_manager.py          # Core session lifecycle (400 lines)
│   ├── routes_enhanced.py          # Auth routes + AJAX endpoints (350 lines)
│   ├── decorators_enhanced.py      # Route protection decorators (200 lines)
│   └── models.py                   # User and Role models
├── templates/auth/
│   ├── login.html                  # Login page
│   ├── register.html               # Registration page
│   ├── profile_enhanced.html       # Profile with session monitor (300 lines)
│   └── change_password.html        # Password change (250 lines)
└── __init__.py                     # Flask app initialization
```

---

## 🔐 Security Highlights

✅ **Password Protection**
- PBKDF2-SHA256 with 100,000 iterations
- 32-byte random salt per user
- Constant-time comparison (prevents timing attacks)

✅ **Session Security**
- HTTPONLY cookies (XSS protection)
- SAMESITE attributes (CSRF protection)
- Secure flag in production (HTTPS only)
- UUID tokens (cryptographically random)

✅ **Route Protection**
- Session validation on every request
- Automatic logout on expiration
- Role-based access control (RBAC)
- Permission-based authorization

✅ **Data Security**
- Parameterized SQL queries (SQL injection prevention)
- Input validation on all forms
- HTTPS in production
- Secure session storage

---

## 📊 Session Lifecycle

```
LOGIN
  ↓
Session Created (UUID token)
  ├─ Set timer: 120 seconds
  ├─ Store: User ID, Username, Role
  └─ Status: Active
  ↓
USER ACTIVE
  ├─ Click/type/interact
  ├─ Timer resets to 120 seconds ✅
  └─ Session extended
  ↓
USER INACTIVE (120+ seconds)
  ├─ Timer expires
  ├─ Session destroyed ❌
  ├─ Frontend detects expiration
  └─ User redirected to login
  ↓
LOGOUT
  └─ Session destroyed immediately
```

---

## 🚀 5-Minute Setup

### 1. Initialize SessionManager

```python
# app/__init__.py
from app.auth.session_manager import SessionManager
app.session_manager = SessionManager(inactivity_timeout=120)
```

### 2. Protect Routes

```python
from app.auth.decorators_enhanced import session_check

@app.route('/protected')
@session_check
def protected_route():
    return "Protected content"
```

### 3. Add to Login

```python
session_token = app.session_manager.create_session(
    user_id=user.user_id,
    username=user.username,
    role=user.role
)
session['session_token'] = session_token
```

### 4. Add to Logout

```python
session_token = session.get('session_token')
app.session_manager.destroy_session(session_token)
session.clear()
```

### 5. Add Frontend Monitor

```html
<script>
setInterval(() => {
    fetch('/auth/session-status')
        .then(res => res.json())
        .then(data => {
            if (!data.valid) {
                alert('Session expired');
                window.location = '/auth/login';
            }
        });
}, 5000);
</script>
```

---

## 🎯 Common Use Cases

### Check if User is Logged In

```python
from app.auth.decorators_enhanced import is_authenticated

if is_authenticated():
    print("User is logged in")
else:
    print("User is not logged in")
```

### Get Current User

```python
from app.auth.decorators_enhanced import get_current_user

user = get_current_user()
print(f"Username: {user.username}")
print(f"Email: {user.email}")
print(f"Role: {user.role}")
```

### Check User Permissions

```python
from app.auth.decorators_enhanced import has_permission

if has_permission('delete_cvs'):
    # User can delete CVs
    pass
else:
    # Access denied
    pass
```

### Get Session Time Remaining

```python
session_token = session.get('session_token')
time_left = app.session_manager.get_time_until_expiry(session_token)
print(f"Session expires in {time_left} seconds")
```

### Extend Session Manually

```python
session_token = session.get('session_token')
app.session_manager.update_activity(session_token)
# Session timer reset to 120 seconds
```

### Logout User

```python
session_token = session.get('session_token')
app.session_manager.destroy_session(session_token)
session.clear()
redirect('/auth/login')
```

---

## 🔗 API Quick Reference

### Session Check (GET)

```bash
curl http://localhost:5000/auth/session-status
```

**Response:**
```json
{
  "valid": true,
  "user_id": 1,
  "username": "john_doe",
  "role": "analyst",
  "time_until_expiry": 95.5
}
```

### Extend Session (POST)

```bash
curl -X POST http://localhost:5000/auth/extend-session
```

**Response:**
```json
{
  "success": true,
  "time_until_expiry": 120
}
```

---

## 🧪 Testing Checklist

- [ ] User can register
- [ ] User can login
- [ ] Session created on login
- [ ] Session destroyed on logout
- [ ] Protected routes require login
- [ ] Session expires after 120 seconds
- [ ] Session extends on activity
- [ ] Frontend shows session countdown
- [ ] Warning appears at 30 seconds
- [ ] Auto-redirect on expiration
- [ ] Password change works
- [ ] Password strength validation works

---

## ⚙️ Configuration

### Session Timeout (seconds)
```python
session_manager = SessionManager(inactivity_timeout=120)  # 2 minutes
```

### Flask Settings
```python
app.config['SECRET_KEY'] = 'your-secret-key'
app.config['SESSION_COOKIE_SECURE'] = True  # HTTPS only
app.config['SESSION_COOKIE_HTTPONLY'] = True  # No JS access
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'  # CSRF protection
```

---

## 🚨 Troubleshooting

### Session expires immediately
- Check `session.permanent = True` is set in login
- Verify `PERMANENT_SESSION_LIFETIME` is configured

### AJAX endpoints return 404
- Confirm blueprint is registered: `app.register_blueprint(auth_bp_enhanced)`
- Check URL is correct: `/auth/session-status`

### Session not validated
- Add `@session_check` decorator to route
- Check `@before_request` hook is running
- Verify session_token is in session

### Password verification fails
- Ensure password hash format is correct (128 characters)
- Check salt is extracted correctly
- Verify hash algorithm matches

---

## 📚 Documentation Files

1. **PRODUCTION_AUTH_GUIDE.md** - Complete feature documentation
2. **DEVELOPER_INTEGRATION_GUIDE.md** - Integration instructions
3. **SESSION_QUICK_REFERENCE.md** - This file
4. **Code comments** - In-line explanations

---

## 💻 Code Snippets Library

### Protect a Route

```python
@app.route('/admin')
@admin_required  # Only admins
def admin():
    return "Admin panel"

@app.route('/dashboard')
@login_required  # Only logged-in users
def dashboard():
    return "Dashboard"

@app.route('/upload')
@permission_required('upload_cvs')  # Only users with permission
def upload():
    return "Upload CV"
```

### Get Session Info

```python
# Get from Flask session
user_id = session.get('user_id')
username = session.get('username')
role = session.get('role')

# Get from SessionManager
session_token = session.get('session_token')
is_valid, session_data, error = app.session_manager.validate_session(session_token)

if is_valid:
    print(f"Session created: {session_data['created_at']}")
    print(f"Session expires: {session_data['expires_at']}")
```

### Manual Session Validation

```python
session_token = session.get('session_token')

if session_token:
    is_valid, session_data, error_msg = app.session_manager.validate_session(session_token)
    
    if is_valid:
        print("Session is valid")
    else:
        print(f"Session invalid: {error_msg}")
        session.clear()
else:
    print("No session token found")
```

---

## 🔄 Session Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    USER JOURNEY                              │
└─────────────────────────────────────────────────────────────┘

[User visits /login]
         ↓
[User enters username + password]
         ↓
[POST /auth/login]
         ↓
┌────────────────────────────────────────┐
│ Verify username/password               │
│ Hash matches? → Yes/No                 │
└────────────────────────────────────────┘
         ↓ (Valid)
┌────────────────────────────────────────┐
│ Create Session                         │
│ • Generate UUID token                  │
│ • Set timer = 120 seconds              │
│ • Store user info                      │
│ • Save session                         │
└────────────────────────────────────────┘
         ↓
[Redirect to /dashboard]
         ↓
[User on protected page]
         ↓
[Browser: GET /auth/session-status]  (every 5 sec)
         ↓
[Server: Check session validity]
         ↓
┌────────────────────────────────────────┐
│ Session valid?                         │
│ • Check expiration time                │
│ • Return time_until_expiry             │
└────────────────────────────────────────┘
         ↓ (Valid)
[Update UI: Show countdown]
         ↓
         ├─→ User inactive 120+ seconds
         │       ↓
         │   [Session expires]
         │       ↓
         │   [Browser detects expiration]
         │       ↓
         │   [Redirect to /login]
         │
         └─→ User clicks / types
                 ↓
             [POST /auth/extend-session]
                 ↓
             [Update activity timestamp]
                 ↓
             [Timer reset to 120 seconds]
```

---

## 📞 Support

**Files to Review:**
- `app/auth/session_manager.py` - Core session logic
- `app/auth/routes_enhanced.py` - API endpoints
- `app/auth/decorators_enhanced.py` - Route protection
- `app/templates/auth/profile_enhanced.html` - Frontend monitoring

**Questions?** Check inline code comments for detailed explanations.

---

**Version:** 1.0.0  
**Last Updated:** January 16, 2026  
**Status:** ✅ Production Ready

# 🔧 Developer Integration Guide - Session Management System

## Quick Start: Integration Steps

### Step 1: Update app/__init__.py

Import and initialize the SessionManager:

```python
# app/__init__.py
import os
from flask import Flask
from app.auth.session_manager import SessionManager

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key-change-in-production')

# Initialize session manager (120-second inactivity timeout)
app.session_manager = SessionManager(inactivity_timeout=120)

# Register authentication blueprints
from app.auth.routes import auth_bp
from app.auth.routes_enhanced import auth_bp_enhanced

app.register_blueprint(auth_bp)
app.register_blueprint(auth_bp_enhanced)

# More blueprints...
from app.routes import main_bp
app.register_blueprint(main_bp)
```

### Step 2: Update Login Route

Replace the old login in `routes.py` with the enhanced version:

```python
# Use app.session_manager in any route
@auth_bp_enhanced.route('/auth/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Authenticate user
        user = user_db.authenticate_user(username, password)
        if user:
            # Create session with SessionManager
            session_token = app.session_manager.create_session(
                user_id=user.user_id,
                username=user.username,
                role=user.role
            )
            
            # Store session token in Flask session
            session['user_id'] = user.user_id
            session['username'] = user.username
            session['role'] = user.role
            session['session_token'] = session_token
            session.permanent = True
            
            flash(f'Welcome, {user.username}!', 'success')
            return redirect(url_for('main.dashboard'))
        else:
            flash('Invalid username or password', 'danger')
    
    return render_template('auth/login.html')
```

### Step 3: Update Logout Route

```python
@auth_bp_enhanced.route('/auth/logout')
def logout():
    # Get session token
    session_token = session.get('session_token')
    
    # Destroy session in SessionManager
    if session_token:
        app.session_manager.destroy_session(session_token)
    
    # Clear Flask session
    session.clear()
    
    flash('Logged out successfully', 'info')
    return redirect(url_for('auth.login'))
```

### Step 4: Protect Routes with @session_check

```python
from app.auth.decorators_enhanced import session_check, login_required

@app.route('/dashboard')
@login_required
@session_check  # Add this to validate session timeout
def dashboard():
    user = get_current_user()
    return render_template('dashboard.html', user=user)

@app.route('/profile')
@session_check  # Validates session, auto-logs out if expired
def profile():
    user = get_current_user()
    session_info = app.session_manager.get_session_info(
        session.get('session_token')
    )
    return render_template('auth/profile_enhanced.html', 
                          user=user, 
                          session_info=session_info)
```

### Step 5: Add Session Validation Middleware

```python
# app/__init__.py or before_request handler
@app.before_request
def validate_session():
    """Validate session before each request"""
    # Skip for public routes
    public_routes = ['auth.login', 'auth.register', 'static']
    if request.endpoint in public_routes:
        return
    
    # Check session token
    if 'session_token' in session:
        session_token = session['session_token']
        is_valid, session_data, error_msg = app.session_manager.validate_session(
            session_token
        )
        
        if not is_valid:
            # Session expired
            session.clear()
            flash(error_msg, 'warning')
            return redirect(url_for('auth.login'))
        
        # Update user info from session data
        session['user_id'] = session_data.get('user_id')
        session['username'] = session_data.get('username')
        session['role'] = session_data.get('role')
```

### Step 6: Use Enhanced Login Template

Create `templates/auth/login.html`:

```html
{% extends "base.html" %}

{% block title %}Login{% endblock %}

{% block content %}
<div class="login-container">
    <div class="login-card">
        <h2>CV Parsing System - Login</h2>
        
        <form method="POST" action="{{ url_for('auth.login') }}">
            <div class="form-group">
                <label for="username">Username</label>
                <input 
                    type="text" 
                    id="username" 
                    name="username" 
                    required
                    autofocus
                >
            </div>
            
            <div class="form-group">
                <label for="password">Password</label>
                <input 
                    type="password" 
                    id="password" 
                    name="password" 
                    required
                >
            </div>
            
            <button type="submit" class="btn btn-primary">Login</button>
        </form>
        
        <p class="signup-link">
            Don't have an account? 
            <a href="{{ url_for('auth.register') }}">Sign up here</a>
        </p>
    </div>
</div>
{% endblock %}
```

### Step 7: Configure Session Settings

```python
# app/config.py
import os
from datetime import timedelta

class Config:
    # Flask Session
    SESSION_TYPE = 'filesystem'
    PERMANENT_SESSION_LIFETIME = timedelta(hours=1)
    SESSION_COOKIE_SECURE = False  # True in production with HTTPS
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Session Manager
    SESSION_INACTIVITY_TIMEOUT = 120  # 2 minutes
    SESSION_FILE_PATH = os.path.join(os.getcwd(), 'sessions')
    
    # Database
    DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///cvparsing.db')
    
    # Security
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-key')
    PASSWORD_HASH_ITERATIONS = 100000
```

---

## Integration Points

### 1. Accessing Current User

```python
from app.auth.decorators_enhanced import get_current_user

@app.route('/api/user')
@login_required
def get_user():
    user = get_current_user()
    return {
        'user_id': user.user_id,
        'username': user.username,
        'email': user.email,
        'role': user.role
    }
```

### 2. Checking Permissions

```python
from app.auth.decorators_enhanced import has_permission

@app.route('/delete-cv/<cv_id>')
@login_required
def delete_cv(cv_id):
    if not has_permission('delete_cvs'):
        return "Access Denied", 403
    
    # Delete CV logic
    return "CV deleted"
```

### 3. Extending User Sessions Manually

```python
# Extend session for active user
@app.route('/api/extend-session', methods=['POST'])
@login_required
def extend_session():
    session_token = session.get('session_token')
    if session_token:
        app.session_manager.update_activity(session_token)
        time_left = app.session_manager.get_time_until_expiry(session_token)
        return {'success': True, 'time_until_expiry': time_left}
    return {'success': False}, 401
```

### 4. Admin: View Active Sessions

```python
@app.route('/admin/sessions')
@admin_required
def view_sessions():
    sessions = app.session_manager.get_active_sessions_count()
    return render_template('admin/sessions.html', sessions_count=sessions)
```

### 5. Revoking User Sessions

```python
@app.route('/admin/users/<user_id>/revoke-sessions', methods=['POST'])
@admin_required
def revoke_user_sessions(user_id):
    # Revoke all sessions for this user
    app.session_manager.revoke_user_sessions(user_id)
    flash(f'Revoked all sessions for user {user_id}', 'info')
    return redirect(url_for('admin.users'))
```

---

## Frontend Integration

### Include Session Monitor Script

```html
<!-- base.html -->
<script>
// Session status check interval (5 seconds)
let sessionCheckInterval = setInterval(() => {
    fetch('/auth/session-status')
        .then(res => res.json())
        .then(data => {
            if (!data.valid) {
                // Session expired
                clearInterval(sessionCheckInterval);
                alert('Your session has expired. Please login again.');
                window.location.href = '/auth/login';
            } else {
                updateSessionDisplay(data);
            }
        })
        .catch(err => console.error('Session check failed:', err));
}, 5000);

function updateSessionDisplay(data) {
    const elem = document.getElementById('session-time-left');
    if (elem) {
        elem.textContent = Math.round(data.time_until_expiry);
    }
}

// Extend session on activity
document.addEventListener('click', () => {
    fetch('/auth/extend-session', { method: 'POST' });
});
</script>
```

### Display Session Info in Header

```html
<!-- templates/base.html -->
<div class="navbar">
    <div class="nav-user-info">
        <span>{{ current_user.username }}</span>
        {% if session.session_token %}
            <span class="session-time">
                Session expires in: <span id="session-time-left">--</span>s
            </span>
        {% endif %}
        <a href="{{ url_for('auth.logout') }}">Logout</a>
    </div>
</div>
```

---

## AJAX Endpoints Reference

### GET /auth/session-status

**Purpose:** Check if session is valid and get time remaining

**Request:**
```javascript
fetch('/auth/session-status')
    .then(res => res.json())
    .then(data => console.log(data));
```

**Response (Valid Session):**
```json
{
    "valid": true,
    "user_id": 1,
    "username": "john_doe",
    "role": "analyst",
    "time_until_expiry": 95.5,
    "expires_at": 1234567890.5,
    "created_at": 1234567895.5
}
```

**Response (Expired Session):**
```json
{
    "valid": false,
    "error": "Session expired due to inactivity"
}
```

### POST /auth/extend-session

**Purpose:** Extend session by updating last activity timestamp

**Request:**
```javascript
fetch('/auth/extend-session', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json'
    }
})
    .then(res => res.json())
    .then(data => console.log(data));
```

**Response:**
```json
{
    "success": true,
    "time_until_expiry": 120,
    "message": "Session extended"
}
```

---

## Session Data Structure

### Session Storage Format

```python
# What's stored in SessionManager
{
    'token': 'a1b2c3d4-e5f6-7890-abcd-ef1234567890',
    'user_id': 1,
    'username': 'john_doe',
    'role': 'analyst',
    'created_at': 1705438560.123,
    'last_activity': 1705438615.456,
    'expires_at': 1705438735.456,  # created_at + 120 seconds
    'is_active': True
}

# What's stored in Flask session
session['user_id'] = 1
session['username'] = 'john_doe'
session['role'] = 'analyst'
session['session_token'] = 'a1b2c3d4-e5f6-7890-abcd-ef1234567890'
```

### Accessing Session Data

```python
from flask import session
from app.auth.decorators_enhanced import get_current_user

# Get user ID
user_id = session.get('user_id')

# Get session token
session_token = session.get('session_token')

# Get session data from manager
is_valid, session_data, error = app.session_manager.validate_session(session_token)
if is_valid:
    print(f"User: {session_data['username']}")
    print(f"Role: {session_data['role']}")
    print(f"Created: {session_data['created_at']}")
    print(f"Expires: {session_data['expires_at']}")

# Get current user object
user = get_current_user()
print(f"User email: {user.email}")
```

---

## Error Handling

### Session Validation Errors

```python
from app.auth.decorators_enhanced import session_check

@app.route('/protected')
@session_check
def protected():
    # If session invalid or expired:
    # 1. @session_check catches the error
    # 2. Clears session
    # 3. Shows flash message
    # 4. Redirects to login
    pass
```

### Custom Error Handling

```python
@app.errorhandler(401)
def unauthorized(error):
    flash('You must be logged in to access this page', 'warning')
    return redirect(url_for('auth.login')), 401

@app.errorhandler(403)
def forbidden(error):
    flash('You do not have permission to access this page', 'danger')
    return redirect(url_for('main.dashboard')), 403
```

---

## Logging & Monitoring

### Log Authentication Events

```python
import logging

logger = logging.getLogger(__name__)

@app.route('/auth/login', methods=['POST'])
def login():
    username = request.form.get('username')
    
    user = user_db.authenticate_user(username, password)
    if user:
        logger.info(f'User {username} logged in successfully')
        # Create session...
    else:
        logger.warning(f'Failed login attempt for user {username}')
        flash('Invalid credentials', 'danger')
    
    return render_template('auth/login.html')
```

### Log Session Events

```python
logger.info(f'Session created for user {user_id} with token {session_token[:8]}...')
logger.info(f'Session validated for user {user_id}')
logger.warning(f'Session expired for user {user_id} (inactivity)')
logger.info(f'Session destroyed for user {user_id} (logout)')
logger.error(f'Failed to validate session: {error_msg}')
```

---

## Production Deployment

### Environment Variables

```bash
# .env
SECRET_KEY=your-secret-key-here
FLASK_ENV=production
FLASK_DEBUG=False
DATABASE_URL=postgresql://user:pass@localhost/cvparsing
SESSION_INACTIVITY_TIMEOUT=120
```

### Security Checklist

- [ ] Set `SESSION_COOKIE_SECURE=True` (HTTPS only)
- [ ] Set `SESSION_COOKIE_HTTPONLY=True` (no JavaScript access)
- [ ] Use HTTPS/TLS for all connections
- [ ] Implement CSRF protection
- [ ] Set up rate limiting on login
- [ ] Enable logging and monitoring
- [ ] Use Redis for session storage
- [ ] Set up automated backups
- [ ] Configure firewall rules
- [ ] Monitor for suspicious activity

### Performance Tips

- Use Redis for faster session lookups
- Cache user permissions
- Implement database connection pooling
- Monitor session cleanup task
- Use CDN for static files
- Enable gzip compression
- Set up monitoring/alerting

---

## Troubleshooting

### Session Not Persisting Across Page Refresh

**Problem:** User is logged out after page refresh

**Solution:**
1. Check `session.permanent = True` is set
2. Verify session storage is configured
3. Check browser cookies are enabled
4. Review `PERMANENT_SESSION_LIFETIME`

```python
# Make sure to set:
session.permanent = True
app.permanent_session_lifetime = timedelta(hours=1)
```

### Session Timing Out Too Quickly

**Problem:** User is logged out after 2 minutes

**Solution:**
This is expected behavior! Session manager has 120-second timeout.

To extend timeout:
```python
# app/__init__.py
app.session_manager = SessionManager(inactivity_timeout=300)  # 5 minutes
```

### AJAX Endpoints Not Working

**Problem:** `/auth/session-status` returns 404

**Solution:**
1. Check blueprint is registered: `app.register_blueprint(auth_bp_enhanced)`
2. Check URL prefix in blueprint
3. Verify endpoint is in `routes_enhanced.py`

```python
# Check blueprint registration
@app.route('/debug')
def debug():
    for rule in app.url_map.iter_rules():
        if 'session' in rule.rule:
            print(rule)
```

### Password Hash Format Mismatch

**Problem:** Password verification fails

**Solution:**
Password hash format is: `salt_hex(64) + hash_hex(64)` = 128 characters

```python
# Verify format
stored_hash = user.password_hash  # 128 characters
salt_hex = stored_hash[:64]
pwd_hash_hex = stored_hash[64:]
```

---

## API Reference

### SessionManager Methods

```python
# Create session
token = session_manager.create_session(user_id, username, role)

# Validate session
is_valid, session_data, error_msg = session_manager.validate_session(token)

# Update activity
session_manager.update_activity(token)

# Get time until expiry
seconds_left = session_manager.get_time_until_expiry(token)

# Get session info
session_data = session_manager.get_session_info(token)

# Destroy session
session_manager.destroy_session(token)

# Get active count
count = session_manager.get_active_sessions_count()

# Get user sessions
sessions = session_manager.get_user_sessions(user_id)

# Revoke user sessions
session_manager.revoke_user_sessions(user_id)

# Cleanup expired
session_manager.cleanup_expired_sessions()
```

### Decorator Reference

```python
# Require login
@login_required
def route(): pass

# Require active session
@session_required
def route(): pass

# Require admin
@admin_required
def route(): pass

# Require role
@role_required('admin', 'analyst')
def route(): pass

# Require permission
@permission_required('upload_cvs', 'delete_cvs')
def route(): pass
```

---

## Code Examples

### Complete Login Flow

```python
@app.route('/auth/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Authenticate
        user = user_db.authenticate_user(username, password)
        
        if user and user.is_active:
            # Create session
            session_token = app.session_manager.create_session(
                user_id=user.user_id,
                username=user.username,
                role=user.role
            )
            
            # Store in Flask session
            session['user_id'] = user.user_id
            session['username'] = user.username
            session['role'] = user.role
            session['session_token'] = session_token
            session.permanent = True
            
            # Log event
            logger.info(f'User {username} logged in')
            
            # Redirect
            flash('Login successful!', 'success')
            return redirect(url_for('main.dashboard'))
        else:
            logger.warning(f'Failed login: {username}')
            flash('Invalid credentials or inactive account', 'danger')
    
    return render_template('auth/login.html')
```

### Complete Protected Route

```python
@app.route('/dashboard')
@session_check  # Validates session timeout
def dashboard():
    """Protected route with session validation"""
    # Get current user
    user = get_current_user()
    
    # Get session info
    session_token = session.get('session_token')
    is_valid, session_data, _ = app.session_manager.validate_session(session_token)
    
    time_left = app.session_manager.get_time_until_expiry(session_token)
    
    return render_template('dashboard.html',
        user=user,
        session_data=session_data,
        time_until_expiry=time_left
    )
```

---

**Last Updated:** January 16, 2026  
**Status:** ✅ Ready for Production  
**Questions?** Check code comments or review PRODUCTION_AUTH_GUIDE.md

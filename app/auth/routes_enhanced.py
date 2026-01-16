"""
Enhanced Authentication Routes with Session Management
Handles login, registration, logout, and inactivity timeout
"""

from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify, make_response
from app.auth.user import UserDatabase, USER_ROLES
from app.auth.decorators import login_required, admin_required, get_current_user
from app.auth.session_manager import SessionManager
import logging
from functools import wraps
from datetime import datetime, timedelta

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')
logger = logging.getLogger(__name__)

user_db = UserDatabase()

# Initialize session manager with 120 seconds (2 minutes) inactivity timeout
session_manager = SessionManager(inactivity_timeout=120, session_dir='sessions')


def session_check(f):
    """
    Decorator to check and validate session before executing route
    Automatically logs out user if session expired
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        session_token = session.get('session_token')
        
        if session_token:
            # Validate session
            is_valid, session_data, error_msg = session_manager.validate_session(session_token)
            
            if not is_valid:
                # Session expired or invalid
                session.clear()
                flash(error_msg or "Session expired. Please log in again.", 'warning')
                return redirect(url_for('auth.login'))
        
        return f(*args, **kwargs)
    
    return decorated_function


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        errors = []
        
        if not username or len(username) < 3:
            errors.append('Username must be at least 3 characters long')
        
        if not email or '@' not in email:
            errors.append('Please provide a valid email address')
        
        if not password or len(password) < 8:
            errors.append('Password must be at least 8 characters long')
        
        if password != confirm_password:
            errors.append('Passwords do not match')
        
        # Check if user already exists
        if user_db.get_user_by_username(username):
            errors.append('Username already taken')
        
        if user_db.get_user_by_email(email):
            errors.append('Email already registered')
        
        if errors:
            for error in errors:
                flash(error, 'error')
            return redirect(url_for('auth.register'))
        
        try:
            user = user_db.create_user(username, email, password, role='viewer')
            logger.info(f"New user registered: {username}")
            flash('Account created successfully! Please log in.', 'success')
            return redirect(url_for('auth.login'))
        except Exception as e:
            logger.error(f"Registration error: {e}")
            flash('Registration failed. Please try again.', 'error')
            return redirect(url_for('auth.register'))
    
    return render_template('auth/register.html', roles=USER_ROLES)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """
    User login with session management
    
    Features:
    - Authenticate user with username/email and password
    - Create session with inactivity timeout (120 seconds)
    - Store session token in cookies
    - Redirect to next page if available
    """
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        if not username or not password:
            flash('Please enter both username and password', 'error')
            return redirect(url_for('auth.login'))
        
        try:
            # Authenticate user
            user = user_db.authenticate_user(username, password)
            
            if user:
                # User authenticated - create session
                session_token = session_manager.create_session(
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
                
                # Set session timeout in Flask config
                # Note: This is for Flask session, inactivity timeout is in SessionManager
                
                logger.info(f"User logged in: {username}")
                flash(f'Welcome back, {user.username}!', 'success')
                
                # Redirect to next page or dashboard
                next_page = request.args.get('next')
                if next_page:
                    return redirect(next_page)
                return redirect(url_for('index'))
            else:
                flash('Invalid username or password', 'error')
                logger.warning(f"Failed login attempt: {username}")
        
        except ValueError as e:
            # User account is inactive
            flash(str(e), 'error')
            logger.warning(f"Login attempt on inactive account: {username}")
        except Exception as e:
            logger.error(f"Login error: {e}")
            flash('Login failed. Please try again.', 'error')
        
        return redirect(url_for('auth.login'))
    
    return render_template('auth/login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    """
    User logout - destroys session and clears cookies
    
    Features:
    - Destroys server-side session
    - Clears Flask session
    - Clears cookies
    - Redirects to login with message
    """
    session_token = session.get('session_token')
    username = session.get('username', 'User')
    
    if session_token:
        # Destroy server-side session
        session_manager.destroy_session(session_token)
        logger.info(f"User logged out: {username}")
    
    # Clear Flask session
    session.clear()
    
    flash('You have been logged out successfully.', 'success')
    return redirect(url_for('auth.login'))


@auth_bp.route('/profile')
@login_required
@session_check
def profile():
    """User profile page with session information"""
    session_token = session.get('session_token')
    user = get_current_user()
    
    # Get session info
    session_info = session_manager.get_session_info(session_token) if session_token else None
    time_until_expiry = session_manager.get_time_until_expiry(session_token) if session_token else 0
    
    return render_template('auth/profile.html',
                         user=user,
                         session_info=session_info,
                         time_until_expiry=time_until_expiry)


@auth_bp.route('/change-password', methods=['GET', 'POST'])
@login_required
@session_check
def change_password():
    """Change user password"""
    user = get_current_user()
    
    if request.method == 'POST':
        old_password = request.form.get('old_password', '')
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validate
        errors = []
        
        if not old_password:
            errors.append('Current password is required')
        
        if not new_password or len(new_password) < 8:
            errors.append('New password must be at least 8 characters')
        
        if new_password != confirm_password:
            errors.append('New passwords do not match')
        
        if errors:
            for error in errors:
                flash(error, 'error')
            return redirect(url_for('auth.change_password'))
        
        # Verify old password
        if not user_db.authenticate_user(user.username, old_password):
            flash('Current password is incorrect', 'error')
            return redirect(url_for('auth.change_password'))
        
        try:
            # Update password (this would require a new method in UserDatabase)
            # For now, we'll need to delete and recreate
            from app.auth.user import User
            new_user = User(user.username, new_password, user.email, user.role)
            
            conn = __import__('sqlite3').connect(user_db.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE users SET password_hash = ? WHERE user_id = ?
            ''', (new_user.password_hash, user.user_id))
            conn.commit()
            conn.close()
            
            # Revoke other sessions for security
            session_token = session.get('session_token')
            revoked = session_manager.revoke_user_sessions(user.user_id, except_token=session_token)
            
            logger.info(f"Password changed for user: {user.username}, revoked {revoked} other sessions")
            flash('Password changed successfully. Other sessions have been revoked.', 'success')
            return redirect(url_for('auth.profile'))
        
        except Exception as e:
            logger.error(f"Password change error: {e}")
            flash('Failed to change password. Please try again.', 'error')
    
    return render_template('auth/change_password.html', user=user)


@auth_bp.route('/users')
@admin_required
@session_check
def user_management():
    """Admin user management page"""
    users = user_db.get_all_users()
    return render_template('auth/users.html',
                         users=users,
                         roles=USER_ROLES)


@auth_bp.route('/users/<int:user_id>/role', methods=['POST'])
@admin_required
@session_check
def update_user_role(user_id):
    """Update user role (admin only)"""
    new_role = request.form.get('role')
    
    if new_role not in USER_ROLES:
        return jsonify({'success': False, 'message': 'Invalid role'}), 400
    
    try:
        user_db.update_user_role(user_id, new_role)
        logger.info(f"User {user_id} role updated to {new_role}")
        
        # Revoke all other sessions for this user (force logout)
        revoked = session_manager.revoke_user_sessions(user_id)
        
        return jsonify({
            'success': True,
            'message': f'Role updated to {new_role}',
            'sessions_revoked': revoked
        })
    except Exception as e:
        logger.error(f"Role update error: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500


@auth_bp.route('/users/<int:user_id>/deactivate', methods=['POST'])
@admin_required
@session_check
def deactivate_user(user_id):
    """Deactivate user (admin only)"""
    try:
        user_db.deactivate_user(user_id)
        
        # Revoke all sessions for this user
        revoked = session_manager.revoke_user_sessions(user_id)
        
        logger.info(f"User {user_id} deactivated, {revoked} sessions revoked")
        return jsonify({
            'success': True,
            'message': 'User deactivated',
            'sessions_revoked': revoked
        })
    except Exception as e:
        logger.error(f"Deactivation error: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500


@auth_bp.route('/users/<int:user_id>/activate', methods=['POST'])
@admin_required
@session_check
def activate_user(user_id):
    """Activate user (admin only)"""
    try:
        user_db.activate_user(user_id)
        logger.info(f"User {user_id} activated")
        return jsonify({'success': True, 'message': 'User activated'})
    except Exception as e:
        logger.error(f"Activation error: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500


@auth_bp.route('/session-status')
@login_required
def session_status():
    """
    Get current session status (for AJAX calls)
    
    Used by frontend to:
    - Check if session is still valid
    - Get time until expiration
    - Show warning before expiration
    """
    session_token = session.get('session_token')
    
    if not session_token:
        return jsonify({
            'valid': False,
            'message': 'No active session'
        })
    
    # Validate session
    is_valid, session_data, error_msg = session_manager.validate_session(session_token)
    
    if not is_valid:
        session.clear()
        return jsonify({
            'valid': False,
            'message': error_msg or 'Session expired'
        })
    
    # Get time until expiry
    time_until_expiry = session_manager.get_time_until_expiry(session_token)
    
    return jsonify({
        'valid': True,
        'user_id': session_data['user_id'],
        'username': session_data['username'],
        'role': session_data['role'],
        'last_activity': session_data['last_activity'],
        'expires_at': session_data['expires_at'],
        'time_until_expiry': time_until_expiry,
        'session_created': session_data['created_at'],
        'session_duration': time.time() - session_data['created_at']
    })


@auth_bp.route('/extend-session', methods=['POST'])
@login_required
def extend_session():
    """
    Extend current session by updating activity
    Called by frontend when user interacts
    """
    session_token = session.get('session_token')
    
    if not session_token:
        return jsonify({
            'success': False,
            'message': 'No active session'
        }), 401
    
    # Update activity
    updated = session_manager.update_activity(session_token)
    
    if not updated:
        session.clear()
        return jsonify({
            'success': False,
            'message': 'Session expired'
        }), 401
    
    # Get new expiry time
    time_until_expiry = session_manager.get_time_until_expiry(session_token)
    
    return jsonify({
        'success': True,
        'time_until_expiry': time_until_expiry,
        'message': 'Session extended'
    })


@auth_bp.route('/cleanup-sessions')
def cleanup_sessions():
    """Remove expired sessions (can be called periodically)"""
    if not request.remote_addr.startswith('127.'):
        return jsonify({'success': False, 'message': 'Only local access allowed'}), 403
    
    cleaned = session_manager.cleanup_expired_sessions()
    return jsonify({
        'success': True,
        'cleaned_count': cleaned,
        'active_sessions': session_manager.get_active_sessions_count()
    })


import time

"""
Enhanced Authentication Decorators with Session Timeout Support
Provides route protection with automatic session validation
"""

from functools import wraps
from flask import session, redirect, url_for, flash, abort, request
import logging

logger = logging.getLogger(__name__)


def session_required(f):
    """
    Decorator to require active session for a route
    Automatically validates session and checks for inactivity timeout
    
    Usage:
        @app.route('/dashboard')
        @session_required
        def dashboard():
            return "Dashboard content"
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        session_token = session.get('session_token')
        
        if not session_token:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login', next=request.url))
        
        # Import here to avoid circular imports
        from app.auth.session_manager import SessionManager
        session_manager = SessionManager(inactivity_timeout=120)
        
        # Validate session
        is_valid, session_data, error_msg = session_manager.validate_session(session_token)
        
        if not is_valid:
            session.clear()
            flash(error_msg or 'Session expired. Please log in again.', 'warning')
            return redirect(url_for('auth.login', next=request.url))
        
        # Session is valid - execute route
        return f(*args, **kwargs)
    
    return decorated_function


def login_required(f):
    """
    Decorator to require login for a route
    Checks if user_id exists in session
    
    Usage:
        @app.route('/profile')
        @login_required
        def profile():
            return "User profile"
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login', next=request.url))
        
        return f(*args, **kwargs)
    
    return decorated_function


def role_required(*allowed_roles):
    """
    Decorator to require specific role(s) for a route
    
    Usage:
        @app.route('/admin')
        @role_required('admin')
        def admin_panel():
            return "Admin only"
        
        @app.route('/analytics')
        @role_required('admin', 'analyst')
        def analytics():
            return "Admin or analyst"
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash('Please log in to access this resource.', 'warning')
                return redirect(url_for('auth.login', next=request.url))
            
            user_role = session.get('role')
            
            if user_role not in allowed_roles:
                logger.warning(f"Access denied for user {session.get('username')} - insufficient role")
                flash('You do not have permission to access this resource.', 'error')
                abort(403)
            
            return f(*args, **kwargs)
        
        return decorated_function
    
    return decorator


def permission_required(*permissions):
    """
    Decorator to require specific permission(s) for a route
    
    Usage:
        @app.route('/delete-cv')
        @permission_required('delete_cvs')
        def delete_cv():
            return "Delete CV"
        
        @app.route('/manage')
        @permission_required('manage_users', 'view_stats')
        def manage():
            return "Management"
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash('Please log in to access this resource.', 'warning')
                return redirect(url_for('auth.login', next=request.url))
            
            # Import here to avoid circular imports
            from app.auth.user import UserDatabase
            user_db = UserDatabase()
            
            user = user_db.get_user_by_id(session.get('user_id'))
            
            if not user:
                session.clear()
                flash('User not found. Please log in again.', 'error')
                return redirect(url_for('auth.login'))
            
            # Check if user has required permissions
            has_permission = all(user.has_permission(perm) for perm in permissions)
            
            if not has_permission:
                logger.warning(f"Permission denied for user {user.username} - missing permissions: {permissions}")
                flash('You do not have permission to access this resource.', 'error')
                abort(403)
            
            return f(*args, **kwargs)
        
        return decorated_function
    
    return decorator


def admin_required(f):
    """
    Decorator to require admin role for a route
    Shortcut for @role_required('admin')
    
    Usage:
        @app.route('/admin/dashboard')
        @admin_required
        def admin_dashboard():
            return "Admin dashboard"
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this resource.', 'warning')
            return redirect(url_for('auth.login', next=request.url))
        
        user_role = session.get('role')
        
        if user_role != 'admin':
            logger.warning(f"Admin access denied for user {session.get('username')}")
            flash('You do not have permission to access this resource.', 'error')
            abort(403)
        
        return f(*args, **kwargs)
    
    return decorated_function


def get_current_user():
    """
    Get the current logged-in user object
    
    Returns:
        User object or None if not logged in
        
    Usage:
        @app.route('/dashboard')
        @login_required
        def dashboard():
            user = get_current_user()
            return f"Welcome {user.username}"
    """
    user_id = session.get('user_id')
    
    if not user_id:
        return None
    
    from app.auth.user import UserDatabase
    user_db = UserDatabase()
    return user_db.get_user_by_id(user_id)


def is_authenticated():
    """
    Check if current request is from authenticated user
    
    Returns:
        Boolean
        
    Usage:
        if is_authenticated():
            # User is logged in
            user = get_current_user()
    """
    return 'user_id' in session


def is_admin():
    """
    Check if current user is admin
    
    Returns:
        Boolean
        
    Usage:
        if is_admin():
            # Show admin menu
    """
    return session.get('role') == 'admin'


def has_permission(permission):
    """
    Check if current user has specific permission
    
    Args:
        permission: Permission name to check
        
    Returns:
        Boolean
        
    Usage:
        if has_permission('delete_cvs'):
            # Show delete button
    """
    user = get_current_user()
    
    if not user:
        return False
    
    return user.has_permission(permission)


def get_session_info():
    """
    Get information about current session
    
    Returns:
        Dictionary with session info or None
        
    Usage:
        session_info = get_session_info()
        if session_info:
            print(f"Session expires in {session_info['time_until_expiry']} seconds")
    """
    session_token = session.get('session_token')
    
    if not session_token:
        return None
    
    from app.auth.session_manager import SessionManager
    session_manager = SessionManager(inactivity_timeout=120)
    
    return session_manager.get_session_info(session_token)

"""
Authentication Decorators and Middleware
Handles login requirements and role-based access control
"""

from functools import wraps
from flask import session, redirect, url_for, flash, abort, request
import logging

logger = logging.getLogger(__name__)


def login_required(f):
    """Decorator to require login for a route"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function


def role_required(*allowed_roles):
    """Decorator to require specific role(s) for a route"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash('Please log in to access this resource.', 'warning')
                return redirect(url_for('auth.login'))
            
            # Get user from session
            from app.auth.user import UserDatabase
            user_db = UserDatabase()
            user = user_db.get_user_by_id(session['user_id'])
            
            if not user:
                session.clear()
                flash('User not found. Please log in again.', 'error')
                return redirect(url_for('auth.login'))
            
            if user.role not in allowed_roles:
                logger.warning(f"User {user.username} attempted unauthorized access to {f.__name__}")
                flash('You do not have permission to access this resource.', 'error')
                abort(403)
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def permission_required(*permissions):
    """Decorator to require specific permission(s) for a route"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash('Please log in to access this resource.', 'warning')
                return redirect(url_for('auth.login'))
            
            # Get user from session
            from app.auth.user import UserDatabase
            user_db = UserDatabase()
            user = user_db.get_user_by_id(session['user_id'])
            
            if not user:
                session.clear()
                flash('User not found. Please log in again.', 'error')
                return redirect(url_for('auth.login'))
            
            # Check if user has at least one required permission
            has_permission = any(user.has_permission(perm) for perm in permissions)
            
            if not has_permission:
                logger.warning(f"User {user.username} attempted action without required permissions")
                flash('You do not have permission to perform this action.', 'error')
                abort(403)
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def admin_required(f):
    """Decorator to require admin role"""
    return role_required('admin')(f)


def get_current_user():
    """Get current user from session"""
    if 'user_id' not in session:
        return None
    
    from app.auth.user import UserDatabase
    user_db = UserDatabase()
    user = user_db.get_user_by_id(session['user_id'])
    
    return user


def is_admin():
    """Check if current user is admin"""
    user = get_current_user()
    return user and user.role == 'admin'


def is_authenticated():
    """Check if user is authenticated"""
    return 'user_id' in session

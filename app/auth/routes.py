"""
Authentication Blueprint
Handles login, registration, logout, and user management
"""

from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from app.auth.user import UserDatabase, USER_ROLES
from app.auth.decorators import login_required, admin_required, get_current_user
import logging

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')
logger = logging.getLogger(__name__)

user_db = UserDatabase()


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
        
        if errors:
            for error in errors:
                flash(error, 'error')
            return redirect(url_for('auth.register'))
        
        try:
            user = user_db.create_user(username, email, password, role='viewer')
            logger.info(f"New user registered: {username}")
            flash('Account created successfully! Please log in.', 'success')
            return redirect(url_for('auth.login'))
        except ValueError as e:
            flash(str(e), 'error')
            logger.error(f"Registration error: {str(e)}")
            return redirect(url_for('auth.register'))
    
    return render_template('auth/register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        if not username or not password:
            flash('Please provide both username and password', 'error')
            return redirect(url_for('auth.login'))
        
        try:
            user = user_db.authenticate_user(username, password)
            
            if user:
                session['user_id'] = user.user_id
                session['username'] = user.username
                session['role'] = user.role
                session.permanent = True
                
                logger.info(f"User logged in: {username}")
                flash(f'Welcome back, {username}!', 'success')
                
                next_page = request.args.get('next')
                if next_page and next_page.startswith('/'):
                    return redirect(next_page)
                return redirect(url_for('index'))
            else:
                logger.warning(f"Failed login attempt for user: {username}")
                flash('Invalid username or password', 'error')
                return redirect(url_for('auth.login'))
        
        except ValueError as e:
            logger.warning(f"Login error for {username}: {str(e)}")
            flash(str(e), 'error')
            return redirect(url_for('auth.login'))
    
    return render_template('auth/login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    """User logout"""
    username = session.get('username', 'User')
    session.clear()
    logger.info(f"User logged out: {username}")
    flash('You have been logged out successfully.', 'success')
    return redirect(url_for('auth.login'))


@auth_bp.route('/profile')
@login_required
def profile():
    """User profile page"""
    user = get_current_user()
    return render_template('auth/profile.html', user=user)


@auth_bp.route('/change-password', methods=['POST'])
@login_required
def change_password():
    """Change password"""
    user = get_current_user()
    old_password = request.form.get('old_password', '')
    new_password = request.form.get('new_password', '')
    confirm_password = request.form.get('confirm_password', '')
    
    # Validate old password
    auth_user = user_db.authenticate_user(user.username, old_password)
    if not auth_user:
        flash('Current password is incorrect', 'error')
        return redirect(url_for('auth.profile'))
    
    # Validate new password
    if len(new_password) < 8:
        flash('New password must be at least 8 characters long', 'error')
        return redirect(url_for('auth.profile'))
    
    if new_password != confirm_password:
        flash('New passwords do not match', 'error')
        return redirect(url_for('auth.profile'))
    
    # Update password
    try:
        from app.auth.user import User
        new_hash = User._hash_password(new_password)
        
        conn = __import__('sqlite3').connect('cvs.db')
        cursor = conn.cursor()
        cursor.execute('UPDATE users SET password_hash = ? WHERE user_id = ?', 
                      (new_hash, user.user_id))
        conn.commit()
        conn.close()
        
        logger.info(f"Password changed for user: {user.username}")
        flash('Password changed successfully', 'success')
    except Exception as e:
        logger.error(f"Error changing password: {str(e)}")
        flash('Error changing password', 'error')
    
    return redirect(url_for('auth.profile'))


@auth_bp.route('/users', methods=['GET'])
@admin_required
def users_list():
    """List all users (admin only)"""
    users = user_db.get_all_users()
    return render_template('auth/users.html', users=users, USER_ROLES=USER_ROLES)


@auth_bp.route('/users/<int:user_id>/role', methods=['POST'])
@admin_required
def update_user_role(user_id):
    """Update user role (admin only)"""
    data = request.get_json()
    new_role = data.get('role')
    
    if new_role not in USER_ROLES:
        return jsonify({'error': 'Invalid role'}), 400
    
    try:
        user_db.update_user_role(user_id, new_role)
        logger.info(f"User role updated: {user_id} -> {new_role}")
        return jsonify({'success': True, 'message': 'Role updated successfully'})
    except Exception as e:
        logger.error(f"Error updating user role: {str(e)}")
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/users/<int:user_id>/deactivate', methods=['POST'])
@admin_required
def deactivate_user(user_id):
    """Deactivate user (admin only)"""
    try:
        user_db.deactivate_user(user_id)
        logger.info(f"User deactivated: {user_id}")
        return jsonify({'success': True, 'message': 'User deactivated'})
    except Exception as e:
        logger.error(f"Error deactivating user: {str(e)}")
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/users/<int:user_id>/activate', methods=['POST'])
@admin_required
def activate_user(user_id):
    """Activate user (admin only)"""
    try:
        user_db.activate_user(user_id)
        logger.info(f"User activated: {user_id}")
        return jsonify({'success': True, 'message': 'User activated'})
    except Exception as e:
        logger.error(f"Error activating user: {str(e)}")
        return jsonify({'error': str(e)}), 500

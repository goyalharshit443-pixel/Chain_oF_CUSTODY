"""
Professional Authentication and Authorization Module
"""

import logging
from functools import wraps
from flask import session, redirect, url_for, render_template
from database import DatabaseBackend

logger = logging.getLogger(__name__)


class RoleBasedAccessControl:
    """Role-based access control for the system"""
    
    ROLES = {
        'admin': {'permissions': ['all']},
        'forensic_staff': {'permissions': ['upload_evidence', 'view_chain', 'download_evidence']},
        'lawyer': {'permissions': ['view_chain', 'download_evidence', 'view_activity']},
        'viewer': {'permissions': ['view_chain']},
    }
    
    @staticmethod
    def has_permission(role: str, permission: str) -> bool:
        """Check if role has permission"""
        if role not in RoleBasedAccessControl.ROLES:
            return False
        
        role_perms = RoleBasedAccessControl.ROLES[role]['permissions']
        if 'all' in role_perms:
            return True
        return permission in role_perms


def login_required(f):
    """Decorator: require user to be logged in"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            logger.warning("Access denied: user not logged in")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    """Decorator: require admin role"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            logger.warning("Access denied: admin required but user not logged in")
            return redirect(url_for('login'))
        
        role = session.get('role')
        if role != 'admin':
            logger.warning(f"Access denied: admin required but user has {role} role")
            return render_template('unauthorized.html', role=role), 403
        return f(*args, **kwargs)
    return decorated_function


def permission_required(permission: str):
    """Decorator: require specific permission"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user' not in session:
                logger.warning(f"Access denied: {permission} required but user not logged in")
                return redirect(url_for('login'))
            
            role = session.get('role')
            if not RoleBasedAccessControl.has_permission(role, permission):
                logger.warning(f"Access denied: {permission} required but user {session.get('user')} lacks permission")
                return render_template('unauthorized.html', role=role), 403
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def authenticate_user(db: DatabaseBackend, username: str, password: str) -> bool:
    """Authenticate user with database"""
    try:
        user = db.verify_user(username, password)
        if user:
            logger.info(f"User authenticated: {username}")
            return user
        logger.warning(f"Authentication failed: {username}")
        return None
    except Exception as e:
        logger.error(f"Authentication error: {str(e)}")
        return None

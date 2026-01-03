"""
Custom decorators for session management and authentication
"""
from functools import wraps
from django.shortcuts import redirect


def login_required(allowed_types=None):
    """
    Decorator to check if user is logged in and optionally verify user type.
    
    Usage:
        @login_required()  # Allow any logged-in user
        @login_required(['user'])  # Allow only users
        @login_required(['staff', 'admin'])  # Allow staff and admin
    
    Args:
        allowed_types: List of allowed user types ['user', 'staff', 'admin']
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            # Check if user is logged in
            user_id = request.session.get('user_id')
            user_type = request.session.get('user_type')
            
            if not user_id or not user_type:
                # User not logged in, redirect to login page
                return redirect('/login/login/')
            
            # Check user type if specified
            if allowed_types and user_type not in allowed_types:
                # User type not allowed, redirect to appropriate home page
                if user_type == 'admin':
                    return redirect('/temp/admin_home/')
                elif user_type == 'staff':
                    return redirect('/temp/staff_home/')
                elif user_type == 'user':
                    return redirect('/temp/user_home/')
                else:
                    return redirect('/login/login/')
            
            # User is authenticated and authorized
            return view_func(request, *args, **kwargs)
        
        return wrapper
    return decorator


def admin_required(view_func):
    """
    Decorator to check if user is an admin.
    Shortcut for @login_required(['admin'])
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        user_id = request.session.get('user_id')
        user_type = request.session.get('user_type')
        
        if not user_id or user_type != 'admin':
            return redirect('/login/login/')
        
        return view_func(request, *args, **kwargs)
    
    return wrapper


def staff_required(view_func):
    """
    Decorator to check if user is staff.
    Shortcut for @login_required(['staff'])
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        user_id = request.session.get('user_id')
        user_type = request.session.get('user_type')
        
        if not user_id or user_type != 'staff':
            return redirect('/login/login/')
        
        return view_func(request, *args, **kwargs)
    
    return wrapper


def user_required(view_func):
    """
    Decorator to check if user is a regular user.
    Shortcut for @login_required(['user'])
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        user_id = request.session.get('user_id')
        user_type = request.session.get('user_type')
        
        if not user_id or user_type != 'user':
            return redirect('/login/login/')
        
        return view_func(request, *args, **kwargs)
    
    return wrapper


def guest_only(view_func):
    """
    Decorator for views that should only be accessible to guests (non-logged-in users).
    Redirects logged-in users to their respective home pages.
    
    Use for: login, register pages
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        user_id = request.session.get('user_id')
        user_type = request.session.get('user_type')
        
        if user_id and user_type:
            # User is logged in, redirect to their home page
            if user_type == 'admin':
                return redirect('/temp/admin_home/')
            elif user_type == 'staff':
                return redirect('/temp/staff_home/')
            elif user_type == 'user':
                return redirect('/temp/user_home/')
        
        # User is not logged in, allow access
        return view_func(request, *args, **kwargs)
    
    return wrapper

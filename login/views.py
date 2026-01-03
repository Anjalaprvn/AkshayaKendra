from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.decorators.cache import never_cache
from django.contrib.auth.hashers import check_password
from login.models import Login

@never_cache
def login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        # Fetch user by username
        obj = Login.objects.filter(username=username).first()
        if obj and (check_password(password, obj.password) or obj.password == password):
            tp = obj.type
            u_id = obj.u_id   # foreign key reference to actual user/staff/admin table

            # ✅ Store session data
            request.session['user_id'] = u_id
            request.session['user_type'] = tp
            
            # Set session expiry (optional: session expires when browser closes)
            # request.session.set_expiry(0)  # Session expires on browser close
            # request.session.set_expiry(3600)  # Session expires after 1 hour

            if tp == 'admin':
                return redirect('/temp/admin_home/')
            elif tp == 'staff':
                return redirect('/temp/staff_home/')
            elif tp == 'user':
                return redirect('/temp/user_home/')

        # Invalid login
        messages.error(request, 'Invalid username or password')
        return redirect('/login/login/')

    # If user is already logged in, show a message but still display the login page
    if request.session.get('user_id') and request.session.get('user_type'):
        messages.info(request, 'You are already logged in. Please logout first if you want to login with a different account.')
    
    return render(request, 'login/login.html')


@never_cache
def logout(request):
    """
    Logout view - clears all session data and redirects to main page
    """
    # Clear all session data
    request.session.flush()
    
    # Clear any cache
    response = redirect('/')
    response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'
    
    messages.success(request, 'You have been logged out successfully.')
    return response
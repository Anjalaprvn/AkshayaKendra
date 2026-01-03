from django.shortcuts import render, redirect
from django.contrib import messages
from login.models import Login
from user.models import User
from akshaya.decorators import user_required, guest_only, admin_required

@guest_only
def register_user(request):
    if request.method == 'POST':
        try:
            import re
            
            email = request.POST.get('email')
            mobile = request.POST.get('mobile')
            password = request.POST.get('password')
            
            # Validate email format
            email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(email_pattern, email):
                messages.error(request, "Please enter a valid email address.")
                return redirect('/user/register_user/')
            
            # Validate mobile number (10 digits starting with 6-9)
            mobile_pattern = r'^[6-9]\d{9}$'
            if not re.match(mobile_pattern, mobile):
                messages.error(request, "Please enter a valid 10-digit mobile number starting with 6-9.")
                return redirect('/user/register_user/')
            
            # Validate password length
            if len(password) < 8:
                messages.error(request, "Password must be at least 8 characters long.")
                return redirect('/user/register_user/')
            
            # Check if email already exists
            if User.objects.filter(email=email).exists():
                messages.error(request, "Email already registered. Please use another email or login.")
                return redirect('/user/register_user/')
            
            # Check if mobile already exists
            if User.objects.filter(mobile=mobile).exists():
                messages.error(request, "Mobile number already registered. Please use another number.")
                return redirect('/user/register_user/')

            obj = User()
            obj.firstname = request.POST.get('firstname')
            obj.lastname = request.POST.get('lastname')
            obj.gender = request.POST.get('gender')
            obj.dob = request.POST.get('dob')
            obj.email = email
            obj.mobile = mobile
            obj.house = request.POST.get('house')
            obj.place = request.POST.get('place')
            obj.district = request.POST.get('district')
            obj.pincode = request.POST.get('pincode')
            obj.password = password
            obj.save()

            ob = Login()
            ob.username = obj.email
            ob.password = obj.password
            ob.type = "user"
            ob.u_id = obj.user_id
            ob.save()

            # ✅ Success message - will show on login page
            messages.success(request, "Registration successful! Please login.")
            # Flush session to ensure clean state before redirecting to login
            request.session.flush()
            return redirect('/login/login/')

        except Exception as e:
            # ✅ Catch any unexpected error
            messages.error(request, f"Something went wrong: {str(e)}")
            return redirect('/user/register_user/')

    # GET request - render empty form (clear any messages that might be lingering)
    storage = messages.get_messages(request)
    storage.used = True  # Mark messages as used so they don't appear on GET requests
    return render(request, 'user/register.html')


@user_required
def user_profile(request):
    u_id=request.session.get("user_id")
    user = User.objects.get(user_id=u_id)  # ✅ correct
    return render(request, 'user/userprofile.html',{"user":user})

@user_required
def edit_profile(request):
    """Edit user profile"""
    user_id = request.session.get('user_id')
    
    user = User.objects.get(user_id=user_id)
    
    if request.method == 'POST':
        try:
            # Validate email format
            import re
            email = request.POST.get('email')
            email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(email_pattern, email):
                messages.error(request, "Please enter a valid email address.")
                return redirect('/user/edit_profile/')
            
            # Validate mobile number (10 digits)
            mobile = request.POST.get('mobile')
            mobile_pattern = r'^[6-9]\d{9}$'
            if not re.match(mobile_pattern, mobile):
                messages.error(request, "Please enter a valid 10-digit mobile number starting with 6-9.")
                return redirect('/user/edit_profile/')
            
            # Check if email is already used by another user
            if User.objects.filter(email=email).exclude(user_id=user_id).exists():
                messages.error(request, "This email is already registered to another user.")
                return redirect('/user/edit_profile/')
            
            # Update user information
            user.firstname = request.POST.get('firstname')
            user.lastname = request.POST.get('lastname')
            user.gender = request.POST.get('gender')
            user.dob = request.POST.get('dob')
            user.mobile = mobile
            user.email = email
            user.house = request.POST.get('house')
            user.place = request.POST.get('place')
            user.district = request.POST.get('district')
            user.pincode = request.POST.get('pincode')
            user.save()
            
            # Update login credentials if email changed
            login_obj = Login.objects.get(u_id=user_id)
            login_obj.username = user.email
            login_obj.save()
            
            # Redirect without success message
            return redirect('/user/user_profile/')
            
        except Exception as e:
            messages.error(request, f"Error updating profile: {str(e)}")
            return redirect('/user/edit_profile/')
    
    return render(request, 'user/edit_profile.html', {'user': user})

@admin_required
def view_user_profile(request, user_id):
    """View a specific user's profile by ID (for admin)"""
    try:
        user = User.objects.get(user_id=user_id)
        return render(request, 'user/userprofile.html', {"user": user})
    except User.DoesNotExist:
        from django.contrib import messages
        messages.error(request, "User not found.")
        return redirect('/temp/view_all_users/')


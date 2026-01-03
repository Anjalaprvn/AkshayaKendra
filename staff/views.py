from django.shortcuts import render, get_object_or_404, redirect
import datetime
from django.contrib.auth.hashers import make_password
from staff.models import Staff
from django.utils import timezone
from django.contrib import messages
from login.models import Login
from datetime import datetime
from django.db import transaction
from django.http import JsonResponse
from akshaya.decorators import admin_required, staff_required, login_required

@admin_required
def register_staff(request):
    if request.method == "POST":
        try:
            import re
            
            # Read form values
            firstname = request.POST.get("firstname")
            lastname = request.POST.get("lastname")
            gender = request.POST.get("gender")
            dob = request.POST.get("dob")  # "YYYY-MM-DD"
            phone = request.POST.get("phone")
            email = request.POST.get("email")
            qualification = request.POST.get("qualification")
            joining_date = request.POST.get("joining_date")  # "YYYY-MM-DD"
            username = request.POST.get("username")
            password = request.POST.get("password")
            
            # Clear any existing messages to prevent accumulation
            from django.contrib.messages import get_messages
            storage = get_messages(request)
            for message in storage:
                pass  # Consume messages to clear them
            
            # Validate username uniqueness
            if Login.objects.filter(username=username).exists():
                messages.error(request, "Username already exists. Please choose a different username.")
                return redirect('/staff/register_staff/')
            
            # Validate email format
            email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(email_pattern, email):
                messages.error(request, "Please enter a valid email address.")
                return redirect('/staff/register_staff/')
            
            # Validate phone number (10 digits)
            phone_pattern = r'^[6-9]\d{9}$'
            if not re.match(phone_pattern, phone):
                messages.error(request, "Please enter a valid 10-digit mobile number starting with 6-9.")
                return redirect('/staff/register_staff/')
            
            # Validate password (8-12 characters with requirements)
            if len(password) < 8 or len(password) > 12:
                messages.error(request, "Password must be 8-12 characters long.")
                return redirect('/staff/register_staff/')

            with transaction.atomic():
                # 1️⃣ Save into Staff table
                staff = Staff(
                    firstname=firstname,
                    lastname=lastname,
                    gender=gender,
                    dob=datetime.strptime(dob, "%Y-%m-%d").date() if dob else None,
                    email=email,
                    qualification=qualification,
                    joining_date=datetime.strptime(joining_date, "%Y-%m-%d").date() if joining_date else None,
                    mobile=phone,
                )
                staff.save()

                # 2️⃣ Save into Login table (use hashed password)
                login = Login(
                    username=username,
                    password=make_password(password),  # hash for security
                    type="staff",
                    u_id=staff.staff_id
                )
                login.save()

            messages.success(request, "✅ Staff Registered Successfully!")
            return redirect('/staff/view_staff/')

        except Exception as e:
            messages.error(request, f"❌ Error: {e}")
            return redirect('/staff/register_staff/')

    # Clear messages when loading the form to prevent displaying old messages
    from django.contrib.messages import get_messages
    storage = get_messages(request)
    for message in storage:
        pass  # Consume messages to clear them
        
    return render(request, "staff/add_staff.html")


@admin_required
def view_staff(request):
    obj = Staff.objects.all()
    return render(request, 'staff/staff_view.html', {"obj":obj})

@login_required(['admin', 'staff'])
def view_staff_detail(request, id):
    """View detailed information of a specific staff member"""
    try:
        staff = Staff.objects.get(staff_id=id)
        context = {'staff': staff}
        return render(request, 'staff/viewstaffprofile.html', context)
    except Staff.DoesNotExist:
        messages.error(request, "Staff member not found.")
        return redirect('/staff/view_staff/')

@staff_required
def staffProfile(request):
    s_id = request.session.get("user_id")  # ✅ Correct way

    try:
        staff = Staff.objects.get(staff_id=s_id)
    except Staff.DoesNotExist:
        return redirect('/login/login/')

    return render(request, 'staff/viewstaffprofile.html', {"staff": staff})


@admin_required
def editstaff_form(request,id):
    try:
        staff = Staff.objects.get(staff_id=id)
    except Staff.DoesNotExist:
        messages.error(request, "Staff member not found.")
        return redirect('/staff/view_staff/')  # replace with your staff list URL name

    if request.method == "POST":
        staff.firstname = request.POST.get('firstname')
        staff.lastname = request.POST.get('lastname')
        staff.gender = request.POST.get('gender')
        staff.dob = request.POST.get('dob')
        staff.mobile = request.POST.get('phone')
        staff.email = request.POST.get('email')
        staff.qualification = request.POST.get('qualification')
        staff.joining_date = request.POST.get('joining_date')

        staff.save()
        messages.success(request, "Staff details updated successfully!")
        return redirect('/staff/view_staff/')  # replace with your staff list URL name

    context = {
        'staff': staff
    }
    return render(request, 'staff/editstaff.html', context)


@admin_required
def delete_staff(request, id):
    try:
        staff = Staff.objects.get(staff_id=id)

        # Delete related login if exists
        Login.objects.filter(u_id=staff.staff_id, type="staff").delete()

        staff.delete()
        messages.success(request, "✅ Staff deleted successfully!")
    except Staff.DoesNotExist:
        messages.error(request, "❌ Staff not found.")

    return redirect('/staff/view_staff/')


@admin_required
def check_username(request):
    """AJAX endpoint to check if username already exists"""
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        exists = Login.objects.filter(username=username).exists()
        return JsonResponse({'exists': exists})
    return JsonResponse({'exists': False})

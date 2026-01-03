from django.shortcuts import render, redirect
from service.models import Service
from requested_service.models import RequestedService
from accepted_service.models import AcceptedService
from feedback.models import Feedback
from login.models import Login
from staff.models import Staff
from user.models import User
from akshaya.decorators import admin_required, staff_required, user_required, login_required


def mainpage(request):
    return render(request,'temp/mainpage.html')

@admin_required
def admin_home(request):
    # Get statistics for dashboard
    total_applications = RequestedService.objects.count()
    pending_applications = RequestedService.objects.filter(status="pending").count()
    processing_applications = RequestedService.objects.filter(status="processing").count()
    completed_applications = RequestedService.objects.filter(status="completed").count()
    rejected_applications = RequestedService.objects.filter(status="rejected").count()
    
    # Count only users with type='user' in login table
    total_users = Login.objects.filter(type="user").count()
    
    # Calculate total revenue from payments
    from payment.models import Payment
    from django.db.models import Sum
    
    # Sum all service fees from paid applications
    total_revenue = 0
    paid_applications = RequestedService.objects.filter(payment_status="paid")
    for app in paid_applications:
        if app.service:
            total_revenue += app.service.total_fee
    
    context = {
        'total_applications': total_applications,
        'pending_applications': pending_applications,
        'processing_applications': processing_applications,
        'completed_applications': completed_applications,
        'rejected_applications': rejected_applications,
        'total_users': total_users,
        'total_revenue': total_revenue,
    }
    return render(request, 'temp/admin_home.html', context)

@staff_required
def staff_home(request):
    s_id=request.session.get('user_id')
    staff=Staff.objects.get(staff_id=s_id)
    req=RequestedService.objects.filter(status="pending",payment_status="paid")
    accepted=AcceptedService.objects.filter(staff_id=staff,application__status="processing")
    completed=AcceptedService.objects.filter(staff_id=staff,application__status="completed")
    rejected=RequestedService.objects.filter(status="rejected")
    accepted_count=accepted.count()
    req_count=req.count()
    completed_count=completed.count()
    rejected_count=rejected.count()
    context={
        "req_count":req_count,
        "accepted_count":accepted_count,
        "completed":completed_count,
        "rejected_count":rejected_count,
        "staff":staff
    }
    return render(request,'temp/staff_home.html',context)

@user_required
def user_home(request):
    user_id = request.session.get('user_id')
    service = Service.objects.all()
    
    # Get user's feedback count if logged in
    feedback_count = 0
    if user_id:
        feedback_count = Feedback.objects.filter(user_id=user_id).count()
    
    context = {
        "se": service,
        "feedback_count": feedback_count
    }
    return render(request, 'temp/user_home.html', context)


@staff_required
def my_profile(request):
    u_id = request.session.get('user_id')
    staff = Staff.objects.get(staff_id=u_id)
    return render(request, 'temp/my_profile.html', {'staff': staff})

@admin_required
def view_rejected_applications(request):
    """View all rejected applications"""
    rejected_apps = RequestedService.objects.filter(status="rejected").order_by('-date')
    context = {
        'rejected_applications': rejected_apps
    }
    return render(request, 'temp/rejected_applications.html', context)

@admin_required
def view_all_users(request):
    """View all registered users with their details"""
    # Get all users with type='user' from login table
    login_users = Login.objects.filter(type="user")
    
    # Create a list of user data with login and user details
    users_data = []
    for login_user in login_users:
        try:
            # Get the corresponding user object using u_id
            user = User.objects.get(user_id=login_user.u_id)
            users_data.append({
                'login': login_user,
                'user': user
            })
        except User.DoesNotExist:
            # Skip if user doesn't exist
            continue
    
    context = {
        'users': users_data
    }
    return render(request, 'temp/view_all_users.html', context)

@admin_required
def clear_all_users(request):
    """Clear all users from the database"""
    if request.method == 'POST':
        # Delete all users and their login records
        User.objects.filter().delete()
        Login.objects.filter(type="user").delete()
        
        # Add success message
        from django.contrib import messages
        messages.success(request, 'All users have been successfully deleted.')
        
        return redirect('/temp/view_all_users/')
    
    return redirect('/temp/view_all_users/')


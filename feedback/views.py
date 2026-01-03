from django.shortcuts import render, redirect
from feedback.models import Feedback
from requested_service.models import RequestedService
import datetime
from user.models import User
from akshaya.decorators import user_required, login_required

@user_required
def post_feedback(request,id):
    user_id = request.session.get('user_id')
    user=User.objects.get(user_id=user_id)
    requested=RequestedService.objects.get(application_id=id)

    if request.method == 'POST':
        obj = Feedback()
        obj.raing = request.POST.get('raing')  # Using 'raing' to match DB field name and form field
        obj.feedback = request.POST.get('feedback')
        obj.date = datetime.datetime.today()
        obj.user_id =user.user_id
        obj.application = requested
        obj.save()
        return redirect('/requested_service/appled_requests/')  # after saving, go to user's feedbacks
    return render(request, 'feedback/postfeedback.html',{"req":requested})


@login_required(['admin', 'staff'])
def view_feedback(request):
    """Admin/staff can see all feedback"""
    obj = Feedback.objects.select_related('user', 'application').all().order_by('-date')
    return render(request, 'feedback/viewfeedback.html', {'fe': obj})


@user_required
def view_userfeedback(request):
    """Only show feedbacks given by the logged-in user"""
    user_id = request.session.get('user_id')
    
    obj = Feedback.objects.filter(user_id=user_id).select_related('application', 'application__service').order_by('-date')
    return render(request, 'feedback/viewfeedback_user.html', {'fe': obj})

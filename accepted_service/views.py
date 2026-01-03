from django.shortcuts import render, redirect, get_object_or_404
from .models import AcceptedService
from requested_service.models import RequestedService, RequestDocuments
from staff.models import Staff
import datetime
from akshaya.decorators import staff_required

@staff_required
def accept_request(request, id):
    requested = get_object_or_404(RequestedService, application_id=id)

    s_id = request.session.get("user_id")
    staff=Staff.objects.get(staff_id=s_id)

    obj = AcceptedService()
    obj.date = datetime.datetime.now()   # ✅ with ()
    obj.application = requested          # ✅ better name if FK
    obj.staff_id = staff                   # ✅ assign FK object
    obj.googlemeet = ''  # Set default value for googlemeet field
    obj.save()

    requested.status = "processing"      # ✅ fixed spelling
    requested.save()

    return redirect("/requested_service/staff_requests/")

@staff_required
def commited_work(request):
    staff = request.session.get("user_id")
    print("Session user_id:", staff)  # This should be 14


    work = AcceptedService.objects.filter(staff_id=staff,application__status="processing")
    return render(request, "accepted_service/committedworks.html",{"req": work})


@staff_required
def view_completed_work(request):
    staff = request.session.get("user_id")
    
    # Base query for completed works
    completed = AcceptedService.objects.filter(
        staff_id=staff,
        application__status="completed"
    ).select_related('application', 'application__service', 'application__user')
    
    # Handle search filters
    search_query = request.GET.get('search', '').strip()
    start_date = request.GET.get('start_date', '').strip()
    end_date = request.GET.get('end_date', '').strip()
    
    # Filter by search query (Application ID or Service Type)
    if search_query:
        from django.db.models import Q
        completed = completed.filter(
            Q(application__application_id__icontains=search_query) |
            Q(application__service__service_type__icontains=search_query)
        )
    
    # Filter by start date
    if start_date:
        completed = completed.filter(application__date__gte=start_date)
    
    # Filter by end date
    if end_date:
        completed = completed.filter(application__date__lte=end_date)
    
    return render(request, "accepted_service/completedworks.html", {
        "completed_requests": completed
    })


def complete_request(request, id):
    staff = request.session.get("user_id")

    # Get the requested service
    service = get_object_or_404(RequestedService, application_id=id)

    # Mark as completed
    service.status = "completed"
    service.completed_date=datetime.datetime.now()
    service.save()

    # Get all completed requests by this staff
    return redirect("/accepted_service/view_completed_work/")

    if not completed.exists():
        return redirect("/accepted_service/view_completed_work/")

@staff_required
def reject_request(request, id):
    """Reject a committed work and move it back to pending status"""
    staff = request.session.get("user_id")
    
    # Get the accepted service record
    accepted = get_object_or_404(AcceptedService, application__application_id=id, staff_id=staff)
    
    # Get the requested service and change status back to pending
    service = accepted.application
    service.status = "pending"
    service.save()
    
    # Delete the accepted service record
    accepted.delete()
    
    return redirect("/accepted_service/commited_work/")

@staff_required
def view_committed_application(request, id):
    """View details of a committed application"""
    staff = request.session.get("user_id")
    
    # Get the accepted service for this staff
    accepted = get_object_or_404(AcceptedService, application__application_id=id, staff_id=staff)
    application = accepted.application
    
    # Get documents related to this application
    from requested_service.models import RequestDocuments
    documents = RequestDocuments.objects.filter(application=application)
    
    context = {
        'accepted': accepted,
        'application': application,
        'documents': documents,
        'user': application.user,
        'service': application.service
    }
    return render(request, 'accepted_service/view_committed_application.html', context)

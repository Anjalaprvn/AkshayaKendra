from django.core.files.storage import FileSystemStorage
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from requested_service.models import RequestedService, RequestDocuments
import datetime
from service.models import Service
from user.models import User
from akshaya.decorators import user_required, staff_required, admin_required, login_required


@user_required
def post_serviceRequest(request, id):
    user_id = request.session.get('user_id')
    service = Service.objects.get(service_id=id)
    
    # Get required documents for this service
    from service.models import RequiredDocument
    required_docs = RequiredDocument.objects.filter(service=service)

    if request.method == 'POST':
        user = User.objects.get(user_id=user_id)

        # Create main RequestedService record
        obj = RequestedService.objects.create(
            user=user,
            service=service,
            status="pending",
            date=timezone.now(),
            description=request.POST.get("description"),
            payment_status="pending",
        )

        # Handle both file uploads and text inputs
        uploaded_files = request.FILES.getlist('documents[]')
        text_inputs = request.POST.getlist('doc_text[]')
        doc_types = request.POST.getlist('doc_type[]')
        field_types = request.POST.getlist('doc_field_type[]')
        
        # Process each document based on field type
        file_index = 0
        text_index = 0
        
        for i, field_type in enumerate(field_types):
            doc_type_name = doc_types[i] if i < len(doc_types) else "Document"
            
            if field_type == 'file' and file_index < len(uploaded_files):
                # Save file upload
                RequestDocuments.objects.create(
                    application=obj,
                    doc_type=doc_type_name,
                    document=uploaded_files[file_index],
                    uploaded_date=datetime.datetime.now()
                )
                file_index += 1
            elif field_type == 'text' and text_index < len(text_inputs):
                # Save text input (create a text file)
                from django.core.files.base import ContentFile
                text_content = text_inputs[text_index]
                text_file = ContentFile(text_content.encode('utf-8'))
                text_file.name = f"{doc_type_name.replace(' ', '_')}.txt"
                
                RequestDocuments.objects.create(
                    application=obj,
                    doc_type=doc_type_name,
                    document=text_file,
                    uploaded_date=datetime.datetime.now()
                )
                text_index += 1

        return redirect('postpaymentbyuser', id=obj.application_id)

    return render(request, "requested_service/postrequest_user.html", {
        "service": service,
        "required_docs": required_docs
    })

@staff_required
def viewallrequestsbystaff(request):
    obj = RequestedService.objects.filter(
        status__icontains="pending",
        payment_status__icontains="paid"
    )
    context = {
        'Req': obj
    }
    return render(request, 'requested_service/request_Staffview.html', context)

@user_required
def appled_requests(request):
    user_id = request.session.get("user_id")
    
    # Filter applications for this specific user only
    obj = RequestedService.objects.filter(user_id=user_id).select_related('service').order_by('-date')
    return render(request, 'requested_service/requestview_user.html', {"Req": obj})

def view_request_detail(request, id):
    """View detailed information of a specific request"""
    from django.shortcuts import get_object_or_404
    
    # Get the requested service
    application = get_object_or_404(RequestedService, application_id=id)
    
    # Get all documents related to this application
    documents = RequestDocuments.objects.filter(application=application)
    
    # Get all output documents related to this application
    from output_document.models import OutputDocument
    output_documents = OutputDocument.objects.filter(requested_service=application)
    
    context = {
        'application': application,
        'user': application.user,
        'service': application.service,
        'documents': documents,
        'output_documents': output_documents,
    }
    return render(request, 'requested_service/view_request_detail.html', context)

@staff_required
def reject_request(request, id):
    """Reject a request with a reason"""
    
    if request.method == 'POST':
        # Get the requested service
        application = get_object_or_404(RequestedService, application_id=id)
        
        # Get the rejection reason from form
        reason = request.POST.get('reason', '')
        
        # Update the application status and reason
        application.status = 'rejected'
        application.rejection_reason = reason
        application.save()
        
        # Redirect back to pending requests
        return redirect('/requested_service/staff_requests/')
    
    # If GET request, redirect to staff requests
    return redirect('/requested_service/staff_requests/')

def upload_documents(request, id):
    """Upload additional documents for a completed application"""
    from django.shortcuts import get_object_or_404
    
    # Check if user is logged in
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('/login/login/')
    
    # Get the application
    application = get_object_or_404(RequestedService, application_id=id)
    
    # Get existing documents
    documents = RequestDocuments.objects.filter(application=application)
    
    if request.method == 'POST':
        # Handle multiple file uploads
        uploaded_files = request.FILES.getlist('documents[]') or request.FILES.getlist('documents')
        doc_type = request.POST.get('doc_type', 'Additional Document')
        
        for myfile in uploaded_files:
            RequestDocuments.objects.create(
                application=application,
                doc_type=doc_type,
                document=myfile,
                uploaded_date=datetime.datetime.now()
            )
        
        return redirect('/accepted_service/view_completed_work/')
    
    context = {
        'application': application,
        'documents': documents,
    }
    return render(request, 'requested_service/upload_documents.html', context)

@login_required()
def view_request_document_detail(request, id):
    """View details of a specific uploaded request document"""
    
    user_id = request.session.get('user_id')
    
    document = get_object_or_404(RequestDocuments, doc_id=id)
    
    context = {
        'document': document
    }
    return render(request, 'requested_service/view_request_document_detail.html', context)

@staff_required
def edit_request_document(request, id):
    """Edit an uploaded request document"""
    
    user_id = request.session.get('user_id')
    
    document = get_object_or_404(RequestDocuments, doc_id=id)
    
    if request.method == 'POST':
        # Update document type
        document.doc_type = request.POST.get('doc_type')
        
        # Handle file upload
        if request.FILES.get('document'):
            document.document = request.FILES.get('document')
        
        document.uploaded_date = datetime.datetime.now()
        document.save()
        return redirect('/output_document/viewUploadedFilesStaff/')
    
    context = {
        'document': document
    }
    return render(request, 'requested_service/edit_request_document.html', context)

@user_required
def delete_application(request, id):
    """Delete a user's application"""
    user_id = request.session.get('user_id')
    
    # Get the application and verify it belongs to the logged-in user
    application = get_object_or_404(RequestedService, application_id=id, user_id=user_id)
    
    if request.method == 'POST':
        # Delete all related documents first
        RequestDocuments.objects.filter(application=application).delete()
        
        # Delete the application
        application.delete()
        
        # Add success message
        from django.contrib import messages
        messages.success(request, 'Application has been successfully deleted.')
        
        return redirect('/requested_service/appled_requests/')
    
    return redirect('/requested_service/appled_requests/')

@staff_required
def delete_request_document(request, id):
    """Delete an uploaded request document"""
    
    user_id = request.session.get('user_id')
    
    document = get_object_or_404(RequestDocuments, doc_id=id)
    
    if request.method == 'POST':
        document.delete()
        return redirect('/output_document/viewUploadedFilesStaff/')
    
    context = {
        'document': document
    }
    return render(request, 'requested_service/confirm_delete_request_document.html', context)

@user_required
def view_reason(request, id):
    """View rejection reason for a rejected application"""
    
    user_id = request.session.get('user_id')
    
    # Get the application and verify it belongs to the logged-in user
    application = get_object_or_404(RequestedService, application_id=id, user_id=user_id)
    
    context = {
        'application': application
    }
    return render(request, 'requested_service/view_rejection_reason.html', context)

@user_required
def track_application_status(request):
    """Track application status by application ID"""
    user_id = request.session.get('user_id')
    
    application = None
    error_message = None
    
    if request.method == 'GET' and request.GET.get('application_id'):
        app_id = request.GET.get('application_id').strip()
        
        try:
            application = RequestedService.objects.get(
                application_id=app_id,
                user_id=user_id
            )
        except RequestedService.DoesNotExist:
            error_message = "Application ID not found or doesn't belong to you."
        except ValueError:
            error_message = "Invalid Application ID format."
    
    context = {
        'application': application,
        'error_message': error_message,
        'search_id': request.GET.get('application_id', '')
    }
    return render(request, 'requested_service/view_status.html', context)

@user_required
def edit_rejected_application(request, id):
    """Edit and reapply a rejected application without new payment"""
    
    user_id = request.session.get('user_id')
    
    application = get_object_or_404(RequestedService, application_id=id, user_id=user_id, status='rejected')
    
    if application.payment_status != 'paid':
        return redirect('/requested_service/appled_requests/')
    
    from service.models import RequiredDocument
    required_docs = RequiredDocument.objects.filter(service=application.service)
    
    existing_docs = RequestDocuments.objects.filter(application=application)
    
    if request.method == 'POST':
        application.description = request.POST.get("description")
        application.status = "pending"
        application.rejection_reason = None
        application.date = timezone.now()
        application.save()
        
        RequestDocuments.objects.filter(application=application).delete()
        
        uploaded_files = request.FILES.getlist('documents[]')
        text_inputs = request.POST.getlist('doc_text[]')
        doc_types = request.POST.getlist('doc_type[]')
        field_types = request.POST.getlist('doc_field_type[]')
        
        file_index = 0
        text_index = 0
        
        for i, field_type in enumerate(field_types):
            doc_type_name = doc_types[i] if i < len(doc_types) else "Document"
            
            if field_type == 'file' and file_index < len(uploaded_files):
                RequestDocuments.objects.create(
                    application=application,
                    doc_type=doc_type_name,
                    document=uploaded_files[file_index],
                    uploaded_date=datetime.datetime.now()
                )
                file_index += 1
            elif field_type == 'text' and text_index < len(text_inputs):
                from django.core.files.base import ContentFile
                text_content = text_inputs[text_index]
                text_file = ContentFile(text_content.encode('utf-8'))
                text_file.name = f"{doc_type_name.replace(' ', '_')}.txt"
                
                RequestDocuments.objects.create(
                    application=application,
                    doc_type=doc_type_name,
                    document=text_file,
                    uploaded_date=datetime.datetime.now()
                )
                text_index += 1
        
        return redirect('/requested_service/appled_requests/')
    
    context = {
        'application': application,
        'service': application.service,
        'required_docs': required_docs,
        'existing_docs': existing_docs,
        'is_reapply': True
    }
    return render(request, 'requested_service/edit_rejected_application.html', context)

@admin_required
def admin_view_requests(request):
    """Admin view all service requests with optional status filter"""
    status_filter = request.GET.get('status', None)
    
    if status_filter:
        obj = RequestedService.objects.filter(status=status_filter).select_related('service', 'user').order_by('-date')
    else:
        obj = RequestedService.objects.all().select_related('service', 'user').order_by('-date')
    
    # Add accepted service information for completed requests
    from accepted_service.models import AcceptedService
    for request_obj in obj:
        if request_obj.status == 'completed':
            try:
                accepted_service = AcceptedService.objects.select_related('staff_id').get(application=request_obj)
                request_obj.staff = accepted_service.staff_id
            except AcceptedService.DoesNotExist:
                request_obj.staff = None
        else:
            request_obj.staff = None
    
    context = {
        'Req': obj,
        'status_filter': status_filter
    }
    return render(request, 'requested_service/requests_adminview.html', context)

@admin_required
def clear_all_requests(request):
    """Clear all service requests from the database"""
    if request.method == 'POST':
        # Delete all request documents first (due to foreign key constraints)
        RequestDocuments.objects.all().delete()
        
        # Delete all requested services
        RequestedService.objects.all().delete()
        
        # Add success message
        from django.contrib import messages
        messages.success(request, 'All service requests have been successfully cleared from the database.')
        
        return redirect('/requested_service/admin_view_requests/')
    
    return redirect('/requested_service/admin_view_requests/')

from django.shortcuts import render, redirect, get_object_or_404
from output_document.models import OutputDocument
from service.models import Service
import datetime
import os
from django.conf import settings
from django.http import FileResponse, Http404
from django.db.models import Q
from akshaya.decorators import staff_required, user_required

@staff_required
def post_document(request):
    services = Service.objects.all()  # fetch all services
    u_id = request.session.get('user_id')  # Get the correct session variable
    
    # Get staff and their completed works only
    from staff.models import Staff
    from accepted_service.models import AcceptedService
    
    staff = Staff.objects.get(staff_id=u_id)
    
    # Get only completed works assigned to this staff
    # Get unique applications to avoid duplicates in dropdown
    completed_works_query = AcceptedService.objects.filter(
        staff_id=staff,
        application__status='completed'
    ).select_related('application', 'application__service', 'application__user')
    
    # Remove duplicates by keeping only one record per application_id
    seen_applications = set()
    completed_works = []
    for work in completed_works_query:
        if work.application.application_id not in seen_applications:
            seen_applications.add(work.application.application_id)
            completed_works.append(work)
    
    if request.method == 'POST':
        application_id = request.POST.get('application_id')
        
        # Verify this application is completed and belongs to this staff
        # Use filter().first() instead of get() to handle multiple records
        accepted_work = AcceptedService.objects.filter(
            application__application_id=application_id,
            staff_id=staff,
            application__status='completed'
        ).first()
        
        if not accepted_work:
            return render(request, 'output_document/postoutputfile.html', {
                'services': services,
                'completed_works': completed_works,
                'today': datetime.datetime.now().strftime('%Y-%m-%d'),
                'error': 'Invalid application ID or work not completed'
            })
        
        obj = OutputDocument()
        obj.application_id = application_id
        obj.uploaded_date = datetime.datetime.now()
        obj.uploaded_by = f"{staff.firstname} {staff.lastname}" if staff.lastname else staff.firstname
        obj.doc_type = request.POST.get('doc_type', 'Output Document')
        obj.staff = staff  # Set the staff foreign key
        obj.requested_service = accepted_work.application  # Link to the requested service
        
        # Handle file upload
        if request.FILES.get('document'):
            uploaded_file = request.FILES.get('document')
            # Save file to media directory
            file_path = os.path.join(settings.MEDIA_ROOT, 'output_documents', uploaded_file.name)
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, 'wb+') as destination:
                for chunk in uploaded_file.chunks():
                    destination.write(chunk)
            obj.doc = uploaded_file.name
        else:
            obj.doc = 'no_file_uploaded.pdf'
        
        obj.save()
        return redirect('/output_document/viewUploadedFilesStaff/')
    
    return render(request, 'output_document/postoutputfile.html', {
        'services': services,  # send services to template for dropdown
        'completed_works': completed_works,
        'today': datetime.datetime.now().strftime('%Y-%m-%d')
    })

@user_required
def downloadOutputDoc(request):
    obj = OutputDocument.objects.all()
    context = {
        'out': obj
    }
    return render(request, 'output_document/userview_document.html', context)

@staff_required
def viewAllDocByStaff(request):
    obj = OutputDocument.objects.all()
    context = {
        'out': obj
    }
    return render(request, 'output_document/viewAllDocByStaff.html', context)

@staff_required
def viewdocformbystaff(request):
    obj = OutputDocument.objects.all()
    context = {
        'out': obj
    }
    return render(request, 'output_document/viewdocumentformbystaff.html', context)

@staff_required
def view_uploaded_files_staff(request):
    # Get staff ID from session
    staff_id = request.session.get('user_id')
    
    # Get staff details and documents uploaded by this staff
    from staff.models import Staff
    
    # Initialize search parameters
    search_query = ''
    date_filter = ''
    doc_type_filter = ''
    
    try:
        staff = Staff.objects.get(staff_id=staff_id)
        
        # Get only OutputDocument records uploaded by this staff through postOutputDocByStaff
        output_docs = OutputDocument.objects.filter(staff=staff).select_related(
            'requested_service',
            'requested_service__service',
            'requested_service__user'
        ).order_by('-uploaded_date')
        
        # Get search parameters
        search_query = request.GET.get('search', '').strip()
        date_filter = request.GET.get('date', '').strip()
        doc_type_filter = request.GET.get('doc_type', '').strip()
        
        # Apply search filters
        if search_query:
            output_docs = output_docs.filter(
                Q(application_id__icontains=search_query) |
                Q(requested_service__service__service_type__icontains=search_query) |
                Q(requested_service__user__firstname__icontains=search_query) |
                Q(requested_service__user__lastname__icontains=search_query)
            )
        
        # Apply date filter
        if date_filter:
            output_docs = output_docs.filter(uploaded_date__date=date_filter)
        
        # Apply document type filter
        if doc_type_filter:
            output_docs = output_docs.filter(doc_type__icontains=doc_type_filter)
        
    except Staff.DoesNotExist:
        output_docs = OutputDocument.objects.none()
    
    context = {
        'documents': output_docs,
        'search_query': search_query,
        'date_filter': date_filter,
        'doc_type_filter': doc_type_filter,
    }
    return render(request, 'output_document/view_uploaded_files_staff.html', context)

@staff_required
def view_document_detail(request, id):
    """View details of a specific uploaded document"""
    staff_id = request.session.get('user_id')
    
    from django.shortcuts import get_object_or_404
    from staff.models import Staff
    
    staff = Staff.objects.get(staff_id=staff_id)
    document = get_object_or_404(OutputDocument, output_doc_id=id, staff=staff)
    
    context = {
        'document': document
    }
    return render(request, 'output_document/view_document_detail.html', context)

@staff_required
def edit_document(request, id):
    """Edit an uploaded document"""
    staff_id = request.session.get('user_id')
    
    from staff.models import Staff
    from accepted_service.models import AcceptedService
    
    staff = Staff.objects.get(staff_id=staff_id)
    document = get_object_or_404(OutputDocument, output_doc_id=id, staff=staff)
    
    # Get completed works for dropdown
    completed_works = AcceptedService.objects.filter(
        staff_id=staff,
        application__status='completed'
    ).select_related('application', 'application__service', 'application__user')
    
    # Remove duplicates
    seen_applications = set()
    unique_works = []
    for work in completed_works:
        if work.application.application_id not in seen_applications:
            seen_applications.add(work.application.application_id)
            unique_works.append(work)
    
    if request.method == 'POST':
        # Update application
        new_app_id = request.POST.get('application_id')
        if new_app_id:
            document.application_id = new_app_id
            # Update requested_service link
            try:
                accepted_work = AcceptedService.objects.filter(
                    application__application_id=new_app_id,
                    staff_id=staff,
                    application__status='completed'
                ).first()
                if accepted_work:
                    document.requested_service = accepted_work.application
            except:
                pass
        
        # Update other fields
        document.doc_type = request.POST.get('doc_type')
        
        # Handle file upload
        if request.FILES.get('document'):
            uploaded_file = request.FILES.get('document')
            # Save file to media directory
            file_path = os.path.join(settings.MEDIA_ROOT, 'output_documents', uploaded_file.name)
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, 'wb+') as destination:
                for chunk in uploaded_file.chunks():
                    destination.write(chunk)
            document.doc = uploaded_file.name
        
        document.uploaded_date = datetime.datetime.now()
        document.save()
        return redirect('/output_document/viewUploadedFilesStaff/')
    
    context = {
        'document': document,
        'completed_works': unique_works
    }
    return render(request, 'output_document/edit_document.html', context)

@staff_required
def delete_document(request, id):
    """Delete an uploaded document"""
    staff_id = request.session.get('user_id')
    
    from django.shortcuts import get_object_or_404
    from staff.models import Staff
    
    staff = Staff.objects.get(staff_id=staff_id)
    document = get_object_or_404(OutputDocument, output_doc_id=id, staff=staff)
    
    if request.method == 'POST':
        document.delete()
        return redirect('/output_document/viewUploadedFilesStaff/')
    
    context = {
        'document': document
    }
    return render(request, 'output_document/confirm_delete.html', context)

@staff_required
def view_uploaded_file(request, id):
    """View/Download the uploaded file (PDF/Image)"""
    staff_id = request.session.get('user_id')
    
    from django.shortcuts import get_object_or_404
    from staff.models import Staff
    
    staff = Staff.objects.get(staff_id=staff_id)
    document = get_object_or_404(OutputDocument, output_doc_id=id, staff=staff)
    
    # Build file path
    file_path = os.path.join(settings.MEDIA_ROOT, 'output_documents', document.doc)
    
    # Check if file exists
    if not os.path.exists(file_path):
        raise Http404("File not found")
    
    # Determine content type based on file extension
    file_ext = os.path.splitext(document.doc)[1].lower()
    content_types = {
        '.pdf': 'application/pdf',
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.png': 'image/png',
        '.doc': 'application/msword',
        '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    }
    
    content_type = content_types.get(file_ext, 'application/octet-stream')
    
    # Open and return file
    try:
        response = FileResponse(open(file_path, 'rb'), content_type=content_type)
        response['Content-Disposition'] = f'inline; filename="{document.doc}"'
        return response
    except Exception as e:
        raise Http404(f"Error opening file: {str(e)}")

from django.shortcuts import render, redirect
from service.models import Service
from staff.models import Staff
from document.models import Document
from akshaya.decorators import admin_required, login_required


@admin_required
def add_service(request):
    if request.method == 'POST':
        service_type = request.POST.get('service_type').strip()
        description = request.POST.get('description')
        service_fee = int(float(request.POST.get('service_fee') or 0))
        application_fee = int(float(request.POST.get('application_fee') or 0))
        total_fee = int(float(request.POST.get('total_fee') or 0))
        doc_names = request.POST.getlist('doc_name[]')
        doc_types = request.POST.getlist('doc_type[]')

        # Validate service type is not empty
        if not service_type:
            # Pass error message directly to template instead of using Django messages
            return render(request, 'service/add_service.html', {'error_message': 'Service type cannot be empty!'})
        else:
            # Normalize service type for comparison (remove extra spaces and convert to lowercase)
            normalized_service_type = ' '.join(service_type.split()).lower()
            
            # Check if service type already exists (case-insensitive and whitespace normalized)
            existing_services = Service.objects.all()
            duplicate_found = False
            existing_service_name = ""
            
            for existing_service in existing_services:
                existing_normalized = ' '.join(existing_service.service_type.split()).lower()
                if normalized_service_type == existing_normalized:
                    duplicate_found = True
                    existing_service_name = existing_service.service_type
                    break
            
            if duplicate_found:
                # Pass error message directly to template instead of using Django messages
                return render(request, 'service/add_service.html', {'error_message': f'Service type "{service_type}" already exists as "{existing_service_name}"!'})
            else:
                service = Service(
                    service_type=service_type,
                    description=description,
                    service_fee=service_fee,
                    application_fee=application_fee,
                    total_fee=total_fee
                )
                service.save()

                # Save required documents with field types
                if doc_names:
                    from service.models import RequiredDocument
                    for i, doc_name in enumerate(doc_names):
                        if doc_name.strip():  # Skip empty names
                            field_type = doc_types[i] if i < len(doc_types) else 'file'
                            RequiredDocument.objects.create(
                                service=service,
                                document=doc_name.strip(),
                                field_type=field_type
                            )

                # Don't redirect, stay on the same page to show the message
                # Pass success message directly to template instead of using Django messages
                return render(request, 'service/add_service.html', {'success_message': 'Service added successfully!'})

        return render(request, 'service/add_service.html')

    return render(request, 'service/add_service.html')


@admin_required
def service_adminview(request):
    obj=Service.objects.all()
    context={
        'se':obj
    }
    return render(request,'service/service_adminview.html',context)

@login_required()
def userservice_view(request):
    obj=Service.objects.all()
    context={
        'se':obj
    }
    return render(request,'service/userservice_view.html',context)

@admin_required
def singleservicebyadmin(request,id):
    obj=Service.objects.get(service_id=id)
    context={
        'se':obj
    }
    return render(request,'service/singleserviceviewbyAdmin.html',context)

@admin_required
def view_editservice(request,id):
    obj=Service.objects.get(service_id=id)
    context={
        'se':obj
    }
    return render(request,'service/edirservice.html',context)


@admin_required
def edit_service(request, id):
    # Try to fetch the service
    service = Service.objects.get(service_id=id)
    if not service:
        # Pass error message directly to template instead of using Django messages
        return render(request, 'service/edirservice.html', {'error_message': 'Service not found.'})

    if request.method == "POST":
        # Get the new service type
        new_service_type = request.POST.get('service_type').strip()
        
        # Normalize service types for comparison (remove extra spaces and convert to lowercase)
        normalized_new_service_type = ' '.join(new_service_type.split()).lower()
        normalized_current_service_type = ' '.join(service.service_type.split()).lower()
        
        # Check if the new service type already exists (whitespace and case normalized) and is not the current service
        if normalized_new_service_type != normalized_current_service_type:
            existing_services = Service.objects.all()
            duplicate_found = False
            existing_service_name = ""
            
            for existing_service in existing_services:
                # Skip the current service
                if existing_service.service_id == service.service_id:
                    continue
                    
                existing_normalized = ' '.join(existing_service.service_type.split()).lower()
                if normalized_new_service_type == existing_normalized:
                    duplicate_found = True
                    existing_service_name = existing_service.service_type
                    break
            
            if duplicate_found:
                # Pass error message directly to template instead of using Django messages
                return render(request, 'service/edirservice.html', {'se': service, 'error_message': f'Service type "{new_service_type}" already exists as "{existing_service_name}"!'})
        
        # Update fields with posted data
        service.service_type = new_service_type
        service.description = request.POST.get('description')
        service.service_fee = request.POST.get('service_fee') or 0
        service.application_fee = request.POST.get('application_fee') or 0
        service.total_fee = request.POST.get('total_fee') or 0

        service.save()
        # Pass success message directly to template instead of using Django messages
        services = Service.objects.all()
        return render(request, 'service/service_adminview.html', {'se': services, 'success_message': 'Service updated successfully!'})

    return render(request, 'service/edirservice.html', {'se': service})


@admin_required
def delete_service(request, id):
    try:
        service = Service.objects.get(service_id=id)
        service.delete()
        # Pass success message directly to template instead of using Django messages
        services = Service.objects.all()
        return render(request, 'service/service_adminview.html', {'se': services, 'success_message': 'Service deleted successfully!'})
    except Service.DoesNotExist:
        services = Service.objects.all()
        # Pass error message directly to template instead of using Django messages
        return render(request, 'service/service_adminview.html', {'se': services, 'error_message': 'Service not found or already deleted.'})




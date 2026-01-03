from django.shortcuts import render, redirect
from django.contrib import messages
from django.db.models import Q
import datetime
from .models import Payment
from requested_service.models import RequestedService
from akshaya.decorators import user_required, admin_required, login_required

@user_required
def postpaymentbyuser(request, id):
    requested_service = RequestedService.objects.get(application_id=id)
    print(requested_service.application_id)

    # Check if a payment already exists for this application
    existing_payment = Payment.objects.filter(application=requested_service).first()
    if existing_payment:
        messages.warning(request, "A payment already exists for this application. Redirecting to receipt...")
        return redirect('receipt', id=existing_payment.payment_id)

    if request.method == 'POST':
        obj = Payment()
        # Don't set user_id - it's not in the Payment model
        obj.application = requested_service
        obj.date = datetime.datetime.now()

        # store chosen payment method
        obj.payment_method = request.POST.get("payment_method")

        # Handle based on payment method
        if obj.payment_method == "upi":
            obj.upi_id = request.POST.get("upi_id")

        elif obj.payment_method == "netbanking":
            obj.bank = request.POST.get("bank")

        elif obj.payment_method == "card":
            obj.card_number = request.POST.get("card_number")
            obj.card_name = request.POST.get("card_name")
            obj.expiry = request.POST.get("expiry")
            obj.cvv = request.POST.get("cvv")

        obj.save()
        requested_service.payment_status="paid"
        requested_service.save()
        messages.success(request, "Payment successful!")

        # ✅ Redirect to avoid resubmission if page is refreshed
        return redirect('receipt', id=obj.payment_id)

    return render(request, 'payment/postpaymentbyuser.html', {"service": requested_service.service,"r":requested_service})


@user_required
def receipt(request,id):
    obj=Payment.objects.get(payment_id=id)
    return render(request,"payment/receiptviewbyUser.html",{"data":obj})


@admin_required
def viewAllPaymentByAdmin(request):
    query = request.GET.get("q", "")
    date_filter = request.GET.get("date", "")

    # Fetch all payments with related data
    payments = Payment.objects.select_related('application', 'application__service', 'application__user').order_by("-date")
    
    # Group payments by application_id and keep only the latest one for each
    # Using a dictionary to track the latest payment for each application
    latest_payments = {}
    for payment in payments:
        app_id = payment.application.application_id
        # If we haven't seen this application yet, or if this payment is more recent
        if app_id not in latest_payments or payment.date > latest_payments[app_id].date:
            latest_payments[app_id] = payment
    
    # Convert to list for further filtering
    distinct_payments = list(latest_payments.values())

    # Search filter
    if query:
        distinct_payments = [
            p for p in distinct_payments
            if (query.lower() in str(p.application.application_id).lower() or
                query.lower() in p.application.service.service_type.lower() or
                query.lower() in str(p.payment_id).lower() or
                query.lower() in p.application.user.firstname.lower() or
                query.lower() in p.application.user.lastname.lower())
        ]

    # ✅ Date filter using only DATE part of DateTimeField
    if date_filter:
        distinct_payments = [p for p in distinct_payments if p.date.date().isoformat() == date_filter]

    return render(request, "payment/viewAllPaymentByAdmin.html", {
        "payments": distinct_payments,
        "search_query": query,
        "search_date": date_filter,
    })


@user_required
def viewAllPaymentByUser(request):
    user_id = request.session.get('user_id')

    # Fetch payments made by the logged-in user
    payments = Payment.objects.filter(application__user_id=user_id).order_by('-date')

    # Get filter parameters
    application_id = request.GET.get('application_id', '').strip()
    date_filter = request.GET.get('date', '').strip()

    # Apply Application ID filter if provided
    if application_id:
        payments = payments.filter(application__application_id=application_id)

    # Apply Date filter if provided (filter by date only, not time)
    if date_filter:
        payments = payments.filter(date__date=date_filter)

    return render(request, 'payment/viewAllPaymentByUser.html', {
        "payments": payments,
        "search_application_id": application_id,
        "search_date": date_filter,
    })
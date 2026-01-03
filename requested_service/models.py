from django.db import models
from service.models import Service
from staff.models import Staff
from user.models import User



class RequestedService(models.Model):
    application_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='request_services')
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='request_services')
    status = models.CharField(max_length=45)

    date = models.DateTimeField()
    description = models.CharField(max_length=255, blank=True, null=True)
    payment_status = models.CharField(max_length=10)
    completed_date = models.CharField(max_length=45, blank=True, null=True)
    rejection_reason = models.TextField(blank=True, null=True)  # New field for rejection reason


    class Meta:
        managed = False   # Set back to False
        db_table = 'requested_service'



class RequestDocuments(models.Model):
    doc_id = models.AutoField(primary_key=True)
    doc_type = models.CharField(max_length=45, blank=True, null=True)
    application=models.ForeignKey(RequestedService,on_delete=models.CASCADE,related_name='document')
    document= models.FileField(upload_to='request_documents/', blank=True, null=True)
    uploaded_date = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        managed = False
        db_table = 'request_documents'


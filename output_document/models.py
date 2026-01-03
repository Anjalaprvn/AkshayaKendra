from django.db import models
from requested_service.models import RequestedService
from staff.models import Staff


class OutputDocument(models.Model):

    output_doc_id = models.AutoField(primary_key=True)
    application_id = models.IntegerField()
    requested_service = models.ForeignKey(RequestedService, on_delete=models.CASCADE, null=True, blank=True)
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, null=True, blank=True)
    doc_type = models.CharField(max_length=45)
    uploaded_by = models.CharField(db_column='uploaded by', max_length=45)
    uploaded_date = models.DateTimeField()
    doc = models.CharField(max_length=255)

    class Meta:
        managed = True
        db_table = 'output_document'



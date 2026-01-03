from django.db import models
from staff.models import Staff
class Service(models.Model):


    service_id = models.AutoField(primary_key=True)
    service_type = models.CharField(max_length=45)
    description = models.CharField(max_length=1405)
    total_fee = models.IntegerField()
    service_fee = models.IntegerField()
    application_fee = models.IntegerField(blank=True, null=True)



    class Meta:

        db_table = 'service'


class RequiredDocument(models.Model):
    document_id = models.IntegerField(primary_key=True)
    service=models.ForeignKey(Service,models.CASCADE,related_name="service")
    document = models.CharField(max_length=45)
    field_type = models.CharField(max_length=20, default='file')  # 'file' or 'text'

    class Meta:
        managed = False
        db_table = 'required_document'





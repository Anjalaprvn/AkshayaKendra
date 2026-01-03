from django.db import models
from requested_service.models import RequestedService
from staff.models import Staff

# Create your models here.
class AcceptedService(models.Model):
    request_id = models.AutoField(primary_key=True)
    date = models.DateTimeField()
    googlemeet = models.CharField(max_length=225, blank=True, null=True)
   

    # application = models.IntegerField()

    application = models.ForeignKey(
        RequestedService,
        on_delete=models.CASCADE,
        db_column='application'  # ✅ use existing column name
    )
    # staff_id = models.IntegerField
    staff_id=models.ForeignKey(Staff,on_delete=models.CASCADE,db_column='staff_id')


    class Meta:
        managed = False
        db_table = 'accepted_service'


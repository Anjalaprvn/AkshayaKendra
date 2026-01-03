from django.db import models
from user.models import User
from service.models import Service
from requested_service.models import RequestedService



class Payment(models.Model):
    payment_id = models.AutoField(primary_key=True)
    payment_method = models.CharField(max_length=45, blank=True, null=True)
    date = models.DateTimeField()
    upi_id = models.CharField(max_length=45, blank=True, null=True)
    bank = models.CharField(max_length=45, blank=True, null=True)
    card_number = models.CharField(max_length=45, blank=True, null=True)
    card_name = models.CharField(max_length=45, blank=True, null=True)
    expiry = models.CharField(max_length=45, blank=True, null=True)
    # application = models.IntegerField()
    application = models.ForeignKey(
        RequestedService,
        on_delete=models.CASCADE,
        db_column='application'  # ✅ matches your DB column exactly
    )
    cvv = models.CharField(max_length=45, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'payment'
from django.db import models
from user.models import User
from requested_service.models import RequestedService

class Feedback(models.Model):
    feedback_id = models.AutoField(primary_key=True)
    #user_id = models.IntegerField()
    user=models.ForeignKey(User, on_delete=models.CASCADE)
    #application_id = models.IntegerField()
    application=models.ForeignKey(RequestedService,on_delete=models.CASCADE)
    raing = models.CharField(max_length=45, blank=True, null=True, db_column='raing')
    feedback = models.TextField(blank=True, null=True)
    date = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'feedback'


from django.db import models

# Create your models herec.

class User(models.Model):
    user_id = models.AutoField(primary_key=True)
    firstname = models.CharField(max_length=45)
    lastname = models.CharField(max_length=45, blank=True, null=True)

    gender = models.CharField(max_length=45)
    dob = models.DateTimeField()
    house = models.CharField(max_length=45)
    place = models.CharField(max_length=45)
    district = models.CharField(max_length=45)
    pincode = models.CharField(max_length=45)
    mobile = models.CharField(max_length=45)
    email = models.CharField(max_length=45, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'user'








from django.db import models



class Staff(models.Model):
    staff_id = models.AutoField(primary_key=True)
    firstname = models.CharField(max_length=45)
    lastname = models.CharField(max_length=45, blank=True, null=True)
    qualification = models.CharField(max_length=45)
    gender = models.CharField(max_length=45)
    email = models.CharField(max_length=45)
    joining_date = models.DateTimeField()
    dob = models.DateTimeField()
    mobile = models.CharField(max_length=45)

    class Meta:
        managed = False
        db_table = 'staff'




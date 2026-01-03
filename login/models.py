from django.db import models


class Login(models.Model):
    login_id = models.AutoField(primary_key=True)
    username = models.CharField(unique=True, max_length=45)
    password = models.CharField(max_length=255)
    type = models.CharField(max_length=45)
    u_id = models.CharField(max_length=45, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'login'



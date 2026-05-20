from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.

class Business(models.Model):
    name = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('manager', 'Manager'),
        ('cashier', 'Cashier')
    )
    username = models.CharField(max_length=500, unique=True)
    email= models.EmailField(unique=True)
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='cashier'
    )
    business = models.ForeignKey(Business, on_delete=models.CASCADE, null=True, blank=True
    )
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    def __str__(self):
        return self.username
    
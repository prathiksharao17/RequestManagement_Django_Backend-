# account/models.py

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from datetime import timedelta

class CustomUser(AbstractUser):
    mobile_number = models.CharField(max_length=15, unique=True)
    otp_code = models.CharField(max_length=6, blank=True, null=True)
    otp_expiry = models.DateTimeField(blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    is_deleted = models.BooleanField(default=False) 

    def set_otp(self, otp, expiry_minutes=10):
        self.otp_code = otp
        self.otp_expiry = timezone.now() + timedelta(minutes=expiry_minutes)
        self.save()
    
    def verify_otp(self, otp):
        if (
            self.otp_code == otp and
            self.otp_expiry and
            timezone.now() <= self.otp_expiry
        ):
            self.is_verified = True
            self.otp_code = None
            self.otp_expiry = None
            self.save()
            return True
        return False

    def save(self, *args, **kwargs):
        # Log creation or update
        if self.pk is None:  # New user
            action = 'create'
            details = f"Created user {self.username}"
        else:  # Existing user
            action = 'update'
            details = f"Updated user {self.username}"

        super().save(*args, **kwargs)  # Call the original save method

        # Create an audit log entry
        AuditLog.objects.create(user=self, action=action, details=details)

class AuditLog(models.Model):
    ACTION_CHOICES = [
        ('create', 'Create'),
        ('update', 'Update'),
        ('delete', 'Delete'),
    ]
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)  # Reference CustomUser
    action = models.CharField(max_length=10, choices=ACTION_CHOICES)
    timestamp = models.DateTimeField(auto_now_add=True)
    details = models.TextField()

    def __str__(self):
        return f"{self.user.username} - {self.action} - {self.timestamp}"

class TempUser(models.Model):
    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True)
    mobile_number = models.CharField(max_length=15, unique=True)
    is_temp = models.BooleanField(default=True)  # Indicates that this is a temporary user

    def __str__(self):
        return self.username


class Request(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)  # Link to the user who made the request
    title = models.CharField(max_length=255)  # Title of the request
    description = models.TextField()  # Description of the request
    created_at = models.DateTimeField(auto_now_add=True)  # Timestamp when the request was created
    updated_at = models.DateTimeField(auto_now=True)  # Timestamp when the request was last updated
    is_active = models.BooleanField(default=True)  # Status of the request

    def __str__(self):
        return self.title
from django.db import models
from django.utils import timezone
import uuid

class ProposalResponse(models.Model):
    """Track all proposal responses"""
    RESPONSE_CHOICES = [
        ('pending', 'Pending'),
        ('yes', 'Accepted 💕'),
        ('no', 'Declined 💔'),
        ('maybe', 'Maybe 🤔'),
    ]
    
    personal_message = models.TextField(blank=True, default='Will you be my Independence Day gift?')
    animation_style = models.CharField(max_length=20, blank=True, default='romantic')
    unique_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    crush_name = models.CharField(max_length=100)
    crush_email = models.EmailField(blank=True, null=True)
    crush_phone = models.CharField(max_length=20, blank=True, null=True)
    response = models.CharField(max_length=10, choices=RESPONSE_CHOICES, default='pending')
    response_time = models.DateTimeField(null=True, blank=True)
    custom_message = models.TextField(blank=True, null=True)
    mood_at_time = models.CharField(max_length=50, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    location = models.CharField(max_length=200, blank=True)
    viewed_at = models.DateTimeField(null=True, blank=True)
    viewed_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.crush_name} - {self.get_response_display()} - {self.created_at}"
    
    audio_file = models.FileField(upload_to='proposal_audio/', blank=True, null=True)
    audio_url = models.URLField(blank=True, null=True)  # For online links

class ProposalAnalytics(models.Model):
    """Track detailed analytics"""
    response = models.ForeignKey(ProposalResponse, on_delete=models.CASCADE, related_name='analytics')
    time_spent_seconds = models.IntegerField(default=0)
    animation_viewed = models.BooleanField(default=False)
    buttons_hovered = models.JSONField(default=list)
    reaction = models.CharField(max_length=50, blank=True)
    device_type = models.CharField(max_length=50)
    browser = models.CharField(max_length=100)
    os = models.CharField(max_length=100)
    timestamp = models.DateTimeField(auto_now_add=True)

class NotificationLog(models.Model):
    """Track notifications sent"""
    response = models.ForeignKey(ProposalResponse, on_delete=models.CASCADE)
    notification_type = models.CharField(max_length=50)
    sent_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20)
    error_message = models.TextField(blank=True)
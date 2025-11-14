from django.db import models
from django.utils import timezone
class Bill(models.Model):
    image = models.ImageField(upload_to='bills/')
    uploaded_at = models.DateTimeField(default=timezone.now)
    shop_name = models.CharField(max_length=255, blank=True)
    address = models.TextField(blank=True)
    total_amount = models.CharField(max_length=100, blank=True)
    category = models.CharField(max_length=100, blank=True, null=True) 
    def __str__(self):
        return f"{self.shop_name} - {self.uploaded_at.strftime('%Y-%m-%d')}"

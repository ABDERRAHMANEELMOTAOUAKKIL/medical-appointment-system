from django.db import models

from config import settings
from specialties.models import Specialty
# Create your models here.

class Doctor(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='doctor_profile')
    specialty = models.ForeignKey(Specialty, on_delete=models.SET_NULL, null=True, blank=True)
    experience = models.PositiveIntegerField(help_text="Years of experience", null=True, blank=True)
    bio = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='doctor_images/', blank=True, null=True)
    consultation_fee = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)

    class Meta:
        ordering = ['user__first_name', 'user__last_name']
       

    def __str__(self):
        full_name = f"{self.user.first_name} {self.user.last_name}".strip()
        return full_name if full_name else self.user.username
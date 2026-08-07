from django.db import models
from django.utils import timezone
from patients.models import Patient
from doctors.models import Doctor
from django.core.exceptions import ValidationError
# Create your models here.
class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        CONFIRMED = "CONFIRMED", "Confirmed"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='appointments')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='appointments')
    appointment_date = models.DateTimeField()
    appointment_time = models.DateTimeField()
    reason = models.TextField(blank=True, null=True)
    doctor_notes = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-appointment_date', '-appointment_time']

        constraints = [
            models.UniqueConstraint(fields=['doctor', 'appointment_date', 'appointment_time'], name='unique_appointment_per_doctor')
        ]

    def clean(self):
        """
        Prevent booking appointments in the past.
        """

        appointment_datetime = timezone.datetime.combine(
            self.appointment_date,
            self.appointment_time
        )

        appointment_datetime = timezone.make_aware(
            appointment_datetime,
            timezone.get_current_timezone()
        )

        if appointment_datetime < timezone.now():
            raise ValidationError(
                "Appointment cannot be scheduled in the past."
            )


    def __str__(self):
        return f"Appointment with Dr. {self.doctor.user.get_full_name()} on {self.appointment_date.strftime('%Y-%m-%d %H:%M')}"
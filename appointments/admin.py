from django.contrib import admin

from appointments.models import Appointment

# Register your models here.
@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['doctor','patient', 'appointment_date', 'appointment_time', 'status']
    list_filter = ['status', 'appointment_date']
    search_fields = ['doctor__user__first_name', 'doctor__user__last_name', 'patient__user__first_name', 'patient__user__last_name']
    ordering = ['appointment_date', 'appointment_time']
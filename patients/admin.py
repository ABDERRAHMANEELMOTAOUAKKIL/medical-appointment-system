from django.contrib import admin

from patients.models import Patient

# Register your models here.
@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('user', 'date_of_birth', 'gender')
    list_filter = ('gender',)
    search_fields = ('user__first_name', 'user__last_name', 'user__username')
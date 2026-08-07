from django.contrib import admin

from doctors.models import Doctor

# Register your models here.
@admin.register(Doctor)

class DoctorAdmin(admin.ModelAdmin):
    list_display = ('user', 'specialty', 'experience', 'consultation_fee')
    search_fields = (
        'user__username', 
        'specialty__name',       
        "user__first_name",
        "user__last_name",)

    list_filter = ("specialty",)
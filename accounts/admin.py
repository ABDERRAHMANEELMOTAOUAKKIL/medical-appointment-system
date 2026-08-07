from django.contrib import admin

from accounts.models import User
from django.contrib.auth.admin import UserAdmin
# Register your models here.

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    model = User
    list_display = ( 
        'username', 'email', 'role', 'is_staff', 'is_active',
    )

    list_filter = (
        'role', 'is_staff', 'is_active',
    )

    fieldsets = UserAdmin.fieldsets + (
        (
            'Additional Information', {
                'fields': ('role', 'phone')     
            },        

        ),
    )
    
     

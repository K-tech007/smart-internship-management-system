from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CustomUser, InternshipRequest


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'student_id', 'faculty', 'is_staff')
    list_filter = UserAdmin.list_filter + ('groups',)
    search_fields = ('username', 'email', 'student_id', 'faculty')
    fieldsets = UserAdmin.fieldsets + (
        ('University Info', {'fields': ('student_id', 'faculty')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('University Info', {'fields': ('email', 'student_id', 'faculty')}),
    )


# Challenge D: Admin manages all internship records
@admin.register(InternshipRequest)
class InternshipRequestAdmin(admin.ModelAdmin):
    list_display = ('student', 'company_name', 'position', 'status',
                    'reviewed_by', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('student__username', 'company_name', 'position')
    list_editable = ('status',)

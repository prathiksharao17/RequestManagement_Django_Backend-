# account/admin.py

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin
from import_export import resources
from import_export.admin import ExportActionMixin
from django.utils.translation import gettext_lazy as _
from django.contrib.admin import SimpleListFilter
from django.urls import path
from django.shortcuts import render
from .models import AuditLog, TempUser
from account import models  # Import the AuditLog model

User = get_user_model()

# Define the resource inline
class UserResource(resources.ModelResource):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'is_staff', 'is_active', 'is_superuser', 'last_login', 'date_joined')

# Action: Soft Delete User
def soft_delete_users(modeladmin, request, queryset):
    for user in queryset:
        AuditLog.objects.create(user=user, action='delete', details='Soft deleted user')
    queryset.update(is_deleted=True)
soft_delete_users.short_description = "Soft delete selected users"

# Action: Restore User
def restore_users(modeladmin, request, queryset):
    for user in queryset:
        AuditLog.objects.create(user=user, action='update', details='Restored user')
    queryset.update(is_deleted=False)
restore_users.short_description = "Restore selected users"

# Custom filter for soft-deleted users
class SoftDeletedFilter(SimpleListFilter):
    title = _('Soft Deleted')
    parameter_name = 'is_deleted'

    def lookups(self, request, model_admin):
        return (
            (True, _('Yes')),
            (False, _('No')),
        )

    def queryset(self, request, queryset):
        if self.value() == 'True':
            return queryset.filter(is_deleted=True)
        if self.value() == 'False':
            return queryset.filter(is_deleted=False)
        return queryset

# Extend the admin with export functionality
class CustomUserAdmin(ExportActionMixin, UserAdmin):
    resource_class = UserResource
    list_display = ('username', 'email', 'is_staff', 'is_active', 'is_superuser', 'is_deleted')
    list_filter = (SoftDeletedFilter,) + UserAdmin.list_filter  # Add custom filter
    search_fields = ('username', 'email')
    actions = [soft_delete_users, restore_users]  # Add actions

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs  # Return all users, including soft-deleted ones

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('audit_logs/', self.admin_site.admin_view(self.audit_logs_view), name='audit_logs'),
            path('audit_logs/<int:log_id>/', self.admin_site.admin_view(self.single_audit_log_view), name='single_audit_log'),
        ]
        return custom_urls + urls

    def audit_logs_view(self, request):
        logs = AuditLog.objects.all()
        context = {
            'title': 'Audit Logs',
            'logs': logs,
        }
        return render(request, 'admin/audit_logs.html', context)

    def single_audit_log_view(self, request, log_id):
        log = AuditLog.objects.get(id=log_id)
        context = {
            'title': 'Audit Log Details',
            'log': log,
        }
        return render(request, 'admin/single_audit_log.html', context)

admin.site.register(User, CustomUserAdmin)

# Register the AuditLog model
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'timestamp', 'details')
    search_fields = ('user__username', 'action', 'details')

admin.site.register(AuditLog, AuditLogAdmin)

def restore_temp_users(modeladmin, request, queryset):
    for temp_user in queryset:
        User.objects.create(
            username=temp_user.username,
            email=temp_user.email,
            mobile_number=temp_user.mobile_number,
        )
        temp_user.delete()

restore_temp_users.short_description = "Restore selected temporary users"

class TempUserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'mobile_number', 'is_temp')
    actions = [restore_temp_users]

admin.site.register(TempUser, TempUserAdmin)
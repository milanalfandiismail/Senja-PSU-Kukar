from django.contrib import admin
from .models import Employee


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone', 'employee_role', 'status']
    list_filter = ['employee_role', 'status']
    search_fields = ['name', 'phone']
    raw_id_fields = ['user']

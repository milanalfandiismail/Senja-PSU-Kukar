from django.contrib import admin
from .models import ServiceSchedule, WorkOrder, ServiceEvidence


@admin.register(ServiceSchedule)
class ServiceScheduleAdmin(admin.ModelAdmin):
    list_display = ['service_period', 'scheduled_date', 'scheduled_time', 'status']
    list_filter = ['status']
    search_fields = ['service_period__septic_tank__house__address']


@admin.register(WorkOrder)
class WorkOrderAdmin(admin.ModelAdmin):
    list_display = ['wo_number', 'schedule', 'employee', 'status', 'volume_m3']
    list_filter = ['status']
    search_fields = ['wo_number', 'employee__name']


@admin.register(ServiceEvidence)
class ServiceEvidenceAdmin(admin.ModelAdmin):
    list_display = ['work_order', 'recorded_at', 'latitude', 'longitude']
    search_fields = ['work_order__wo_number']

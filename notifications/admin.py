from django.contrib import admin
from .models import ReminderLog


@admin.register(ReminderLog)
class ReminderLogAdmin(admin.ModelAdmin):
    list_display = ['recipient_name', 'reminder_type', 'trigger', 'status', 'sent_at']
    list_filter = ['reminder_type', 'trigger', 'status']
    search_fields = ['recipient_name', 'recipient_phone']
    readonly_fields = ['created_at']

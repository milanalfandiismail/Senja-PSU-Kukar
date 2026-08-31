from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('', views.reports_index, name='index'),
    path('export/houses/', views.export_houses, name='export-houses'),
    path('export/workorders/', views.export_workorders, name='export-workorders'),
    path('export/schedules/', views.export_schedules, name='export-schedules'),
    path('export/invoices/', views.export_invoices, name='export-invoices'),
    path('export/payments/', views.export_payments, name='export-payments'),
    path('export/employees/', views.export_employees, name='export-employees'),
    path('export/audit-logs/', views.export_audit_logs, name='export-audit-logs'),
]

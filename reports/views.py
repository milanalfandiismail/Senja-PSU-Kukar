from django.shortcuts import render
from django.db.models import Count, Q, Sum
from django.utils import timezone
from core.permissions import staff_required, admin_required
from core.models import House, SepticTank, AuditLog
from scheduling.models import WorkOrder, ServiceSchedule
from billing.models import Invoice, Payment, ServicePeriod
from employees.models import Employee
from .exporters import (
    export_houses_csv,
    export_workorders_csv,
    export_schedules_csv,
    export_invoices_csv,
    export_payments_csv,
    export_employees_csv,
    export_audit_logs_csv,
)


@staff_required
def reports_index(request):
    """Pusat Rekap Laporan & Penarikan Data (Export Center)."""
    user = request.user
    today = timezone.now().date()
    
    # Stats overview
    stats = {
        'total_houses': House.objects.count(),
        'total_workorders': WorkOrder.objects.count(),
        'completed_workorders': WorkOrder.objects.filter(status='VERIFIED').count(),
        'total_schedules': ServiceSchedule.objects.count(),
    }
    
    if user.role == 'ADMIN':
        stats.update({
            'total_invoices': Invoice.objects.count(),
            'unpaid_invoices': Invoice.objects.filter(status__in=['UNPAID', 'OVERDUE']).count(),
            'paid_invoices': Invoice.objects.filter(status='PAID').count(),
            'total_payments': Payment.objects.filter(status='VERIFIED').count(),
            'total_employees': Employee.objects.filter(status='ACTIVE').count(),
            'total_audit_logs': AuditLog.objects.count(),
        })
        
    unique_areas = House.objects.values('rt', 'rw').distinct().order_by('rt', 'rw')
    employees = Employee.objects.filter(status='ACTIVE').order_by('name')

    return render(request, 'reports/index.html', {
        'stats': stats,
        'unique_areas': unique_areas,
        'employees': employees,
        'today': today,
        'title': 'Pusat Laporan & Export Data',
    })


@staff_required
def export_houses(request):
    """Export data rumah & septic tank ke CSV."""
    qs = House.objects.select_related('septic_tank').order_by('rt', 'rw', 'address')
    
    q = request.GET.get('q', '').strip()
    if q:
        qs = qs.filter(
            Q(address__icontains=q) |
            Q(head_of_family__icontains=q) |
            Q(nik__icontains=q) |
            Q(phone__icontains=q)
        )
        
    area = request.GET.get('area', '').strip()
    if area and '/' in area:
        try:
            rt_val, rw_val = area.split('/')
            qs = qs.filter(rt=rt_val, rw=rw_val)
        except ValueError:
            pass
            
    verification_status = request.GET.get('verification_status', '').strip()
    if verification_status:
        qs = qs.filter(verification_status=verification_status)
        
    start_date = request.GET.get('start_date', '').strip()
    if start_date:
        qs = qs.filter(created_at__date__gte=start_date)
        
    end_date = request.GET.get('end_date', '').strip()
    if end_date:
        qs = qs.filter(created_at__date__lte=end_date)
        
    return export_houses_csv(qs)


@staff_required
def export_workorders(request):
    """Export data work order ke CSV."""
    qs = WorkOrder.objects.select_related(
        'schedule__service_period__septic_tank__house',
        'schedule__service_period__service_plan',
        'employee',
        'verified_by',
    ).order_by('-created_at')
    
    # Petugas hanya mengekspor tugasnya jika diminta atau default ke tugasnya jika bukan admin
    if request.user.role == 'EMPLOYEE' and hasattr(request.user, 'employee'):
        emp_filter = request.GET.get('employee', '')
        if emp_filter == 'me' or not request.user.is_superuser:
            qs = qs.filter(employee=request.user.employee)
    else:
        emp_id = request.GET.get('employee', '').strip()
        if emp_id:
            qs = qs.filter(employee_id=emp_id)
            
    status = request.GET.get('status', '').strip()
    if status:
        qs = qs.filter(status=status)
        
    start_date = request.GET.get('start_date', '').strip()
    if start_date:
        qs = qs.filter(schedule__scheduled_date__gte=start_date)
        
    end_date = request.GET.get('end_date', '').strip()
    if end_date:
        qs = qs.filter(schedule__scheduled_date__lte=end_date)
        
    return export_workorders_csv(qs)


@staff_required
def export_schedules(request):
    """Export jadwal penyedotan ke CSV."""
    qs = ServiceSchedule.objects.select_related(
        'service_period__septic_tank__house',
        'service_period__service_plan',
        'work_order__employee',
    ).order_by('scheduled_date')
    
    status = request.GET.get('status', '').strip()
    if status:
        qs = qs.filter(status=status)
        
    start_date = request.GET.get('start_date', '').strip()
    if start_date:
        qs = qs.filter(scheduled_date__gte=start_date)
        
    end_date = request.GET.get('end_date', '').strip()
    if end_date:
        qs = qs.filter(scheduled_date__lte=end_date)
        
    return export_schedules_csv(qs)


@admin_required
def export_invoices(request):
    """Export data invoice/tagihan ke CSV (Khusus Admin)."""
    qs = Invoice.objects.select_related(
        'service_period__septic_tank__house',
        'service_period__service_plan',
    ).order_by('-period_start')
    
    q = request.GET.get('q', '').strip()
    if q:
        qs = qs.filter(
            Q(invoice_number__icontains=q) |
            Q(service_period__septic_tank__house__head_of_family__icontains=q) |
            Q(service_period__septic_tank__house__nik__icontains=q) |
            Q(service_period__septic_tank__house__phone__icontains=q)
        )
        
    status = request.GET.get('status', '').strip()
    if status:
        qs = qs.filter(status=status)
        
    start_date = request.GET.get('start_date', '').strip()
    if start_date:
        qs = qs.filter(due_date__gte=start_date)
        
    end_date = request.GET.get('end_date', '').strip()
    if end_date:
        qs = qs.filter(due_date__lte=end_date)
        
    return export_invoices_csv(qs)


@admin_required
def export_payments(request):
    """Export data pembayaran ke CSV (Khusus Admin)."""
    qs = Payment.objects.select_related(
        'invoice__service_period__septic_tank__house',
        'invoice__service_period__service_plan',
        'service_plan',
        'user',
    ).order_by('-paid_at')
    
    status = request.GET.get('status', '').strip()
    if status:
        qs = qs.filter(status=status)
        
    method = request.GET.get('payment_method', '').strip()
    if method:
        qs = qs.filter(payment_method=method)
        
    start_date = request.GET.get('start_date', '').strip()
    if start_date:
        qs = qs.filter(paid_at__date__gte=start_date)
        
    end_date = request.GET.get('end_date', '').strip()
    if end_date:
        qs = qs.filter(paid_at__date__lte=end_date)
        
    return export_payments_csv(qs)


@admin_required
def export_employees(request):
    """Export data petugas ke CSV (Khusus Admin)."""
    qs = Employee.objects.annotate(
        total_wo=Count('work_orders'),
        verified_wo=Count('work_orders', filter=Q(work_orders__status='VERIFIED')),
        submitted_wo=Count('work_orders', filter=Q(work_orders__status='SUBMITTED')),
        rejected_wo=Count('work_orders', filter=Q(work_orders__status='REJECTED')),
    ).select_related('user').order_by('employee_code')
    
    status = request.GET.get('status', '').strip()
    if status:
        qs = qs.filter(status=status)
        
    role = request.GET.get('employee_role', '').strip()
    if role:
        qs = qs.filter(employee_role=role)
        
    return export_employees_csv(qs)


@admin_required
def export_audit_logs(request):
    """Export log audit ke CSV (Khusus Admin)."""
    qs = AuditLog.objects.select_related('user').order_by('-created_at')
    
    action = request.GET.get('action', '').strip()
    if action:
        qs = qs.filter(action=action)
        
    username = request.GET.get('username', '').strip()
    if username:
        qs = qs.filter(user__username__icontains=username)
        
    start_date = request.GET.get('start_date', '').strip()
    if start_date:
        qs = qs.filter(created_at__date__gte=start_date)
        
    end_date = request.GET.get('end_date', '').strip()
    if end_date:
        qs = qs.filter(created_at__date__lte=end_date)
        
    return export_audit_logs_csv(qs)

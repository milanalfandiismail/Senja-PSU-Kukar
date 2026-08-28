from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone
from datetime import timedelta
from django.db.models import Sum

from core.models import House, SepticTank
from billing.models import ServicePeriod, Invoice, Payment
from scheduling.models import ServiceSchedule, WorkOrder
from billing.services import get_due_soon_periods, update_all_service_statuses, update_overdue_invoices

@login_required
def dashboard_index(request):
    """Routing dashboard berdasarkan peran pengguna (Admin, Staff, Customer)."""
    
    # ── 1. CUSTOMER DASHBOARD ──────────────────────────────────────────────────
    if request.user.role == 'CUSTOMER':
        house = House.objects.filter(user=request.user).select_related('septic_tank').first()
        periods = []
        invoices = []
        unpaid_invoices_count = 0
        remaining_amount = 0
        active_period = None
        upcoming_schedules = []
        
        if house and hasattr(house, 'septic_tank'):
            septic_tank = house.septic_tank
            periods = septic_tank.service_periods.select_related('service_plan').order_by('-start_date')
            active_period = periods.filter(service_status__in=['UPCOMING', 'ASSIGNED', 'IN_PROGRESS']).first()
            
            invoices = Invoice.objects.filter(
                service_period__septic_tank=septic_tank
            ).order_by('-due_date')
            
            unpaid_invoices_count = invoices.filter(status__in=['UNPAID', 'OVERDUE']).count()
            remaining_amount = invoices.filter(status__in=['UNPAID', 'OVERDUE']).aggregate(total=Sum('amount'))['total'] or 0
            
            upcoming_schedules = ServiceSchedule.objects.filter(
                service_period__septic_tank=septic_tank,
                scheduled_date__gte=timezone.now().date(),
                status__in=['PENDING', 'SCHEDULED']
            ).order_by('scheduled_date')
            
        from django.conf import settings
        whatsapp_number = getattr(settings, 'ADMIN_WHATSAPP_NUMBER', '6281234567890')
        payments = Payment.objects.filter(user=request.user).select_related('invoice', 'service_plan').order_by('-paid_at')

        return render(request, 'dashboard/customer_dashboard.html', {
            'house': house,
            'periods': periods,
            'invoices': invoices[:12],  # Tampilkan 12 tagihan terakhir
            'unpaid_count': unpaid_invoices_count,
            'remaining_amount': remaining_amount,
            'active_period': active_period,
            'upcoming_schedules': upcoming_schedules,
            'today': timezone.now().date(),
            'whatsapp_number': whatsapp_number,
            'payments': payments[:10],
        })
        
    # ── 2. STAFF DASHBOARD ─────────────────────────────────────────────────────
    elif request.user.role == 'EMPLOYEE':
        # Get associated Employee profile
        employee = getattr(request.user, 'employee', None)
        
        work_orders = WorkOrder.objects.none()
        assigned_wos = []
        submitted_wos = []
        stats = {
            'assigned': 0,
            'in_progress': 0,
            'submitted': 0,
            'verified': 0,
            'rejected': 0,
            'total': 0
        }
        
        if employee:
            work_orders = WorkOrder.objects.filter(employee=employee).select_related(
                'schedule__service_period__septic_tank__house'
            )
            
            stats['assigned'] = work_orders.filter(status='ASSIGNED').count()
            stats['in_progress'] = work_orders.filter(status='IN_PROGRESS').count()
            stats['submitted'] = work_orders.filter(status='SUBMITTED').count()
            stats['verified'] = work_orders.filter(status='VERIFIED').count()
            stats['rejected'] = work_orders.filter(status='REJECTED').count()
            stats['total'] = work_orders.count()
            
            # Active tasks: Assigned, In Progress, Rejected
            assigned_wos = work_orders.filter(status__in=['ASSIGNED', 'IN_PROGRESS', 'REJECTED']).order_by('schedule__scheduled_date')
            # Submitted & Finished tasks
            submitted_wos = work_orders.filter(status__in=['SUBMITTED', 'VERIFIED']).order_by('-submitted_at')
            
        return render(request, 'dashboard/staff_dashboard.html', {
            'employee': employee,
            'assigned_wos': assigned_wos,
            'submitted_wos': submitted_wos[:10],
            'stats': stats,
            'today': timezone.now().date(),
        })
        
    # ── 3. ADMIN DASHBOARD ─────────────────────────────────────────────────────
    else:
        # Update statuses on each dashboard load
        update_overdue_invoices()
        update_all_service_statuses()

        today = timezone.now().date()
        this_month_start = today.replace(day=1)

        total_houses = House.objects.filter(status='ACTIVE').count()
        total_customers = total_houses
        total_septic_tanks = SepticTank.objects.count()
        active_periods = ServicePeriod.objects.filter(status='ACTIVE').count()

        invoices_this_month = Invoice.objects.filter(
            period_start__gte=this_month_start,
            period_start__lt=this_month_start.replace(month=this_month_start.month % 12 + 1)
            if this_month_start.month < 12
            else this_month_start.replace(year=this_month_start.year + 1, month=1)
        )
        paid_this_month = invoices_this_month.filter(status='PAID').count()
        unpaid_this_month = invoices_this_month.filter(status__in=['UNPAID', 'OVERDUE']).count()
        total_invoices_month = invoices_this_month.count()

        overdue_invoices = Invoice.objects.filter(
            status='OVERDUE'
        ).select_related(
            'service_period__septic_tank__house'
        ).order_by('due_date')[:10]

        due_soon = get_due_soon_periods(180)[:10]

        # Submitted work orders needing verification
        submitted_wos = WorkOrder.objects.filter(status='SUBMITTED').select_related(
            'schedule__service_period__septic_tank__house',
            'employee',
        ).order_by('-submitted_at')

        # Recent work orders in other statuses
        recent_workorders = WorkOrder.objects.exclude(status='SUBMITTED').select_related(
            'schedule__service_period__septic_tank__house',
            'employee',
        ).order_by('-created_at')[:5]

        upcoming_schedules = ServiceSchedule.objects.filter(
            scheduled_date__gte=today,
            scheduled_date__lte=today + timedelta(days=7),
            status__in=['PENDING', 'SCHEDULED'],
        ).select_related(
            'service_period__septic_tank__house',
        ).order_by('scheduled_date')[:5]

        return render(request, 'dashboard/admin_dashboard.html', {
            'total_customers': total_customers,
            'total_houses': total_houses,
            'total_septic_tanks': total_septic_tanks,
            'active_periods': active_periods,
            'paid_this_month': paid_this_month,
            'unpaid_this_month': unpaid_this_month,
            'total_invoices_month': total_invoices_month,
            'overdue_invoices': overdue_invoices,
            'due_soon': due_soon,
            'submitted_wos': submitted_wos,
            'recent_workorders': recent_workorders,
            'upcoming_schedules': upcoming_schedules,
            'today': today,
        })

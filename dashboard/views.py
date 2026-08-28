from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone
from datetime import timedelta

from core.models import Customer, House, SepticTank
from billing.models import ServicePeriod, Invoice, Payment
from scheduling.models import ServiceSchedule, WorkOrder
from billing.services import get_due_soon_periods, update_all_service_statuses, update_overdue_invoices


@login_required
def dashboard_index(request):
    """Dashboard utama — ringkasan semua data penting."""
    # Update statuses on each dashboard load (lightweight for MVP)
    update_overdue_invoices()
    update_all_service_statuses()

    today = timezone.now().date()
    this_month_start = today.replace(day=1)

    # Statistik utama
    total_customers = Customer.objects.filter(status='ACTIVE').count()
    total_houses = House.objects.filter(status='ACTIVE').count()
    total_septic_tanks = SepticTank.objects.count()
    active_periods = ServicePeriod.objects.filter(status='ACTIVE').count()

    # Pembayaran bulan ini
    invoices_this_month = Invoice.objects.filter(
        period_start__gte=this_month_start,
        period_start__lt=this_month_start.replace(month=this_month_start.month % 12 + 1)
        if this_month_start.month < 12
        else this_month_start.replace(year=this_month_start.year + 1, month=1)
    )
    paid_this_month = invoices_this_month.filter(status='PAID').count()
    unpaid_this_month = invoices_this_month.filter(status__in=['UNPAID', 'OVERDUE']).count()
    total_invoices_month = invoices_this_month.count()

    # Tagihan terlambat
    overdue_invoices = Invoice.objects.filter(
        status='OVERDUE'
    ).select_related(
        'service_period__septic_tank__house__customer'
    ).order_by('due_date')[:10]

    # Periode mendekati jadwal
    due_soon = get_due_soon_periods(180)[:10]

    # Work order terbaru
    recent_workorders = WorkOrder.objects.select_related(
        'schedule__service_period__septic_tank__house__customer',
        'employee',
    ).order_by('-created_at')[:5]

    # Jadwal mendatang (7 hari ke depan)
    upcoming_schedules = ServiceSchedule.objects.filter(
        scheduled_date__gte=today,
        scheduled_date__lte=today + timedelta(days=7),
        status__in=['PENDING', 'SCHEDULED'],
    ).select_related(
        'service_period__septic_tank__house__customer',
    ).order_by('scheduled_date')[:5]

    return render(request, 'dashboard/index.html', {
        'total_customers': total_customers,
        'total_houses': total_houses,
        'total_septic_tanks': total_septic_tanks,
        'active_periods': active_periods,
        'paid_this_month': paid_this_month,
        'unpaid_this_month': unpaid_this_month,
        'total_invoices_month': total_invoices_month,
        'overdue_invoices': overdue_invoices,
        'due_soon': due_soon,
        'recent_workorders': recent_workorders,
        'upcoming_schedules': upcoming_schedules,
        'today': today,
    })

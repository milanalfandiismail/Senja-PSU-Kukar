"""
Billing business logic untuk Senja PSU Kukar.
Mengelola pembuatan invoice, pembayaran, dan kalkulasi status.
"""
import calendar
from datetime import date, timedelta
from dateutil.relativedelta import relativedelta
from decimal import Decimal, ROUND_HALF_UP

from django.db import transaction
from django.utils import timezone

from .models import ServicePeriod, Invoice, Payment


def _next_month_date(d: date, months: int) -> date:
    """Tambah sejumlah bulan ke tanggal d."""
    return d + relativedelta(months=months)


def generate_invoice_number(service_period: ServicePeriod, month_index: int) -> str:
    """
    Format: INV-YYYYMM-XXXX
    Contoh: INV-202601-0001
    """
    period_month = _next_month_date(service_period.start_date, month_index)
    seq = Invoice.objects.filter(
        invoice_number__startswith=f"INV-{period_month.strftime('%Y%m')}"
    ).count() + 1
    return f"INV-{period_month.strftime('%Y%m')}-{seq:04d}"


@transaction.atomic
def generate_invoices(service_period: ServicePeriod) -> list:
    """
    Buat seluruh invoice bulanan untuk sebuah service period.
    Jumlah invoice = service_plan.payment_period (default: 36).
    
    Dipanggil sekali saat ServicePeriod baru dibuat.
    """
    plan = service_period.service_plan
    total_months = plan.payment_period  # 36 bulan
    total_amount = service_period.total_amount

    # Hitung nominal per bulan (dengan pembulatan ke atas untuk bulan terakhir)
    monthly_base = (total_amount / total_months).quantize(
        Decimal('1'), rounding=ROUND_HALF_UP
    )
    # Sisa dikumpulkan di invoice terakhir
    total_from_base = monthly_base * (total_months - 1)
    last_month_amount = total_amount - total_from_base

    invoices = []
    start = service_period.start_date

    for i in range(total_months):
        period_start = _next_month_date(start, i)
        # Akhir bulan
        last_day = calendar.monthrange(period_start.year, period_start.month)[1]
        period_end = period_start.replace(day=last_day)
        due_date = period_start.replace(day=10)  # Jatuh tempo tanggal 10 tiap bulan

        amount = last_month_amount if i == total_months - 1 else monthly_base

        invoice = Invoice(
            service_period=service_period,
            invoice_number=generate_invoice_number(service_period, i),
            period_start=period_start,
            period_end=period_end,
            amount=amount,
            due_date=due_date,
            status='UNPAID',
        )
        invoices.append(invoice)

    Invoice.objects.bulk_create(invoices)
    return invoices


@transaction.atomic
def process_payment(invoice: Invoice, amount: Decimal, method: str,
                    reference: str = '', notes: str = '',
                    verified_by: str = 'Admin') -> Payment:
    """
    Catat pembayaran LUNAS untuk satu invoice.
    Update status invoice dan service period.
    """
    if invoice.status == 'PAID':
        raise ValueError(f"Invoice {invoice.invoice_number} sudah lunas.")

    if amount != invoice.amount:
        raise ValueError(
            f"Jumlah tidak sesuai. Tagihan: Rp{invoice.amount:,.0f}, "
            f"Dibayar: Rp{amount:,.0f}"
        )

    payment = Payment.objects.create(
        invoice=invoice,
        amount=amount,
        payment_method=method,
        reference_number=reference,
        paid_at=timezone.now(),
        verified_by=verified_by,
        status='VERIFIED',
        notes=notes,
    )

    # Update invoice status
    invoice.status = 'PAID'
    invoice.save(update_fields=['status', 'updated_at'])

    # Update service period paid_amount
    service_period = invoice.service_period
    service_period.paid_amount += amount
    service_period.remaining_amount = service_period.total_amount - service_period.paid_amount
    service_period.save(update_fields=['paid_amount', 'remaining_amount', 'updated_at'])

    # Update payment_status
    service_period.update_payment_status()

    return payment


def update_all_service_statuses():
    """
    Panggil setiap hari (via cron/management command) untuk
    memperbarui service_status semua periode aktif.
    """
    active_periods = ServicePeriod.objects.filter(status='ACTIVE').exclude(
        service_status__in=['SCHEDULED', 'COMPLETED']
    )
    for period in active_periods:
        period.update_service_status()


def update_overdue_invoices():
    """
    Tandai invoice UNPAID yang sudah melewati due_date sebagai OVERDUE.
    """
    today = timezone.now().date()
    Invoice.objects.filter(
        status='UNPAID',
        due_date__lt=today
    ).update(status='OVERDUE')


def get_due_soon_periods(days_threshold: int = 180):
    """Ambil service periods yang mendekati jadwal penyedotan."""
    today = timezone.now().date()
    cutoff = today + timedelta(days=days_threshold)
    return ServicePeriod.objects.filter(
        status='ACTIVE',
        service_due_date__lte=cutoff,
        service_due_date__gte=today,
        service_status__in=['DUE_SOON', 'DUE'],
    ).select_related(
        'septic_tank__house__customer',
        'septic_tank__house__area',
        'service_plan',
    ).order_by('service_due_date')

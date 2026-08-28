import uuid
from decimal import Decimal
from django.db import models
from django.utils import timezone
from core.models import SepticTank


class ServicePlan(models.Model):
    """
    Paket tarif layanan penyedotan.
    Contoh: Sedot Tinja Reguler — Rp360.000 / 36 bulan — Rp10.000/bulan
    """
    STATUS_CHOICES = [
        ('ACTIVE', 'Aktif'),
        ('INACTIVE', 'Tidak Aktif'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    plan_code = models.CharField(max_length=20, unique=True, verbose_name='Kode Paket')
    plan_name = models.CharField(max_length=100, verbose_name='Nama Paket')
    total_amount = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name='Total Biaya (Rp)'
    )
    service_interval = models.PositiveIntegerField(
        default=3, verbose_name='Interval Layanan'
    )
    service_interval_unit = models.CharField(
        max_length=10, default='YEAR', verbose_name='Satuan Interval'
    )
    payment_period = models.PositiveIntegerField(
        default=36, verbose_name='Periode Pembayaran (Bulan)'
    )
    payment_frequency = models.CharField(
        max_length=20, default='MONTHLY', verbose_name='Frekuensi Pembayaran'
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='ACTIVE',
        verbose_name='Status'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Paket Layanan'
        verbose_name_plural = 'Paket Layanan'
        ordering = ['plan_name']

    def __str__(self):
        return f"{self.plan_code} — {self.plan_name}"

    @property
    def monthly_amount(self):
        """Hitung pembayaran per bulan."""
        if self.payment_period:
            return round(self.total_amount / self.payment_period, 2)
        return Decimal('0')


class ServicePeriod(models.Model):
    """
    Periode layanan 3 tahunan untuk satu septic tank.
    Menghubungkan pembayaran bulanan dengan jadwal penyedotan.
    """
    PAYMENT_STATUS_CHOICES = [
        ('UNPAID', 'Belum Bayar'),
        ('PARTIAL', 'Sebagian'),
        ('PAID', 'Lunas'),
        ('OVERDUE', 'Terlambat'),
    ]
    SERVICE_STATUS_CHOICES = [
        ('UPCOMING', 'Akan Datang'),
        ('DUE_SOON', 'Segera Jatuh Tempo'),
        ('DUE', 'Jatuh Tempo'),
        ('SCHEDULED', 'Terjadwal'),
        ('COMPLETED', 'Selesai'),
        ('OVERDUE', 'Melewati Batas'),
    ]
    STATUS_CHOICES = [
        ('ACTIVE', 'Aktif'),
        ('CLOSED', 'Ditutup'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    septic_tank = models.ForeignKey(
        SepticTank, on_delete=models.PROTECT, related_name='service_periods',
        verbose_name='Septic Tank'
    )
    service_plan = models.ForeignKey(
        ServicePlan, on_delete=models.PROTECT, related_name='service_periods',
        verbose_name='Paket Layanan'
    )
    start_date = models.DateField(verbose_name='Tanggal Mulai')
    end_date = models.DateField(verbose_name='Tanggal Selesai')
    service_due_date = models.DateField(verbose_name='Jadwal Penyedotan')
    total_amount = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name='Total Biaya'
    )
    paid_amount = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal('0'),
        verbose_name='Total Terbayar'
    )
    remaining_amount = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name='Sisa Tagihan'
    )
    payment_status = models.CharField(
        max_length=20, choices=PAYMENT_STATUS_CHOICES, default='UNPAID',
        verbose_name='Status Pembayaran'
    )
    service_status = models.CharField(
        max_length=20, choices=SERVICE_STATUS_CHOICES, default='UPCOMING',
        verbose_name='Status Layanan'
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='ACTIVE',
        verbose_name='Status Periode'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Periode Layanan'
        verbose_name_plural = 'Periode Layanan'
        ordering = ['-start_date']

    def __str__(self):
        return (
            f"{self.septic_tank.house.address} | "
            f"{self.start_date.year}–{self.end_date.year}"
        )

    def save(self, *args, **kwargs):
        self.remaining_amount = self.total_amount - self.paid_amount
        super().save(*args, **kwargs)

    def update_payment_status(self):
        """Update payment_status berdasarkan paid_amount."""
        today = timezone.now().date()
        if self.paid_amount <= 0:
            # Cek apakah ada invoice overdue
            overdue = self.invoices.filter(
                status='UNPAID', due_date__lt=today
            ).exists()
            self.payment_status = 'OVERDUE' if overdue else 'UNPAID'
        elif self.paid_amount >= self.total_amount:
            self.payment_status = 'PAID'
        else:
            self.payment_status = 'PARTIAL'
        self.save()

    def update_service_status(self):
        """Update service_status berdasarkan tanggal hari ini."""
        today = timezone.now().date()
        due = self.service_due_date
        delta = (due - today).days

        if self.service_status in ('SCHEDULED', 'COMPLETED'):
            return  # Tidak ubah jika sudah dijadwalkan/selesai

        if delta < 0:
            self.service_status = 'OVERDUE'
        elif delta <= 30:
            self.service_status = 'DUE'
        elif delta <= 90:
            self.service_status = 'DUE_SOON'
        elif delta <= 180:
            self.service_status = 'DUE_SOON'
        else:
            self.service_status = 'UPCOMING'
        self.save()


class Invoice(models.Model):
    """Tagihan bulanan yang dihasilkan dari service period."""
    STATUS_CHOICES = [
        ('UNPAID', 'Belum Bayar'),
        ('PAID', 'Lunas'),
        ('OVERDUE', 'Terlambat'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    service_period = models.ForeignKey(
        ServicePeriod, on_delete=models.CASCADE, related_name='invoices',
        verbose_name='Periode Layanan'
    )
    invoice_number = models.CharField(
        max_length=30, unique=True, verbose_name='Nomor Invoice'
    )
    period_start = models.DateField(verbose_name='Periode Mulai')
    period_end = models.DateField(verbose_name='Periode Selesai')
    amount = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name='Jumlah Tagihan (Rp)'
    )
    due_date = models.DateField(verbose_name='Jatuh Tempo')
    status = models.CharField(
        max_length=10, choices=STATUS_CHOICES, default='UNPAID',
        verbose_name='Status'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Invoice'
        verbose_name_plural = 'Invoice'
        ordering = ['period_start']

    def __str__(self):
        return f"{self.invoice_number} — {self.get_status_display()}"


class Payment(models.Model):
    """Catatan pembayaran per invoice."""
    METHOD_CHOICES = [
        ('CASH', 'Tunai'),
        ('TRANSFER', 'Transfer Bank'),
        ('QRIS', 'QRIS'),
        ('OTHER', 'Lainnya'),
    ]
    STATUS_CHOICES = [
        ('PENDING', 'Menunggu Verifikasi'),
        ('VERIFIED', 'Terverifikasi'),
        ('REJECTED', 'Ditolak'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    invoice = models.ForeignKey(
        Invoice, on_delete=models.PROTECT, related_name='payments',
        verbose_name='Invoice'
    )
    amount = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name='Jumlah Dibayar (Rp)'
    )
    payment_method = models.CharField(
        max_length=20, choices=METHOD_CHOICES, default='CASH',
        verbose_name='Metode Pembayaran'
    )
    reference_number = models.CharField(
        max_length=100, blank=True, verbose_name='Nomor Referensi'
    )
    paid_at = models.DateTimeField(
        default=timezone.now, verbose_name='Waktu Pembayaran'
    )
    verified_by = models.CharField(
        max_length=100, blank=True, verbose_name='Diverifikasi Oleh'
    )
    proof_image = models.ImageField(
        upload_to='payments/', null=True, blank=True, verbose_name='Bukti Pembayaran'
    )
    user = models.ForeignKey(
        'core.User', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='payments', verbose_name='Pengguna'
    )
    service_plan = models.ForeignKey(
        ServicePlan, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='payments', verbose_name='Paket Layanan'
    )
    rejection_reason = models.TextField(blank=True, verbose_name='Alasan Penolakan')
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='PENDING',
        verbose_name='Status'
    )
    notes = models.TextField(blank=True, verbose_name='Catatan')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Pembayaran'
        verbose_name_plural = 'Pembayaran'
        ordering = ['-paid_at']

    def __str__(self):
        return (
            f"Bayar {self.invoice.invoice_number} — "
            f"Rp{self.amount:,.0f} — {self.get_status_display()}"
        )

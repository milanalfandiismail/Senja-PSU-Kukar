import uuid
from django.db import models
from django.utils import timezone
from billing.models import ServicePeriod
from employees.models import Employee
from core.models import User


class ServiceSchedule(models.Model):
    """Jadwal penyedotan untuk satu periode layanan."""
    STATUS_CHOICES = [
        ('PENDING', 'Menunggu'),
        ('SCHEDULED', 'Terjadwal'),
        ('RESCHEDULED', 'Dijadwal Ulang'),
        ('COMPLETED', 'Selesai'),
        ('CANCELLED', 'Dibatalkan'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    service_period = models.OneToOneField(
        ServicePeriod, on_delete=models.CASCADE, related_name='service_schedule',
        verbose_name='Periode Layanan'
    )
    scheduled_date = models.DateField(verbose_name='Tanggal Jadwal')
    scheduled_time = models.TimeField(null=True, blank=True, verbose_name='Waktu Jadwal')
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='PENDING',
        verbose_name='Status'
    )
    notes = models.TextField(blank=True, verbose_name='Catatan')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Jadwal Penyedotan'
        verbose_name_plural = 'Jadwal Penyedotan'
        ordering = ['scheduled_date']

    def __str__(self):
        return (
            f"Jadwal {self.scheduled_date} — "
            f"{self.service_period.septic_tank.house.address}"
        )


class WorkOrder(models.Model):
    """Perintah kerja penyedotan yang diberikan kepada petugas."""
    STATUS_CHOICES = [
        ('ASSIGNED', 'Ditugaskan'),
        ('IN_PROGRESS', 'Sedang Dikerjakan'),
        ('SUBMITTED', 'Menunggu Verifikasi'),
        ('VERIFIED', 'Selesai Diverifikasi'),
        ('REJECTED', 'Ditolak'),
        ('CANCELLED', 'Dibatalkan'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    schedule = models.OneToOneField(
        ServiceSchedule, on_delete=models.CASCADE, related_name='work_order',
        verbose_name='Jadwal'
    )
    employee = models.ForeignKey(
        Employee, on_delete=models.PROTECT, related_name='work_orders',
        verbose_name='Petugas'
    )
    wo_number = models.CharField(
        max_length=30, unique=True, verbose_name='Nomor Work Order'
    )
    start_time = models.DateTimeField(null=True, blank=True, verbose_name='Mulai')
    end_time = models.DateTimeField(null=True, blank=True, verbose_name='Selesai')
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='ASSIGNED',
        verbose_name='Status'
    )
    volume_m3 = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True,
        verbose_name='Volume Tinja (m³)'
    )
    notes = models.TextField(blank=True, verbose_name='Catatan')
    submitted_at = models.DateTimeField(null=True, blank=True, verbose_name='Waktu Pengajuan')
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='verified_workorders')
    verified_at = models.DateTimeField(null=True, blank=True, verbose_name='Waktu Verifikasi')
    rejection_reason = models.TextField(blank=True, verbose_name='Alasan Penolakan')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Work Order'
        verbose_name_plural = 'Work Order'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.wo_number} — {self.get_status_display()}"


class ServiceEvidence(models.Model):
    """Bukti pelaksanaan penyedotan (foto, GPS, tanda tangan)."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    work_order = models.OneToOneField(
        WorkOrder, on_delete=models.CASCADE, related_name='service_evidence',
        verbose_name='Work Order'
    )
    photo_before = models.ImageField(
        upload_to='evidence/before/', null=True, blank=True,
        verbose_name='Foto Sebelum'
    )
    photo_during = models.ImageField(
        upload_to='evidence/during/', null=True, blank=True,
        verbose_name='Foto Saat Pengerjaan'
    )
    photo_after = models.ImageField(
        upload_to='evidence/after/', null=True, blank=True,
        verbose_name='Foto Sesudah'
    )
    signature = models.ImageField(
        upload_to='evidence/signatures/', null=True, blank=True,
        verbose_name='Tanda Tangan'
    )
    latitude = models.DecimalField(
        max_digits=10, decimal_places=7, null=True, blank=True,
        verbose_name='Latitude'
    )
    longitude = models.DecimalField(
        max_digits=10, decimal_places=7, null=True, blank=True,
        verbose_name='Longitude'
    )
    recorded_at = models.DateTimeField(
        default=timezone.now, verbose_name='Waktu Pencatatan'
    )
    notes = models.TextField(blank=True, verbose_name='Catatan Petugas')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Bukti Layanan'
        verbose_name_plural = 'Bukti Layanan'

    def __str__(self):
        return f"Bukti — {self.work_order.wo_number}"

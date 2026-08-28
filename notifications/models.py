import uuid
from django.db import models
from django.utils import timezone


class ReminderLog(models.Model):
    """Log pengiriman reminder kepada masyarakat."""
    TYPE_CHOICES = [
        ('PAYMENT', 'Pembayaran'),
        ('SERVICE', 'Penyedotan'),
    ]
    TRIGGER_CHOICES = [
        ('H7', 'H-7'),
        ('H1', 'H-1'),
        ('DUE', 'Jatuh Tempo'),
        ('OVERDUE', 'Terlambat'),
        ('6M', '6 Bulan Sebelum'),
        ('3M', '3 Bulan Sebelum'),
        ('1M', '1 Bulan Sebelum'),
    ]
    STATUS_CHOICES = [
        ('SENT', 'Terkirim'),
        ('FAILED', 'Gagal'),
        ('PENDING', 'Menunggu'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reminder_type = models.CharField(
        max_length=20, choices=TYPE_CHOICES, verbose_name='Tipe Reminder'
    )
    trigger = models.CharField(
        max_length=10, choices=TRIGGER_CHOICES, verbose_name='Trigger'
    )
    # Generic reference (bisa ke invoice atau service_period)
    target_id = models.UUIDField(verbose_name='ID Target')
    target_model = models.CharField(max_length=50, verbose_name='Model Target')
    recipient_name = models.CharField(max_length=150, verbose_name='Nama Penerima')
    recipient_phone = models.CharField(max_length=20, blank=True)
    message = models.TextField(verbose_name='Pesan')
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='PENDING',
        verbose_name='Status'
    )
    sent_at = models.DateTimeField(null=True, blank=True, verbose_name='Waktu Kirim')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Log Reminder'
        verbose_name_plural = 'Log Reminder'
        ordering = ['-created_at']

    def __str__(self):
        return (
            f"[{self.get_reminder_type_display()}] {self.recipient_name} "
            f"— {self.get_trigger_display()}"
        )

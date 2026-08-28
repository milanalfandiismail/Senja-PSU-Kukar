import uuid
from django.db import models
from core.models import User


class Employee(models.Model):
    """Data petugas lapangan dan koordinator."""
    ROLE_CHOICES = [
        ('FIELD', 'Petugas Lapangan'),
        ('COORDINATOR', 'Koordinator'),
        ('DRIVER', 'Driver'),
    ]
    STATUS_CHOICES = [
        ('ACTIVE', 'Aktif'),
        ('INACTIVE', 'Tidak Aktif'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='employee', verbose_name='Akun Pengguna'
    )
    name = models.CharField(max_length=150, verbose_name='Nama Lengkap')
    employee_code = models.CharField(max_length=20, unique=True, null=True, blank=True, verbose_name='ID Petugas')
    phone = models.CharField(max_length=20, verbose_name='No. Telepon')
    employee_role = models.CharField(
        max_length=20, choices=ROLE_CHOICES, default='FIELD',
        verbose_name='Jabatan'
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='ACTIVE',
        verbose_name='Status'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Petugas'
        verbose_name_plural = 'Petugas'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.get_employee_role_display()})"

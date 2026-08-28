import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom user model dengan role-based access."""
    ROLE_CHOICES = [
        ('ADMIN', 'Admin'),
        ('CUSTOMER', 'Masyarakat'),
        ('EMPLOYEE', 'Petugas'),
        ('COORDINATOR', 'Koordinator'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='CUSTOMER')
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Pengguna'
        verbose_name_plural = 'Pengguna'

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    @property
    def is_admin(self):
        return self.role == 'ADMIN'

    @property
    def is_coordinator(self):
        return self.role == 'COORDINATOR'

    @property
    def is_field_employee(self):
        return self.role == 'EMPLOYEE'

    @property
    def is_customer_user(self):
        return self.role == 'CUSTOMER'


class Area(models.Model):
    """Wilayah RT/RW dalam satu kelurahan."""
    STATUS_CHOICES = [
        ('ACTIVE', 'Aktif'),
        ('INACTIVE', 'Tidak Aktif'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    kelurahan = models.CharField(max_length=100, verbose_name='Kelurahan')
    rt = models.CharField(max_length=10, verbose_name='RT')
    rw = models.CharField(max_length=10, verbose_name='RW')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ACTIVE')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Wilayah'
        verbose_name_plural = 'Wilayah'
        ordering = ['kelurahan', 'rw', 'rt']
        unique_together = ['kelurahan', 'rt', 'rw']

    def __str__(self):
        return f"{self.kelurahan} — RT {self.rt}/RW {self.rw}"


class Customer(models.Model):
    """Data masyarakat pemilik/pengguna rumah."""
    STATUS_CHOICES = [
        ('ACTIVE', 'Aktif'),
        ('INACTIVE', 'Tidak Aktif'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='customer', verbose_name='Akun Pengguna'
    )
    nik = models.CharField(max_length=16, unique=True, verbose_name='NIK')
    name = models.CharField(max_length=150, verbose_name='Nama Lengkap')
    phone = models.CharField(max_length=20, verbose_name='No. Telepon')
    email = models.EmailField(blank=True, verbose_name='Email')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ACTIVE')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Masyarakat'
        verbose_name_plural = 'Masyarakat'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.nik})"


class House(models.Model):
    """Data rumah yang terdaftar dalam sistem (terpadu dengan data masyarakat & wilayah)."""
    STATUS_CHOICES = [
        ('ACTIVE', 'Aktif'),
        ('INACTIVE', 'Tidak Aktif'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Relasi lama (sementara dibuat nullable untuk migrasi/stubs kompatibilitas)
    customer = models.ForeignKey(
        Customer, on_delete=models.PROTECT, related_name='houses',
        verbose_name='Pemilik (Deprecated)', null=True, blank=True
    )
    area = models.ForeignKey(
        Area, on_delete=models.PROTECT, related_name='houses',
        verbose_name='Wilayah RT/RW (Deprecated)', null=True, blank=True
    )

    # Identitas Kepala Keluarga / Warga
    head_of_family = models.CharField(max_length=150, verbose_name='Nama Kepala Keluarga / Pemilik', default='')
    family_name = models.CharField(max_length=150, blank=True, verbose_name='Nama Keluarga', default='')
    nik = models.CharField(max_length=16, blank=True, verbose_name='NIK Kepala Keluarga', default='')
    phone = models.CharField(max_length=20, verbose_name='No. Telepon / WhatsApp', default='')
    email = models.EmailField(blank=True, verbose_name='Email', default='')
    user = models.OneToOneField(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='house', verbose_name='Akun Pengguna'
    )

    # Lokasi & Wilayah Administratif
    house_number = models.CharField(max_length=20, blank=True, verbose_name='No. Rumah', default='')
    address = models.TextField(verbose_name='Alamat Lengkap')
    rt = models.CharField(max_length=10, verbose_name='RT', default='01')
    rw = models.CharField(max_length=10, verbose_name='RW', default='01')
    kelurahan = models.CharField(max_length=100, default='Kelurahan Panji', verbose_name='Kelurahan / Desa')
    kecamatan = models.CharField(max_length=100, default='Tenggarong', verbose_name='Kecamatan')
    kabupaten = models.CharField(max_length=100, default='Kabupaten Kutai Kartanegara', verbose_name='Kabupaten / Kota')
    provinsi = models.CharField(max_length=100, default='Kalimantan Timur', verbose_name='Provinsi')

    latitude = models.DecimalField(
        max_digits=10, decimal_places=7, null=True, blank=True,
        verbose_name='Latitude'
    )
    longitude = models.DecimalField(
        max_digits=10, decimal_places=7, null=True, blank=True,
        verbose_name='Longitude'
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ACTIVE')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Rumah'
        verbose_name_plural = 'Rumah'
        ordering = ['rt', 'rw', 'address']

    def __str__(self):
        return f"{self.address} ({self.area_display})"

    @property
    def area_display(self):
        return f"RT {self.rt}/RW {self.rw}, {self.kelurahan}"

    @property
    def full_address_display(self):
        return f"{self.address}, RT {self.rt}/RW {self.rw}, {self.kelurahan}, {self.kecamatan}"

    @property
    def owner_display(self):
        if self.nik:
            return f"{self.head_of_family} ({self.nik})"
        return self.head_of_family

    @property
    def has_septic_tank(self):
        return hasattr(self, 'septic_tank')



class SepticTank(models.Model):
    """Data septic tank milik suatu rumah."""
    TANK_TYPE_CHOICES = [
        ('CONVENTIONAL', 'Konvensional'),
        ('BIOFILTER', 'Biofilter'),
        ('OTHER', 'Lainnya'),
    ]
    CONDITION_CHOICES = [
        ('GOOD', 'Baik'),
        ('FAIR', 'Cukup'),
        ('POOR', 'Buruk'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    house = models.OneToOneField(
        House, on_delete=models.CASCADE, related_name='septic_tank',
        verbose_name='Rumah'
    )
    capacity_m3 = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True,
        verbose_name='Kapasitas (m³)'
    )
    tank_type = models.CharField(
        max_length=20, choices=TANK_TYPE_CHOICES, default='CONVENTIONAL',
        verbose_name='Jenis Tangki'
    )
    condition = models.CharField(
        max_length=10, choices=CONDITION_CHOICES, default='GOOD',
        verbose_name='Kondisi'
    )
    construction_year = models.PositiveIntegerField(
        null=True, blank=True, verbose_name='Tahun Pembangunan'
    )
    last_service_date = models.DateField(
        null=True, blank=True, verbose_name='Tanggal Penyedotan Terakhir'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Septic Tank'
        verbose_name_plural = 'Septic Tank'

    def __str__(self):
        return f"ST — {self.house.address}"

# Spec: Sistem Role (RBAC) & Verifikasi Pekerjaan Sedot Tinja

**Tanggal:** 28 Agustus 2026  
**Status:** Proposed / Draft  
**Target Sistem:** Senja PSU Kukar (Sistem Informasi Pembayaran dan Penjadwalan Sedot Tinja — Dinas Perumahan dan Kawasan Permukiman Kabupaten Kutai Kartanegara)

---

## 1. Latar Belakang & Tujuan

Saat ini sistem Senja PSU Kukar telah mengadopsi model terpadu `House` (Rumah/Warga). Namun, alur operasional di lapangan masih memerlukan penegakan sistem hak akses (**Role-Based Access Control / RBAC**) yang ketat dan sistem verifikasi pekerjaan multi-tahap yang menjamin bahwa:

1. **Validasi "Benar-benar Kerja"**:
   Pekerjaan sedot tinja yang dilakukan oleh petugas di lapangan tidak boleh otomatis dianggap selesai (*Work Done*) hanya karena petugas mengunggah laporan.
   Alurnya harus melalui peninjauan administratif:
   $$\text{Assigned (Ditugaskan)} \longrightarrow \text{In Progress (Sedang Dikerjakan)} \longrightarrow \text{Submitted (Menunggu Verifikasi)} \longrightarrow \text{Verified (Selesai Diverifikasi / Work Done)}$$
   Jika bukti tidak valid atau tidak lengkap:
   $$\text{Submitted} \longrightarrow \text{Rejected (Ditolak dengan Alasan)}$$
2. **Pemisahan 3 Role Utama**:
   - **User (Warga / Pemilik Rumah)**: Melihat status rumah, jadwal penyedotan, dan riwayat pekerjaan yang sudah diverifikasi.
   - **Staff / Karyawan (Petugas Lapangan)**: Melihat tugas pekerjaannya, memperbarui status pengerjaan, dan mengunggah laporan bukti 3-foto (Sebelum, Saat Pengerjaan, Sesudah).
   - **Admin (Administrator Dinas/Pengelola)**: Mengelola master data, menugaskan petugas, melakukan verifikasi/penolakan pekerjaan, mengelola akun petugas, dan memantau audit log.
3. **Audit Log Terpusat**:
   Mencatat seluruh aksi penting operasional untuk akuntabilitas data.

---

## 2. Matriks Otorisasi & Hak Akses (RBAC)

| Modul / Aksi | User (Warga) | Staff (Petugas Lapangan) | Admin |
| :--- | :---: | :---: | :---: |
| **Login & Autentikasi** | Ya | Ya | Ya |
| **Lihat Data Rumah Sendiri** | Ya | — | Ya (Semua) |
| **Lihat Status & Riwayat Sedot Rumah Sendiri** | Ya (Hanya Verified) | — | Ya (Semua) |
| **Lihat Dashboard Utama Operasional** | — | — | Ya |
| **Lihat Dashboard "Pekerjaan Saya"** | — | Ya (Hanya miliknya) | Ya (Dapat melihat semua) |
| **Mulai Pengerjaan (In Progress)** | — | Ya (Hanya miliknya) | Ya |
| **Upload Bukti & Submit Laporan** | — | Ya (Hanya miliknya) | Ya |
| **Verifikasi Pekerjaan (Work Done)** | **Dilarang** | **Dilarang (Tidak boleh verifikasi sendiri)** | Ya |
| **Tolak Pekerjaan (Reject)** | **Dilarang** | **Dilarang** | Ya (Wajib alasan) |
| **Manajemen Petugas (CRUD & Akun Login)** | **Dilarang** | **Dilarang** | Ya |
| **Manajemen Rumah & Paket Tagihan** | **Dilarang** | **Dilarang** | Ya |
| **Lihat Audit Log** | **Dilarang** | **Dilarang** | Ya |

---

## 3. Alur Kerja (Workflow) Verifikasi Pekerjaan Sedot Tinja

```
[ ADMIN ]                                   [ PETUGAS LAPANGAN ]                     [ WARGA (USER) ]
   │                                                 │                                      │
   ├─ 1. Buat Jadwal & Work Order ──────────────────>│                                      │
   │    Status: ASSIGNED                             │                                      │
   │                                                 ├─ 2. Klik "Mulai Pengerjaan"          │
   │                                                 │    Status: IN_PROGRESS               ├─ Status: Sedang Dikerjakan
   │                                                 │                                      │
   │                                                 ├─ 3. Upload 3 Foto Bukti + Notes      │
   │                                                 │    & Submit Laporan                  │
   │                                                 │    Status: SUBMITTED                 ├─ Status: Menunggu Verifikasi
   │<────────────────────────────────────────────────┤                                      │
   │                                                                                        │
   ├─ 4. Admin Periksa Foto & Catatan:                                                      │
   │     ┌────────────────────────────┐                                                     │
   │     │ Bukti Valid & Lengkap?     │                                                     │
   │     └─────────────┬──────────────┘                                                     │
   │                   │                                                                    │
   │       [ YA ] ─────┴───── [ TIDAK ]                                                     │
   │         │                   │                                                          │
   │         ▼                   ▼                                                          │
   │   5A. VERIFIKASI        5B. TOLAK (Isi Alasan)                                         │
   │       Status: VERIFIED      Status: REJECTED                                           │
   │       - Periode: COMPLETED  - Petugas perbaiki/ulang                                   │
   │       - ST Last Service     - Warga melihat catatan                                    │
   │         terupdate           │                                                          │
   │         │                   │                                                          │
   │         ▼                   ▼                                                          │
   │   Warga melihat       Warga/Petugas melihat                                            │
   │   "Selesai"           "Ditolak: [Alasan]"                                              │
```

---

## 4. Perubahan Data Model & Skema Database

### 4.1 `core.User`
*   Tetap menggunakan Custom User Model dengan pemetaan `role`:
    *   `ADMIN` $\rightarrow$ Administrator Dinas / Sistem
    *   `EMPLOYEE` $\rightarrow$ Petugas Lapangan
    *   `CUSTOMER` $\rightarrow$ Warga / Pemilik Rumah
*   Helper properties:
    *   `is_admin`: `self.role == 'ADMIN'`
    *   `is_field_employee` / `is_staff_member`: `self.role == 'EMPLOYEE'`
    *   `is_customer_user`: `self.role == 'CUSTOMER'`

### 4.2 `employees.Employee`
*   Menambahkan field:
    *   `employee_code`: `CharField(max_length=20, unique=True, blank=True)` (Contoh: `PTG-001`)
*   Memastikan relasi `user = OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='employee')` terhubung dengan akun login.
*   Admin dapat membuat user login secara otomatis saat menambahkan data Employee baru.

### 4.3 `scheduling.WorkOrder`
*   Pilihan Status diperbarui:
    ```python
    STATUS_CHOICES = [
        ('ASSIGNED', 'Ditugaskan'),
        ('IN_PROGRESS', 'Sedang Dikerjakan'),
        ('SUBMITTED', 'Menunggu Verifikasi'),
        ('VERIFIED', 'Selesai Diverifikasi'),
        ('REJECTED', 'Ditolak'),
        ('CANCELLED', 'Dibatalkan'),
    ]
    ```
*   Menambahkan field audit verifikasi:
    *   `submitted_at = models.DateTimeField(null=True, blank=True, verbose_name='Waktu Pengajuan')`
    *   `verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='verified_workorders')`
    *   `verified_at = models.DateTimeField(null=True, blank=True, verbose_name='Waktu Verifikasi')`
    *   `rejection_reason = models.TextField(blank=True, verbose_name='Alasan Penolakan')`

### 4.4 `scheduling.ServiceEvidence` (Bukti Pekerjaan)
*   Mendukung 3 foto wajib/minimal:
    *   `photo_before = models.ImageField(upload_to='evidence/before/', null=True, blank=True, verbose_name='Foto Sebelum Pekerjaan')`
    *   `photo_during = models.ImageField(upload_to='evidence/during/', null=True, blank=True, verbose_name='Foto Saat Pekerjaan')`
    *   `photo_after = models.ImageField(upload_to='evidence/after/', null=True, blank=True, verbose_name='Foto Sesudah Pekerjaan')`
    *   `signature`, `latitude`, `longitude`, `recorded_at`, `notes`.
*   Validasi keamanan unggahan:
    *   Maksimal ukuran file: 5 MB per foto.
    *   Ekstensi yang diizinkan: `.jpg`, `.jpeg`, `.png`, `.webp`.

### 4.5 `core.AuditLog` (Model Baru)
*   Merekam jejak audit aktivitas krusial sistem:
    ```python
    class AuditLog(models.Model):
        ACTION_CHOICES = [
            ('CREATE_WORK', 'Pembuatan Work Order'),
            ('START_WORK', 'Mulai Pengerjaan'),
            ('UPLOAD_ATTACHMENT', 'Unggah Bukti Pekerjaan'),
            ('SUBMIT_WORK', 'Pengajuan Verifikasi Pekerjaan'),
            ('VERIFY_WORK', 'Verifikasi Selesai Pekerjaan'),
            ('REJECT_WORK', 'Penolakan Pekerjaan'),
            ('CREATE_EMPLOYEE', 'Tambah Petugas Baru'),
            ('UPDATE_EMPLOYEE', 'Perbarui Data Petugas'),
            ('DISABLE_EMPLOYEE', 'Nonaktifkan Petugas'),
            ('ENABLE_EMPLOYEE', 'Aktifkan Petugas'),
            ('LOGIN', 'Login Pengguna'),
            ('LOGOUT', 'Logout Pengguna'),
        ]
        id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
        user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='audit_logs')
        action = models.CharField(max_length=30, choices=ACTION_CHOICES)
        object_type = models.CharField(max_length=50, blank=True)
        object_id = models.CharField(max_length=50, blank=True)
        details = models.TextField(blank=True)
        ip_address = models.GenericIPAddressField(null=True, blank=True)
        created_at = models.DateTimeField(auto_now_add=True)
    ```

---

## 5. Keamanan Backend & Guard Otorisasi

Untuk mencegah **Broken Access Control** dan **IDOR (Insecure Direct Object References)**:

1.  **Decorators & Mixins**:
    *   `@role_required(allowed_roles=['ADMIN', 'EMPLOYEE'])`: Membatasi view fungsi.
    *   `RoleRequiredMixin`: Membatasi Class-Based View.
    *   `@admin_required`, `@staff_required`, `@customer_required`.
2.  **Object-Level Access Enforcement**:
    *   **User/Warga**: View hanya merender `House` di mana `house.user == request.user`. Jika user mencoba membuka ID rumah lain $\rightarrow$ `Http404` / `PermissionDenied` (403).
    *   **Staff**: View pelaporan hanya mengizinkan `WorkOrder` di mana `wo.employee.user == request.user`. Staff tidak bisa submit/edit WO milik staf lain.
    *   **Anti Self-Verification**: Staff dilarang keras mengakses endpoint verifikasi (hanya `is_admin` yang diizinkan).

---

## 6. Rancangan Antarmuka Pengguna (UI/UX)

1.  **Navigasi Dinamis (`templates/base.html`)**:
    *   **Admin**: Menampilkan semua menu (Dashboard, Rumah/Warga, Pembayaran, Penjadwalan, Petugas, Audit Log).
    *   **Staff**: Menampilkan menu **Dashboard / Pekerjaan Saya** dan **Jadwal Lapangan**.
    *   **User (Warga)**: Menampilkan menu **Dashboard / Rumah Saya** dan **Riwayat Layanan**.
2.  **Dashboard Berdasarkan Role (`dashboard:index`)**:
    *   Otomatis me-render template sesuai role:
        *   `dashboard/admin_dashboard.html`: Ringkasan metrik, antrean verifikasi cepat (*Pending Verification Card*), statistik petugas.
        *   `dashboard/staff_dashboard.html`: Tab pekerjaan (Ditugaskan, Sedang Dikerjakan, Menunggu Verifikasi, Selesai, Ditolak), tombol cepat upload laporan.
        *   `dashboard/customer_dashboard.html`: Informasi rumah, status septic tank, status penyedotan saat ini, dan riwayat penyedotan terverifikasi.
3.  **Halaman Detail & Verifikasi Pekerjaan (Admin)**:
    *   Menampilkan ringkasan rumah, pemilik, alamat, petugas yang mengerjakan, tanggal & waktu.
    *   Galeri komparasi 3 foto: Foto Sebelum, Foto Saat Pekerjaan, Foto Sesudah (dengan preview modal / lightbox).
    *   Catatan petugas dan volume tinja (m³).
    *   Panel Aksi Verifikasi:
        *   Tombol hijau: **Verifikasi Pekerjaan (Work Done)**.
        *   Tombol merah: **Tolak Pekerjaan** (membuka modal input alasan penolakan).
4.  **Halaman Manajemen Petugas (Admin)**:
    *   Tabel petugas dilengkapi statistik: ID Petugas, Nama, Akun Login, Total Tugas, Selesai, Menunggu Verifikasi, Ditolak, Status Akun (Aktif/Nonaktif).
    *   Form Tambah/Edit Petugas dengan pembuatan akun User dan pengaturan sandi.
    *   Tombol aksi: Edit, Reset Sandi, Toggle Aktif/Nonaktifkan akun.
5.  **Halaman Audit Log (Admin)**:
    *   Tabel jejak audit dengan filter berdasarkan tipe aksi, pengguna, dan tanggal.

---

## 7. Rencana Pengujian (Testing Matrix)

1.  **Tes Role & Otorisasi**:
    *   User tidak dapat mengakses halaman manajemen rumah, invoice orang lain, atau halaman admin.
    *   Staff hanya dapat melihat dan memodifikasi pekerjaan yang ditugaskan kepadanya.
    *   Staff tidak dapat memverifikasi pekerjaannya sendiri.
    *   Admin dapat mengakses seluruh fitur manajemen dan verifikasi.
2.  **Tes Alur Verifikasi Pekerjaan**:
    *   Status transisi: `ASSIGNED` $\rightarrow$ `IN_PROGRESS` $\rightarrow$ `SUBMITTED` $\rightarrow$ `VERIFIED` atau `REJECTED`.
    *   Ketika `VERIFIED`: Periode layanan dan septic tank terupdate otomatis.
    *   Ketika `REJECTED`: Alasan penolakan tersimpan dan tampil pada detail pekerjaan.
3.  **Tes Validasi Upload Bukti**:
    *   Unggah 3 foto berhasil tersimpan.
    *   Penolakan file non-gambar atau melebihi batas ukuran (5MB).
4.  **Tes Audit Log**:
    *   Setiap aksi (submit, verifikasi, tolak, mutasi karyawan) tercatat dengan benar pada model `AuditLog`.

---

## 8. Backward Compatibility & Migrasi

*   Data existing akan tetap aman:
    *   Work order lama yang sudah `COMPLETED` akan dimigrasikan ke status `VERIFIED` agar riwayat tetap konsisten.
    *   User `admin` existing tetap memiliki role `ADMIN`.
    *   Employee existing yang belum memiliki `user` atau `employee_code` akan diberikan nilai default yang valid melalui migrasi / data migration.

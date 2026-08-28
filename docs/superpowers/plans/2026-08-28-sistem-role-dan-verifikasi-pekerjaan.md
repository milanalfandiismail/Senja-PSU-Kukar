# Sistem Role (RBAC) & Verifikasi Pekerjaan Sedot Tinja Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Mengimplementasikan sistem Role-Based Access Control (RBAC) 3-role (User, Staff/Karyawan, Admin), alur verifikasi pekerjaan sedot tinja multi-tahap (Assigned $\rightarrow$ In Progress $\rightarrow$ Submitted $\rightarrow$ Verified / Rejected) dengan bukti 3-foto, manajemen petugas dan akun, serta audit logging terpusat.

**Architecture:** Menerapkan backend authorization guard (decorators & mixins) di seluruh view untuk mencegah IDOR dan eskalasi hak akses, memperbarui state machine pada `WorkOrder` dan bukti `ServiceEvidence` (Foto Sebelum, Saat, Sesudah), menambahkan entitas `AuditLog`, serta menyediakan dashboard pintar yang menyesuaikan peran pengguna secara dinamis.

**Tech Stack:** Django 4.2, SQLite3, Python 3.14 compatible, Bootstrap 5 UI.

**Spec:** `docs/superpowers/specs/2026-08-28-sistem-role-dan-verifikasi-pekerjaan-design.md`

## Global Constraints
- Seluruh istilah status pada UI wajib menggunakan Bahasa Indonesia yang konsisten dan modern.
- Status pekerjaan tidak boleh otomatis *Work Done* hanya karena staf mengunggah laporan; verifikasi admin adalah syarat mutlak status selesai.
- Staf dilarang keras memverifikasi pekerjaannya sendiri atau mengubah pekerjaan staf lain.
- Warga hanya dapat mengakses data rumah dan riwayat layanan miliknya sendiri.
- Validasi keamanan file upload (tipe MIME whitelist gambar dan batas ukuran maksimal 5MB) wajib ditegakkan.

---

### Task 1: Model Schema Updates & Migrations

**Files:**
- Modify: `core/models.py`
- Modify: `employees/models.py`
- Modify: `scheduling/models.py`
- Create: `core/migrations/0004_add_audit_log_and_rbac_fields.py` (via `makemigrations`)
- Test: `core/tests.py`

- [ ] **Step 1: Tulis unit test untuk model baru dan perubahan status**
```python
# Tambahkan ke core/tests.py
from core.models import User, AuditLog
from scheduling.models import WorkOrder, ServiceEvidence
from employees.models import Employee

class RBACModelSchemaTest(TestCase):
    def test_user_role_properties(self):
        admin = User.objects.create_user(username='admin_test', role='ADMIN')
        staff = User.objects.create_user(username='staff_test', role='EMPLOYEE')
        cust = User.objects.create_user(username='cust_test', role='CUSTOMER')
        self.assertTrue(admin.is_admin)
        self.assertTrue(staff.is_field_employee)
        self.assertTrue(cust.is_customer_user)

    def test_audit_log_creation(self):
        admin = User.objects.create_user(username='admin_log', role='ADMIN')
        log = AuditLog.objects.create(
            user=admin,
            action='VERIFY_WORK',
            object_type='WorkOrder',
            object_id='WO-001',
            details='Pekerjaan diverifikasi'
        )
        self.assertEqual(str(log.action), 'VERIFY_WORK')
```

- [ ] **Step 2: Jalankan test untuk memverifikasi kegagalan awal**
Run: `& "c:\Project GIT\Senja PSU Kukar\.venv\Scripts\python.exe" manage.py test core.tests.RBACModelSchemaTest`
Expected: FAIL (ImportError / Model AuditLog belum ada).

- [ ] **Step 3: Implementasikan pembaruan model**
1. Di `core/models.py`:
   - Tambahkan model `AuditLog` dengan action choices lengkap.
   - Tambahkan helper function `log_audit(user, action, object_type='', object_id='', details='', request=None)`.
2. Di `employees/models.py`:
   - Tambahkan field `employee_code = models.CharField(max_length=20, unique=True, null=True, blank=True, verbose_name='ID Petugas')`.
3. Di `scheduling/models.py`:
   - Perbarui `WorkOrder.STATUS_CHOICES` dengan `('SUBMITTED', 'Menunggu Verifikasi')`, `('VERIFIED', 'Selesai Diverifikasi')`, `('REJECTED', 'Ditolak')`.
   - Tambahkan field `submitted_at`, `verified_by`, `verified_at`, `rejection_reason`.
   - Di `ServiceEvidence`, tambahkan `photo_during = models.ImageField(upload_to='evidence/during/', null=True, blank=True, verbose_name='Foto Saat Pengerjaan')`.

- [ ] **Step 4: Jalankan `makemigrations` dan `migrate`**
Run:
`& "c:\Project GIT\Senja PSU Kukar\.venv\Scripts\python.exe" manage.py makemigrations`
`& "c:\Project GIT\Senja PSU Kukar\.venv\Scripts\python.exe" manage.py migrate`

- [ ] **Step 5: Jalankan unit test model untuk memastikan lulus**
Run: `& "c:\Project GIT\Senja PSU Kukar\.venv\Scripts\python.exe" manage.py test`
Expected: PASS (Semua tes lulus).

- [ ] **Step 6: Commit**
```bash
git add core/ models.py employees/models.py scheduling/models.py */migrations/
git commit -m "feat(models): add AuditLog, update WorkOrder and ServiceEvidence schemas for RBAC"
```

---

### Task 2: Backend Security, Decorators & RBAC Mixins

**Files:**
- Create: `core/permissions.py`
- Modify: `core/views.py`
- Modify: `billing/views.py`
- Modify: `scheduling/views.py`
- Modify: `employees/views.py`
- Test: `core/tests.py`

- [ ] **Step 1: Tulis unit test untuk otorisasi backend**
```python
# core/tests.py
class RBACPermissionsTest(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(username='admin_perm', password='password123', role='ADMIN')
        self.staff_user = User.objects.create_user(username='staff_perm', password='password123', role='EMPLOYEE')
        self.cust_user = User.objects.create_user(username='cust_perm', password='password123', role='CUSTOMER')

    def test_customer_cannot_access_employee_list(self):
        self.client.login(username='cust_perm', password='password123')
        response = self.client.get('/petugas/')
        self.assertEqual(response.status_code, 403)

    def test_admin_can_access_employee_list(self):
        self.client.login(username='admin_perm', password='password123')
        response = self.client.get('/petugas/')
        self.assertEqual(response.status_code, 200)
```

- [ ] **Step 2: Jalankan test untuk memverifikasi kegagalan**
Run: `& "c:\Project GIT\Senja PSU Kukar\.venv\Scripts\python.exe" manage.py test core.tests.RBACPermissionsTest`
Expected: FAIL (Status code 200 instead of 403 karena permission belum dipasang).

- [ ] **Step 3: Buat `core/permissions.py`**
Implementasikan:
- `@role_required(allowed_roles)`
- `@admin_required`
- `@staff_required`
- `@customer_required`
- `RoleRequiredMixin`
- `AdminRequiredMixin`, `StaffRequiredMixin`, `CustomerRequiredMixin`

- [ ] **Step 4: Pasang permission guard pada seluruh Class & Function Views**
- `employees/views.py`: Lindungi dengan `AdminRequiredMixin` / `@admin_required`.
- `billing/views.py`: Lindungi pembuatan paket, pembayaran manual, dan periode dengan `AdminRequiredMixin`.
- `core/views.py`: Lindungi manajemen rumah dengan `AdminRequiredMixin`, view detail rumah dilindungi dengan pengecekan kepemilikan (Customer hanya bisa melihat rumah miliknya).

- [ ] **Step 5: Jalankan test untuk memastikan lulus**
Run: `& "c:\Project GIT\Senja PSU Kukar\.venv\Scripts\python.exe" manage.py test core.tests.RBACPermissionsTest`
Expected: PASS.

- [ ] **Step 6: Commit**
```bash
git add core/permissions.py core/views.py billing/views.py employees/views.py scheduling/views.py core/tests.py
git commit -m "feat(security): implement RBAC decorators, mixins and view-level authorization guards"
```

---

### Task 3: Staff Workflow — Field Reporting & Evidence Upload (3 Foto)

**Files:**
- Modify: `scheduling/views.py`
- Modify: `scheduling/urls.py`
- Modify: `templates/scheduling/evidence_form.html`
- Modify: `templates/scheduling/workorder_detail.html`
- Test: `scheduling/tests.py`

- [ ] **Step 1: Tulis unit test untuk alur staf (Mulai $\rightarrow$ Upload $\rightarrow$ Submit)**
```python
# scheduling/tests.py
class StaffWorkflowTest(TestCase):
    def test_staff_start_and_submit_work(self):
        # Staff starts work -> IN_PROGRESS
        # Staff uploads 3 photos -> SUBMITTED
        # Verify status is SUBMITTED and not VERIFIED
```

- [ ] **Step 2: Jalankan test untuk memverifikasi kegagalan**
Run: `& "c:\Project GIT\Senja PSU Kukar\.venv\Scripts\python.exe" manage.py test scheduling.tests.StaffWorkflowTest`
Expected: FAIL.

- [ ] **Step 3: Implementasikan views pengerjaan lapangan di `scheduling/views.py`**
- `workorder_start(request, pk)`: Mengubah status dari `ASSIGNED` ke `IN_PROGRESS`, mencatat `start_time`, mencatat audit log `START_WORK`.
- `evidence_create(request, wo_pk)`:
  - Menerima `photo_before`, `photo_during`, `photo_after`, `volume_m3`, `notes`, `latitude`, `longitude`, `signature`.
  - Validasi ukuran file ($\le 5\text{MB}$) dan ekstensi gambar.
  - Memperbarui status WorkOrder menjadi `SUBMITTED` dan mencatat `submitted_at=timezone.now()`.
  - Mencatat audit log `UPLOAD_ATTACHMENT` dan `SUBMIT_WORK`.
  - Mencegah staf lain mengunggah untuk WO yang bukan miliknya.

- [ ] **Step 4: Perbarui antarmuka `templates/scheduling/evidence_form.html`**
- Sediakan 3 box upload foto interaktif: Foto Sebelum Pekerjaan, Foto Saat Pekerjaan, dan Foto Sesudah Pekerjaan.
- Field volume tinja, catatan tambahan, dan opsi ambil koordinat lokasi perangkat (jika didukung browser).

- [ ] **Step 5: Jalankan test untuk memastikan alur pengerjaan staf lulus**
Run: `& "c:\Project GIT\Senja PSU Kukar\.venv\Scripts\python.exe" manage.py test scheduling.tests.StaffWorkflowTest`
Expected: PASS.

- [ ] **Step 6: Commit**
```bash
git add scheduling/ templates/scheduling/
git commit -m "feat(scheduling): implement staff reporting workflow with 3-photo evidence upload"
```

---

### Task 4: Admin Verification & Rejection Workflow

**Files:**
- Modify: `scheduling/views.py`
- Modify: `scheduling/urls.py`
- Modify: `templates/scheduling/workorder_detail.html`
- Create: `templates/scheduling/verification_modal.html` / update detail UI
- Test: `scheduling/tests.py`

- [ ] **Step 1: Tulis unit test untuk verifikasi & penolakan pekerjaan oleh Admin**
```python
# scheduling/tests.py
class AdminVerificationTest(TestCase):
    def test_admin_verify_work_success(self):
        # Admin verifies -> status VERIFIED, period COMPLETED, last_service_date updated
        pass

    def test_admin_reject_work_requires_reason(self):
        # Admin rejects without reason -> Fail/Validation error
        # Admin rejects with reason -> status REJECTED, rejection_reason saved
        pass

    def test_staff_cannot_verify_work(self):
        # Staff calls verify endpoint -> 403 Forbidden
        pass
```

- [ ] **Step 2: Jalankan test untuk memverifikasi kegagalan**
Run: `& "c:\Project GIT\Senja PSU Kukar\.venv\Scripts\python.exe" manage.py test scheduling.tests.AdminVerificationTest`
Expected: FAIL.

- [ ] **Step 3: Implementasikan endpoint verifikasi & tolak di `scheduling/views.py`**
- `@admin_required def workorder_verify(request, pk)`:
  - Transaksional (`transaction.atomic`).
  - Update `wo.status = 'VERIFIED'`, `wo.verified_by = request.user`, `wo.verified_at = timezone.now()`.
  - Update `wo.schedule.status = 'COMPLETED'`, `wo.schedule.service_period.service_status = 'COMPLETED'`, `septic_tank.last_service_date = timezone.now().date()`.
  - Log audit `VERIFY_WORK`.
- `@admin_required def workorder_reject(request, pk)`:
  - Validasi `rejection_reason` wajib diisi.
  - Update `wo.status = 'REJECTED'`, `wo.rejection_reason = reason`.
  - Log audit `REJECT_WORK`.

- [ ] **Step 4: Perbarui antarmuka `templates/scheduling/workorder_detail.html`**
- Tampilkan galeri komparasi 3 foto: Foto Sebelum, Foto Saat Pengerjaan, Foto Sesudah.
- Jika status `SUBMITTED` dan user adalah Admin: Tampilkan panel aksi Verifikasi (tombol hijau) dan Tolak Pekerjaan (tombol merah dengan modal input alasan).
- Jika status `REJECTED`: Tampilkan alert peringatan merah berisi alasan penolakan secara jelas.
- Jika status `VERIFIED`: Tampilkan badge sukses hijau lengkap dengan nama Admin pemverifikasi dan waktu verifikasi.

- [ ] **Step 5: Jalankan test untuk memastikan lulus**
Run: `& "c:\Project GIT\Senja PSU Kukar\.venv\Scripts\python.exe" manage.py test scheduling.tests.AdminVerificationTest`
Expected: PASS.

- [ ] **Step 6: Commit**
```bash
git add scheduling/ templates/scheduling/
git commit -m "feat(scheduling): add admin work order verification and rejection workflow"
```

---

### Task 5: Employee Management & Account Provisioning (Admin)

**Files:**
- Modify: `employees/views.py`
- Modify: `employees/urls.py`
- Modify: `templates/employees/employee_list.html`
- Modify: `templates/employees/employee_form.html`
- Test: `employees/tests.py` (Create/Update)

- [ ] **Step 1: Tulis unit test untuk manajemen akun karyawan**
```python
# employees/tests.py
class EmployeeAccountTest(TestCase):
    def test_admin_create_employee_with_user_account(self):
        # Admin creates employee with username & password -> Employee & User created
        pass

    def test_toggle_employee_active_status(self):
        # Admin disables employee -> employee.status=INACTIVE & user.is_active=False
        pass
```

- [ ] **Step 2: Jalankan test untuk memverifikasi kegagalan**
Run: `& "c:\Project GIT\Senja PSU Kukar\.venv\Scripts\python.exe" manage.py test employees.tests.EmployeeAccountTest`
Expected: FAIL.

- [ ] **Step 3: Perbarui `employees/views.py`**
- `EmployeeListView`: Anotasi statistik pekerjaan (Total tugas, selesai, menunggu verifikasi, ditolak) untuk masing-masing petugas.
- `EmployeeCreateView`:
  - Form input: Nama, No Telepon, Jabatan, ID Petugas, Username, Password.
  - Secara otomatis membuat entitas `User(role='EMPLOYEE')` dan menautkannya ke `Employee`.
  - Log audit `CREATE_EMPLOYEE`.
- `EmployeeUpdateView`:
  - Perbarui info petugas, opsi toggle aktif/nonaktif, opsi reset password.
  - Log audit `UPDATE_EMPLOYEE` / `DISABLE_EMPLOYEE` / `ENABLE_EMPLOYEE`.

- [ ] **Step 4: Perbarui antarmuka `templates/employees/employee_list.html` & `employee_form.html`**
- Tampilkan statistik performa petugas di tabel daftar.
- Form terpadu input data diri dan kredensial login akun.

- [ ] **Step 5: Jalankan test untuk memastikan lulus**
Run: `& "c:\Project GIT\Senja PSU Kukar\.venv\Scripts\python.exe" manage.py test employees.tests.EmployeeAccountTest`
Expected: PASS.

- [ ] **Step 6: Commit**
```bash
git add employees/ templates/employees/
git commit -m "feat(employees): implement employee CRUD with automatic user account provisioning and stats"
```

---

### Task 6: Role-Based Dashboards & Dynamic Navigation

**Files:**
- Modify: `dashboard/views.py`
- Create: `templates/dashboard/admin_dashboard.html`
- Create: `templates/dashboard/staff_dashboard.html`
- Create: `templates/dashboard/customer_dashboard.html`
- Modify: `templates/base.html`
- Test: `dashboard/tests.py`

- [ ] **Step 1: Tulis unit test untuk render dashboard sesuai role**
```python
# dashboard/tests.py
class RoleDashboardTest(TestCase):
    def test_admin_sees_admin_dashboard(self):
        pass
    def test_staff_sees_staff_dashboard(self):
        pass
    def test_customer_sees_customer_dashboard(self):
        pass
```

- [ ] **Step 2: Jalankan test untuk memverifikasi kegagalan**
Run: `& "c:\Project GIT\Senja PSU Kukar\.venv\Scripts\python.exe" manage.py test dashboard.tests.RoleDashboardTest`
Expected: FAIL.

- [ ] **Step 3: Implementasikan routing dashboard di `dashboard/views.py`**
- Jika `request.user.is_admin`: Render statistik operasional lengkap, antrean "Menunggu Verifikasi", jadwal mendekati batas waktu, dan performa petugas (`admin_dashboard.html`).
- Jika `request.user.is_field_employee`: Render ringkasan tugas saya (Ditugaskan, Sedang Dikerjakan, Menunggu Verifikasi, Selesai, Ditolak) beserta tombol aksi cepat upload laporan (`staff_dashboard.html`).
- Jika `request.user.is_customer_user`: Render kartu rumah saya, data septic tank, status penyedotan, jadwal, dan riwayat pekerjaan selesai diverifikasi (`customer_dashboard.html`).

- [ ] **Step 4: Buat templates dashboard & sesuaikan navigasi `templates/base.html`**
- Di `base.html`, sesuaikan menu navbar:
  - Admin: Full menu (Dashboard, Rumah/Warga, Pembayaran, Penjadwalan, Petugas, Audit Log).
  - Staff: Dashboard / Pekerjaan Saya, Jadwal Lapangan.
  - User: Dashboard / Rumah Saya, Riwayat Layanan.

- [ ] **Step 5: Jalankan test untuk memastikan lulus**
Run: `& "c:\Project GIT\Senja PSU Kukar\.venv\Scripts\python.exe" manage.py test dashboard.tests.RoleDashboardTest`
Expected: PASS.

- [ ] **Step 6: Commit**
```bash
git add dashboard/ templates/dashboard/ templates/base.html
git commit -m "feat(dashboard): add dedicated role-based dashboards and dynamic navbar navigation"
```

---

### Task 7: Audit Log Viewer & Comprehensive Verification Suite

**Files:**
- Modify: `core/views.py`
- Modify: `core/urls.py`
- Create: `templates/core/audit_log_list.html`
- Modify: `core/management/commands/seed_data.py`
- Create/Update: `core/tests.py`

- [ ] **Step 1: Tulis comprehensive security & audit tests**
- Tes pencegahan IDOR: Customer A mencoba buka detail rumah Customer B $\rightarrow$ 404 / 403.
- Tes staf A mencoba upload bukti untuk WO staf B $\rightarrow$ 403 Forbidden.
- Tes staf mencoba akses URL verifikasi $\rightarrow$ 403 Forbidden.
- Tes penolakan file upload selain gambar valid.

- [ ] **Step 2: Implementasikan `AuditLogListView` di `core/views.py` & `core/urls.py`**
- View admin-only dengan pagination, filter berdasarkan aksi, pengguna, dan rentang tanggal.

- [ ] **Step 3: Buat template `templates/core/audit_log_list.html`**
- Tabel modern dengan badge warna untuk setiap jenis aksi, user pelaku, target objek, detail, IP address, dan timestamp.

- [ ] **Step 4: Perbarui Seeder Data (`seed_data.py`)**
- Tambahkan akun demo:
  - `admin` / `admin123` (Role: ADMIN)
  - `petugas1` / `petugas123` (Role: EMPLOYEE, tertaut ke Sutrisno)
  - `warga1` / `warga123` (Role: CUSTOMER, tertaut ke Budi Santoso)
- Sediakan variasi status WO (1 Verified, 1 Submitted/Menunggu Verifikasi, 1 In Progress, 1 Assigned).

- [ ] **Step 5: Jalankan seluruh test suite project & eksekusi seeder**
Run:
`& "c:\Project GIT\Senja PSU Kukar\.venv\Scripts\python.exe" manage.py test`
`& "c:\Project GIT\Senja PSU Kukar\.venv\Scripts\python.exe" manage.py flush --noinput`
`& "c:\Project GIT\Senja PSU Kukar\.venv\Scripts\python.exe" manage.py seed_data`
Expected: Semua unit test PASS (100% OK), seed data sukses dieksekusi.

- [ ] **Step 6: Commit**
```bash
git add core/ templates/core/
git commit -m "feat(audit): add audit log viewer, security verification suite and enhanced demo seeder"
```

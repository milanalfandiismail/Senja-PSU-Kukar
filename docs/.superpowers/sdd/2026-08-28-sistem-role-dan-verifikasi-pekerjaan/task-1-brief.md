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


# Implementation Plan: Sistem Role (RBAC) & Verifikasi Pekerjaan Sedot Tinja

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Menyempurnakan dan memperluas implementasi RBAC 3-role (User, Petugas, Admin) mencakup pendaftaran rumah mandiri oleh user & verifikasi admin, pembayaran mandiri dengan pemilihan paket & upload bukti gambar, alur verifikasi pembayaran admin, pencatatan kondisi septic tank oleh petugas lapangan, konsolidasi halaman penjadwalan (menghapus "Segera Dijadwalkan" terpisah & pagination 5 data/halaman), tombol WhatsApp Admin pada dashboard user, serta audit logging menyeluruh.

**Architecture:** Memanfaatkan model `House`, `SepticTank`, `Payment`, `ServicePeriod`, `ServiceSchedule`, `WorkOrder`, dan `AuditLog` dengan otorisasi backend ketat (IDOR guards, role mixins/decorators), validasi ukuran/tipe berkas unggahan, serta integrasi UI berbasis template Bootstrap 5.

**Tech Stack:** Django 4.2, SQLite3, Python 3.14, Bootstrap 5 UI.

**Spec:** `docs/superpowers/specs/2026-08-28-sistem-role-dan-verifikasi-pekerjaan-design.md`

---

### Task 1: User Self-Registration of House & Admin House Verification Workflow
**Files:**
- Modify: `core/models.py`
- Create migration: `core/migrations/`
- Modify: `core/views.py`
- Modify: `core/urls.py`
- Modify: `templates/core/house_form.html`
- Modify: `templates/core/house_list.html`
- Modify: `templates/core/house_detail.html`
- Test: `core/tests.py`

- [ ] **Step 1: Tulis unit test untuk validasi pendaftaran rumah oleh user & verifikasi admin**
- User mendaftarkan rumah $\rightarrow$ status `verification_status='PENDING'`.
- Admin memverifikasi rumah $\rightarrow$ status `verification_status='VERIFIED'`.
- Admin menolak rumah $\rightarrow$ status `verification_status='REJECTED'` + `rejection_reason`.
- [ ] **Step 2: Tambahkan kolom verifikasi pada model `House` & jalankan `makemigrations`/`migrate`**
- [ ] **Step 3: Tambahkan view `house_verify` dan `house_reject` di `core/views.py`**
- [ ] **Step 4: Update template rumah dengan badge status verifikasi & tombol verifikasi/tolak untuk admin**
- [ ] **Step 5: Jalankan unit test `core.tests` dan pastikan lulus**

---

### Task 2: User Self-Service Payment Submission with Package Selection & Proof Upload
**Files:**
- Modify: `billing/models.py`
- Create migration: `billing/migrations/`
- Modify: `billing/views.py`
- Modify: `billing/urls.py`
- Create/Modify: `templates/billing/user_payment_form.html`
- Test: `billing/tests.py`

- [ ] **Step 1: Tulis unit test untuk pengajuan pembayaran oleh user**
- User memilih paket layanan & invoice miliknya $\rightarrow$ upload bukti gambar $\rightarrow$ status `Payment.status='PENDING'`.
- Validasi file upload (hanya gambar $\le 5\text{MB}$).
- [ ] **Step 2: Tambahkan field `proof_image`, `user`, `service_plan`, `status`, `rejection_reason` pada model `Payment`**
- [ ] **Step 3: Buat view `UserPaymentCreateView` di `billing/views.py` dengan proteksi `CustomerRequiredMixin`**
- [ ] **Step 4: Buat form & template pembayaran mandiri warga dengan pilihan paket layanan aktif**
- [ ] **Step 5: Jalankan unit test `billing.tests` dan pastikan lulus**

---

### Task 3: Admin Payment Verification & Rejection Workflow
**Files:**
- Modify: `billing/views.py`
- Modify: `billing/urls.py`
- Modify: `templates/billing/payment_list.html`
- Modify: `templates/billing/payment_detail.html`
- Test: `billing/tests.py`

- [ ] **Step 1: Tulis unit test verifikasi & penolakan pembayaran oleh admin**
- Admin verify $\rightarrow$ `Payment.status='VERIFIED'` $\rightarrow$ update `Invoice.status='PAID'` & `ServicePeriod.paid_amount`.
- Admin reject $\rightarrow$ `Payment.status='REJECTED'` $\rightarrow$ catat `rejection_reason`.
- [ ] **Step 2: Implementasikan view `payment_verify` dan `payment_reject` di `billing/views.py`**
- [ ] **Step 3: Perbarui template daftar dan detail pembayaran dengan modal bukti gambar & aksi verifikasi/tolak**
- [ ] **Step 4: Jalankan unit test `billing.tests` dan pastikan lulus**

---

### Task 4: Petugas Condition Notes & Enhanced Field Evidence Upload
**Files:**
- Modify: `core/models.py`
- Modify: `scheduling/views.py`
- Modify: `templates/scheduling/evidence_form.html`
- Modify: `templates/scheduling/workorder_detail.html`
- Test: `scheduling/tests.py`

- [ ] **Step 1: Tulis unit test pembaruan kondisi septic tank saat pengunggahan bukti**
- [ ] **Step 2: Update pilihan kondisi di `SepticTank.CONDITION_CHOICES` (Baik, Perlu Perbaikan, Rusak, Tidak Dapat Diakses)**
- [ ] **Step 3: Hubungkan form `evidence_create` agar petugas dapat memperbarui kondisi tangki septik secara langsung**
- [ ] **Step 4: Update template detail workorder untuk menampilkan kondisi tangki septik hasil inspeksi petugas**
- [ ] **Step 5: Jalankan unit test `scheduling.tests` dan pastikan lulus**

---

### Task 5: Scheduling Page Consolidation (Hilangkan "Segera Dijadwalkan" & Pagination 5 Data/Halaman)
**Files:**
- Modify: `scheduling/views.py`
- Modify: `templates/scheduling/schedule_list.html`
- Modify: `templates/dashboard/admin_dashboard.html`
- Test: `scheduling/tests.py`

- [ ] **Step 1: Hapus card/menu terpisah "Segera Dijadwalkan" dari dashboard admin & navbar**
- [ ] **Step 2: Gabungkan jadwal 7 hari ke depan ke halaman `schedule_list.html` dengan pagination 5 data/halaman**
- [ ] **Step 3: Tambahkan aksi / modal pembuatan periode layanan langsung dari halaman penjadwalan untuk role Admin**
- [ ] **Step 4: Jalankan unit test penjadwalan dan pastikan lulus**

---

### Task 6: User Dashboard Enhancement (WhatsApp Admin Contact & Real-Time Status)
**Files:**
- Modify: `senja_psu_kukar/settings.py`
- Modify: `dashboard/views.py`
- Modify: `templates/dashboard/customer_dashboard.html`
- Test: `dashboard/tests.py`

- [ ] **Step 1: Konfigurasi setting `ADMIN_WHATSAPP_NUMBER` di `settings.py`**
- [ ] **Step 2: Kirim nomor WhatsApp Admin ke context customer dashboard**
- [ ] **Step 3: Tambahkan widget "Hubungi Admin via WhatsApp" pada dashboard warga**
- [ ] **Step 4: Tampilkan status verifikasi rumah & riwayat pengajuan pembayaran warga secara interaktif**
- [ ] **Step 5: Jalankan unit test `dashboard.tests` dan pastikan lulus**

---

### Task 7: Comprehensive Audit Logging for All New User & Admin Actions
**Files:**
- Modify: `core/models.py`
- Modify: `core/views.py`
- Modify: `billing/views.py`
- Modify: `scheduling/views.py`
- Test: `core/tests.py`

- [ ] **Step 1: Pastikan pencatatan `AuditLog` mencakup `CREATE_HOUSE`, `VERIFY_HOUSE`, `REJECT_HOUSE`, `CREATE_PAYMENT`, `VERIFY_PAYMENT`, `REJECT_PAYMENT`**
- [ ] **Step 2: Tulis unit test untuk memverifikasi pencatatan log audit pada setiap aksi di atas**
- [ ] **Step 3: Jalankan unit test audit log dan pastikan lulus**

---

### Task 8: End-to-End Verification, Seeder Refresh & Regression Testing
**Files:**
- Modify: `core/management/commands/seed_data.py`
- Test: All apps (`python manage.py test`)

- [ ] **Step 1: Perbarui seeder data untuk menyertakan contoh rumah pending/terverifikasi, pembayaran pending/diverifikasi, dan paket aktif**
- [ ] **Step 2: Jalankan database flush dan seed data: `python manage.py seed_data`**
- [ ] **Step 3: Jalankan seluruh test suite project (100% PASS)**
- [ ] **Step 4: Review final dan verifikasi semua skenario**

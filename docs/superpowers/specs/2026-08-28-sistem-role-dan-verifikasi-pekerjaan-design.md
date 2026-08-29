# Specification: Sistem Role (RBAC) & Verifikasi Pekerjaan Sedot Tinja

## 1. Overview & Business Requirements
Aplikasi **Senja PSU Kukar** memerlukan sistem Role-Based Access Control (RBAC) 3 peran terintegrasi:
1. **User (Warga / Customer)**: Mendaftar rumah, memilih paket layanan, mengajukan pembayaran dan mengunggah bukti pembayaran, melihat status operasional rumah, dan menghubungi admin via WhatsApp.
2. **Petugas (Staff / Karyawan)**: Mengakses tugas kerja sedot tinja yang ditugaskan kepadanya, mencatat waktu pengerjaan di lapangan, mengunggah 3 foto komparasi (sebelum, saat, sesudah), mencatat kondisi septic tank dan volume tinja.
3. **Admin (Dinas / Kelurahan)**: Memverifikasi/menolak pendaftaran rumah, memverifikasi/menolak pembayaran bulanan warga, memvalidasi bukti pekerjaan lapangan petugas (Work Done / Rejected), mengelola data dan akun login petugas, mengelola paket tarif layanan, dan memantau jejak audit log.

---

## 2. Architecture & Data Model Impact

### 2.1 Model `House` (`core/models.py`)
- Penambahan kolom:
  - `verification_status`: `PENDING` (Menunggu Validasi), `VERIFIED` (Terverifikasi), `REJECTED` (Ditolak). Default `VERIFIED` untuk data lama/admin, `PENDING` untuk input mandiri oleh User.
  - `rejection_reason`: Alasan jika ditolak oleh admin.
  - `verified_by`: ForeignKey ke `User` (Admin pemvalidasi).
  - `verified_at`: Timestamp validasi admin.

### 2.2 Model `SepticTank` (`core/models.py`)
- Penyesuaian `CONDITION_CHOICES`:
  - `('GOOD', 'Baik')`
  - `('REPAIR_NEEDED', 'Perlu Perbaikan')`
  - `('DAMAGED', 'Rusak')`
  - `('INACCESSIBLE', 'Tidak Dapat Diakses')`
  - `('FAIR', 'Cukup')`
  - `('POOR', 'Buruk')`

### 2.3 Model `Payment` (`billing/models.py`)
- Penambahan kolom:
  - `proof_image`: File unggahan gambar bukti bayar (`upload_to='payments/'`).
  - `user`: ForeignKey ke `User` (Warga pengunggah).
  - `service_plan`: ForeignKey ke `ServicePlan` (Paket layanan yang dipilih).
  - `status`: `PENDING` (Menunggu Verifikasi), `VERIFIED` (Terverifikasi), `REJECTED` (Ditolak).
  - `rejection_reason`: Alasan penolakan bukti bayar oleh admin.
  - `verified_at`: Timestamp verifikasi.

### 2.4 Model `ServiceEvidence` & `WorkOrder` (`scheduling/models.py`)
- `WorkOrder.status`: `ASSIGNED`, `IN_PROGRESS`, `SUBMITTED`, `VERIFIED`, `REJECTED`, `CANCELLED`.
- `ServiceEvidence`: `photo_before`, `photo_during`, `photo_after`, `volume_m3`, `signature`, `notes`, `latitude`, `longitude`.

### 2.5 Model `AuditLog` (`core/models.py`)
- Action tracking:
  - User: `CREATE_HOUSE`, `UPDATE_HOUSE`, `CREATE_PAYMENT`, `UPLOAD_PAYMENT_PROOF`.
  - Staff: `START_WORK`, `UPLOAD_ATTACHMENT`, `SUBMIT_WORK`.
  - Admin: `VERIFY_WORK`, `REJECT_WORK`, `VERIFY_HOUSE`, `REJECT_HOUSE`, `VERIFY_PAYMENT`, `REJECT_PAYMENT`, `CREATE_EMPLOYEE`, `UPDATE_EMPLOYEE`, `DISABLE_EMPLOYEE`, `ENABLE_EMPLOYEE`.

---

## 3. UI/UX & Workflow Design

### 3.1 User Workflow
1. **Pendaftaran Rumah Mandiri**:
   - Form pendaftaran rumah (`/rumah/tambah/`) oleh User otomatis berstatus `PENDING`.
   - Admin melihat notifikasi/daftar rumah pending untuk diverifikasi.
2. **Pengajuan Pembayaran Layanan**:
   - User memilih paket layanan aktif $\rightarrow$ memilih rumah $\rightarrow$ memilih invoice $\rightarrow$ mengunggah foto bukti transfer/bayar.
   - Status pembayaran: `PENDING`.
3. **Dashboard Warga**:
   - Menampilkan status rumah & tangki septik.
   - Menampilkan status verifikasi rumah & riwayat pembayaran.
   - Menampilkan tombol **Hubungi Admin via WhatsApp** (mengambil nomor dari `ADMIN_WHATSAPP_NUMBER` di settings).

### 3.2 Petugas Workflow
1. **Pekerjaan Lapangan**:
   - Petugas membuka dashboard `Pekerjaan Saya` $\rightarrow$ Klik "Mulai" (status berubah `IN_PROGRESS`).
   - Selesai kerja $\rightarrow$ Buka form upload bukti (Foto Sebelum, Saat, Sesudah + Kondisi Tangki Septik + Volume Tinja) $\rightarrow$ Klik "Kirim Laporan" (status `SUBMITTED`).

### 3.3 Admin Workflow
1. **Verifikasi Terpusat**:
   - Verifikasi Rumah (`/rumah/<pk>/verify/` & `/rumah/<pk>/reject/`).
   - Verifikasi Pembayaran (`/pembayaran/<pk>/verify/` & `/pembayaran/<pk>/reject/`).
   - Verifikasi Pekerjaan Lapangan (`/penjadwalan/workorder/<pk>/verify/` & `/reject/`).
2. **Penjadwalan Terpadu (Sesuai Requirement 13A)**:
   - Menghilangkan card/menu terpisah "Segera Dijadwalkan".
   - Menggabungkan daftar jadwal 7 hari ke depan dengan pagination (default 5 data per halaman).
   - Menyediakan tombol / form pembuatan periode layanan langsung di halaman penjadwalan.

---

## 4. Security & Access Control
- Proteksi decorator `@role_required` dan mixin `RoleRequiredMixin` di seluruh views.
- Validasi IDOR: User hanya dapat melihat dan bertransaksi pada data rumah miliknya sendiri.
- Validasi unggahan berkas: Hanya ekstensi gambar (`.jpg`, `.jpeg`, `.png`) dengan batas maksimal $5\text{MB}$.
- Pencatatan seluruh aksi keamanan ke `AuditLog`.

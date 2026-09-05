# SENJA PSU KUKAR — MASTER BLUEPRINT SYSTEM DESIGN

> **Dokumen ini adalah perancangan sistem menyeluruh (Full System Design) dari aplikasi SENJA PSU Kukar.**
> Berdasarkan investigasi codebase aktual, bukan asumsi. Berlaku sebagai referensi implementasi, dokumentasi teknis, QA, deployment, dan pengembangan selanjutnya.

**Versi:** 1.0.0  
**Tanggal:** 2026-09-05  
**Author:** System Design (Brainstorming + MCP Codebase Analysis)  
**Status:** FINAL DRAFT

---

## DAFTAR ISI

1. [Executive Summary](#1-executive-summary)
2. [Project Overview](#2-project-overview)
3. [Stakeholder Analysis](#3-stakeholder-analysis)
4. [Role & Access Control Design (RBAC)](#4-role--access-control-design-rbac)
5. [Business Process Design](#5-business-process-design)
6. [Requirement Specification](#6-requirement-specification)
7. [Domain Model](#7-domain-model)
8. [ERD — Entity Relationship Diagram](#8-erd--entity-relationship-diagram)
9. [Database Design Document (Data Dictionary)](#9-database-design-document-data-dictionary)
10. [Use Case Specification](#10-use-case-specification)
11. [State Machine / State Diagram](#11-state-machine--state-diagram)
12. [Architecture Design](#12-architecture-design)
13. [API Design](#13-api-design)
14. [Authentication & Authorization Design](#14-authentication--authorization-design)
15. [Security Design](#15-security-design)
16. [File Upload Design](#16-file-upload-design)
17. [Payment Design](#17-payment-design)
18. [Scheduling Design](#18-scheduling-design)
19. [Work Order Design](#19-work-order-design)
20. [Audit Log Design](#20-audit-log-design)
21. [Frontend Information Architecture](#21-frontend-information-architecture)
22. [Business Rule Catalog](#22-business-rule-catalog)
23. [Validation Matrix](#23-validation-matrix)
24. [Testing Strategy & Test Cases](#24-testing-strategy--test-cases)
25. [Deployment Design](#25-deployment-design)
26. [Architecture Decision Records (ADR)](#26-architecture-decision-records-adr)
27. [Risk Register](#27-risk-register)
28. [Traceability Matrix](#28-traceability-matrix)
29. [Implementation Roadmap](#29-implementation-roadmap)

---

## 1. Executive Summary

**SENJA PSU Kukar** (Sistem Informasi Layanan Penyedotan Septic Tank — Prasarana Sarana Utilitas Kabupaten Kutai Kartanegara) adalah sistem informasi berbasis web untuk digitalisasi layanan penyedotan tinja terjadwal di wilayah Kabupaten Kutai Kartanegara, Kalimantan Timur.

Sistem ini menggantikan proses pencatatan manual dengan platform digital terintegrasi yang mencakup:
- Pendataan rumah dan septic tank warga
- Manajemen paket dan cicilan pembayaran layanan (36 bulan)
- Penjadwalan penyedotan tinja secara sistematis
- Penugasan dan pelaporan kerja petugas lapangan
- Verifikasi dan audit trail oleh Admin

**Stack Teknologi:** Python 3.12+ / Django 4.2+, SQLite3 (dev), Crispy Forms Bootstrap 5, WhiteNoise Static, Vanilla CSS.

---

## 2. Project Overview

### 2.1 Nama Sistem

**SENJA PSU Kukar**  
Kepanjangan resmi: **Sistem Informasi Layanan Penyedotan Septic Tank — Prasarana Sarana Utilitas Kabupaten Kutai Kartanegara**  
*(Berdasarkan header file `settings.py`: "Sistem Informasi Pembayaran dan Penjadwalan Sedot Tinja — Dinas Perumahan dan Kawasan Permukiman, Kabupaten Kutai Kartanegara")*

### 2.2 Latar Belakang

Sebelum SENJA PSU Kukar, seluruh proses layanan sedot tinja di Dinas PKP Kukar dilakukan secara manual:

| Permasalahan | Kondisi Manual | Solusi SENJA |
|---|---|---|
| Pendataan Rumah | Kertas/spreadsheet, rawan duplikat | Database terpusat, verifikasi berlapis |
| Penjadwalan | Manual, tidak ada notifikasi | Penjadwalan otomatis per periode layanan |
| Pembayaran | Kwitansi manual, sulit tracking | Invoice digital, cicilan 36 bulan |
| Penugasan Petugas | Via telepon/WA, tidak terstruktur | Work Order digital, tracking status real-time |
| Bukti Pekerjaan | Foto di HP petugas, tidak tersimpan | Upload terpusat, foto 3 fase + tanda tangan |
| Audit | Tidak ada rekam jejak | AuditLog untuk semua aksi sensitif |
| Monitoring | Tidak ada dashboard | Dashboard per role (Admin/Petugas/Warga) |

### 2.3 Tujuan Sistem

1. **Pendataan Rumah:** Mendaftarkan dan memverifikasi data rumah & septic tank warga.
2. **Manajemen Paket:** Mengelola paket tarif layanan dan periode cicilan 36 bulan.
3. **Pembayaran:** Mencatat pembayaran mandiri warga dan verifikasi oleh Admin.
4. **Penjadwalan:** Menjadwalkan penyedotan tinja berdasarkan periode layanan.
5. **Penugasan Petugas:** Membuat Work Order dan menugaskan petugas lapangan.
6. **Pelaksanaan & Dokumentasi:** Petugas mengisi laporan dan mengunggah bukti lapangan.
7. **Verifikasi:** Admin memvalidasi hasil pekerjaan petugas.
8. **Monitoring & Audit:** Dashboard lengkap dan audit trail semua aksi sensitif.

### 2.4 Scope Sistem

**In Scope:**
- Autentikasi & RBAC (Admin, Petugas, Warga, Koordinator)
- Manajemen data Rumah + SepticTank
- Verifikasi pendaftaran rumah oleh Admin
- Manajemen ServicePlan (paket layanan)
- Manajemen ServicePeriod (periode 36 bulan)
- Manajemen Invoice (tagihan bulanan)
- Pembayaran mandiri warga + upload bukti
- Verifikasi pembayaran oleh Admin
- Penjadwalan penyedotan (ServiceSchedule)
- Work Order (penugasan petugas)
- ServiceEvidence (foto 3 fase + tanda tangan + GPS)
- Verifikasi/penolakan Work Order oleh Admin
- Audit Log seluruh aksi sensitif
- Dashboard per role
- WhatsApp Admin (kontak langsung)

**Out of Scope:**
- Payment gateway otomatis (Midtrans/Xendit)
- Notifikasi push (SMS/Email otomatis)
- Mobile app (Android/iOS native)
- Integrasi GIS/peta wilayah
- Multi-tenant / multi-kelurahan (saat ini pilot Kelurahan Panji)
- Manajemen armada kendaraan
- Laporan keuangan akuntansi

---

## 3. Stakeholder Analysis

### 3.1 Warga / Masyarakat (User — role: CUSTOMER)

| Aspek | Detail |
|---|---|
| Tujuan | Mendaftarkan rumah, membayar cicilan, memantau jadwal layanan |
| Kebutuhan | Dashboard personal, status verifikasi rumah, riwayat pembayaran, jadwal penyedotan |
| Hak Akses | Data rumah sendiri, invoice rumah sendiri, pembayaran mandiri, hubungi Admin |
| Responsibility | Mengisi data rumah dengan benar, membayar cicilan tepat waktu |
| Risiko | IDOR akses data rumah orang lain, manipulasi status pembayaran |

### 3.2 Petugas Lapangan (role: EMPLOYEE)

| Aspek | Detail |
|---|---|
| Tujuan | Melihat tugas harian, melaporkan hasil pekerjaan lapangan |
| Kebutuhan | Daftar Work Order, detail alamat rumah, form upload bukti, GPS input |
| Hak Akses | Daftar Work Order (semua WO jika role EMPLOYEE), upload bukti, mulai/submit pekerjaan |
| Responsibility | Mengunggah foto 3 fase, kondisi septic tank, tanda tangan warga |
| Risiko | Upload file berbahaya, manipulasi status WO |

### 3.3 Administrator (role: ADMIN)

| Aspek | Detail |
|---|---|
| Tujuan | Mengelola seluruh sistem — data, verifikasi, jadwal, laporan |
| Kebutuhan | Dashboard penuh, verifikasi rumah/pembayaran/pekerjaan, manajemen petugas & paket |
| Hak Akses | Full access semua modul |
| Responsibility | Memastikan data valid, jadwal tepat, bukti memadai sebelum Work Done |
| Risiko | Privilege abuse, kesalahan verifikasi |

### 3.4 Koordinator (role: COORDINATOR)

| Aspek | Detail |
|---|---|
| Tujuan | Koordinasi jadwal dan petugas |
| Kebutuhan | View jadwal, view pekerjaan, koordinasi tim |
| Hak Akses | Read-only sebagian besar fitur (saat ini belum fully implemented) |
| Status | Defined dalam model User, belum ada UI/flow khusus |

---

## 4. Role & Access Control Design (RBAC)

### 4.1 Role Matrix Lengkap

| Fitur | CUSTOMER | EMPLOYEE | COORDINATOR | ADMIN |
|---|:---:|:---:|:---:|:---:|
| **Autentikasi** | | | | |
| Login | ✓ | ✓ | ✓ | ✓ |
| Logout | ✓ | ✓ | ✓ | ✓ |
| **Rumah (House)** | | | | |
| Daftar rumah (semua) | — | — | — | ✓ |
| Tambah rumah (mandiri) | ✓ | — | — | ✓ |
| Lihat rumah sendiri | ✓ | — | — | ✓ |
| Edit rumah sendiri | ✓ | — | — | ✓ |
| Verifikasi rumah | — | — | — | ✓ |
| Tolak rumah | — | — | — | ✓ |
| **SepticTank** | | | | |
| Tambah septic tank | — | — | — | ✓ |
| Edit septic tank | — | — | — | ✓ |
| **ServicePlan** | | | | |
| Lihat daftar paket | ✓ | — | — | ✓ |
| Kelola paket | — | — | — | ✓ |
| **ServicePeriod** | | | | |
| Lihat semua periode | — | — | — | ✓ |
| Buat periode layanan | — | — | — | ✓ |
| Lihat periode sendiri | ✓ | — | — | ✓ |
| **Invoice** | | | | |
| Lihat invoice sendiri | ✓ | — | — | ✓ |
| Lihat semua invoice | — | — | — | ✓ |
| **Pembayaran** | | | | |
| Pembayaran mandiri | ✓ | — | — | — |
| Bayar invoice (admin) | — | — | — | ✓ |
| Upload bukti bayar | ✓ | — | — | — |
| Verifikasi pembayaran | — | — | — | ✓ |
| Tolak pembayaran | — | — | — | ✓ |
| **Penjadwalan** | | | | |
| Lihat jadwal (7 hari) | ✓ | ✓ | ✓ | ✓ |
| Buat jadwal | — | — | — | ✓ |
| **Work Order** | | | | |
| Lihat daftar WO | — | ✓ | ✓ | ✓ |
| Buat WO | — | — | — | ✓ |
| Mulai WO (start) | — | ✓ | — | ✓ |
| Upload bukti pekerjaan | — | ✓ | — | — |
| Submit pekerjaan | — | ✓ | — | — |
| Verifikasi pekerjaan | — | — | — | ✓ |
| Tolak pekerjaan | — | — | — | ✓ |
| **Petugas (Employee)** | | | | |
| Lihat daftar petugas | — | — | — | ✓ |
| Tambah petugas | — | — | — | ✓ |
| Edit petugas | — | — | — | ✓ |
| **Audit Log** | | | | |
| Lihat audit log | — | — | — | ✓ |
| **Dashboard** | | | | |
| Dashboard Warga | ✓ | — | — | — |
| Dashboard Petugas | — | ✓ | — | — |
| Dashboard Admin | — | — | — | ✓ |

### 4.2 Role Check Implementation

```python
# Berdasarkan codebase aktual (core/models.py)
class User(AbstractUser):
    ROLE_CHOICES = [
        ('ADMIN', 'Admin'),
        ('CUSTOMER', 'Masyarakat'),
        ('EMPLOYEE', 'Petugas'),
        ('COORDINATOR', 'Koordinator'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='CUSTOMER')

    @property
    def is_admin(self): return self.role == 'ADMIN'
    @property
    def is_field_employee(self): return self.role == 'EMPLOYEE'
    @property
    def is_customer_user(self): return self.role == 'CUSTOMER'
```

---

## 5. Business Process Design

### BP-01: Registrasi & Login

| Field | Detail |
|---|---|
| **ID** | BP-01 |
| **Nama** | Autentikasi Pengguna |
| **Actor** | Semua Role |
| **Precondition** | Akun sudah dibuat (Admin untuk Petugas, mandiri/Admin untuk Warga) |
| **Trigger** | Pengguna membuka URL `/auth/login/` |
| **Input** | Username, Password |
| **Main Flow** | 1. Buka form login → 2. Isi kredensial → 3. Submit → 4. Verifikasi oleh Django auth → 5. Redirect ke dashboard sesuai role |
| **Alternative** | Warga mendaftar rumah mandiri (membuat akun sekaligus) |
| **Exception** | Kredensial salah → tampilkan error; akun tidak aktif → tolak |
| **Output** | Session aktif, redirect ke `/dashboard/` |
| **Audit** | `LOGIN` dicatat di AuditLog |

### BP-02: Input Data Rumah (oleh Warga Mandiri)

| Field | Detail |
|---|---|
| **ID** | BP-02 |
| **Actor** | CUSTOMER, ADMIN |
| **Precondition** | Pengguna login |
| **Trigger** | Klik "Daftarkan Rumah Saya" di dashboard warga |
| **Input** | Nama KK, NIK, telepon, email, alamat, RT/RW, koordinat GPS |
| **Main Flow** | 1. Buka form `/rumah/tambah/` → 2. Isi data → 3. Submit → 4. House dibuat dengan `verification_status=PENDING` → 5. Admin dinotifikasi |
| **Database Impact** | INSERT ke tabel `core_house` |
| **Audit** | `CREATE_HOUSE` |
| **Output** | Rumah tersimpan, status PENDING |

### BP-03: Verifikasi Rumah oleh Admin

| Field | Detail |
|---|---|
| **ID** | BP-03 |
| **Actor** | ADMIN |
| **Precondition** | Rumah dengan status PENDING ada |
| **Main Flow** | 1. Admin buka detail rumah → 2. Periksa data → 3. Klik Verifikasi / Tolak |
| **Verifikasi Flow** | `verification_status=VERIFIED`, `verified_by=request.user`, `verified_at=now()` |
| **Tolak Flow** | `verification_status=REJECTED`, isi `rejection_reason` |
| **Audit** | `VERIFY_HOUSE` atau `REJECT_HOUSE` |
| **Business Rule** | BR-001: Rumah baru harus diverifikasi Admin |

### BP-04: Pembuatan Periode Layanan (ServicePeriod)

| Field | Detail |
|---|---|
| **ID** | BP-04 |
| **Actor** | ADMIN |
| **Precondition** | Rumah VERIFIED, SepticTank sudah ada, ServicePlan aktif |
| **Input** | SepticTank, ServicePlan, tanggal mulai, tanggal jatuh tempo penyedotan |
| **Main Flow** | 1. Admin pilih rumah & paket → 2. Sistem auto-generate 36 Invoice → 3. `ServicePeriod` dibuat |
| **Database Impact** | INSERT ke `billing_serviceperiod` + 36 INSERT ke `billing_invoice` |
| **Business Rule** | BR-009: Invoice dihasilkan otomatis sesuai `payment_period` dari ServicePlan |

### BP-05: Pembayaran Mandiri Warga

| Field | Detail |
|---|---|
| **ID** | BP-05 |
| **Actor** | CUSTOMER |
| **Precondition** | Warga login, memiliki invoice UNPAID |
| **Input** | Jumlah bayar, metode bayar, nomor referensi, bukti transfer (gambar) |
| **Main Flow** | 1. Warga buka `/pembayaran/mandiri/` → 2. Isi form → 3. Upload bukti → 4. `Payment` dibuat dengan `status=PENDING` |
| **Audit** | `CREATE_PAYMENT` + `UPLOAD_PAYMENT_PROOF` |
| **Business Rule** | BR-002, BR-003 |

### BP-06: Verifikasi Pembayaran oleh Admin

| Field | Detail |
|---|---|
| **ID** | BP-06 |
| **Actor** | ADMIN |
| **Main Flow** | 1. Admin lihat daftar payment PENDING → 2. Periksa bukti → 3. Verifikasi / Tolak |
| **Verifikasi Impact** | `Payment.status=VERIFIED` → invoice terkait jadi `PAID` → update `ServicePeriod.paid_amount` |
| **Audit** | `VERIFY_PAYMENT` atau `REJECT_PAYMENT` |

### BP-07: Penjadwalan Penyedotan

| Field | Detail |
|---|---|
| **ID** | BP-07 |
| **Actor** | ADMIN |
| **Precondition** | ServicePeriod ada, `service_status` bukan COMPLETED |
| **Input** | ServicePeriod, tanggal jadwal, waktu (opsional) |
| **Main Flow** | 1. Admin buka `/jadwal/buat/` → 2. Pilih periode layanan → 3. Set tanggal jadwal → 4. `ServiceSchedule` dibuat |
| **Database Impact** | INSERT ke `scheduling_serviceschedule`, UPDATE `service_period.service_status=SCHEDULED` |

### BP-08: Penugasan Petugas (Work Order)

| Field | Detail |
|---|---|
| **ID** | BP-08 |
| **Actor** | ADMIN |
| **Precondition** | ServiceSchedule ada, Employee ACTIVE tersedia |
| **Input** | ServiceSchedule, Employee |
| **Main Flow** | 1. Admin buka detail jadwal → 2. Buat Work Order → 3. Pilih petugas → 4. WO dibuat dengan `status=ASSIGNED` |
| **Audit** | `CREATE_WORK` |

### BP-09: Pelaksanaan Pekerjaan oleh Petugas

| Field | Detail |
|---|---|
| **ID** | BP-09 |
| **Actor** | EMPLOYEE |
| **Main Flow** | 1. Petugas login → 2. Lihat daftar WO → 3. Klik "Mulai" → 4. `status=IN_PROGRESS`, `start_time=now()` |
| **Audit** | `START_WORK` |
| **Business Rule** | BR-004: `wo.employee` diperbarui ke petugas yang memulai |

### BP-10: Upload Bukti & Submit Pekerjaan

| Field | Detail |
|---|---|
| **ID** | BP-10 |
| **Actor** | EMPLOYEE |
| **Precondition** | WO status IN_PROGRESS |
| **Input** | Foto sebelum, saat, sesudah pengerjaan; kondisi septic tank; volume m³; tanda tangan warga; catatan; GPS |
| **Main Flow** | 1. Petugas isi form di halaman detail WO → 2. Upload foto → 3. Submit → 4. `ServiceEvidence` dibuat, `WO.status=SUBMITTED` |
| **Audit** | `UPLOAD_ATTACHMENT` + `SUBMIT_WORK` |

### BP-11: Verifikasi / Penolakan Pekerjaan oleh Admin

| Field | Detail |
|---|---|
| **ID** | BP-11 |
| **Actor** | ADMIN |
| **Precondition** | WO status SUBMITTED |
| **Verifikasi Flow** | `WO.status=VERIFIED`, `ServiceSchedule.status=COMPLETED`, `ServicePeriod.service_status=COMPLETED`, `SepticTank.last_service_date=today` |
| **Penolakan Flow** | `WO.status=REJECTED`, isi `rejection_reason`; petugas bisa resubmit |
| **Audit** | `VERIFY_WORK` atau `REJECT_WORK` |
| **Business Rule** | BR-005: Hanya Admin yang dapat memverifikasi pekerjaan |

---

## 6. Requirement Specification

### 6.1 Functional Requirements

| ID | Deskripsi |
|---|---|
| **FR-001** | Pengguna dapat login menggunakan username dan password |
| **FR-002** | Pengguna dapat logout dari sistem |
| **FR-003** | Warga dapat mendaftarkan rumah secara mandiri dengan status PENDING |
| **FR-004** | Admin dapat melihat daftar semua rumah |
| **FR-005** | Admin dapat memverifikasi data rumah (VERIFIED/REJECTED) |
| **FR-006** | Admin dapat menambahkan data septic tank untuk rumah |
| **FR-007** | Admin dapat mengelola paket layanan (ServicePlan) |
| **FR-008** | Admin dapat membuat periode layanan (ServicePeriod) dengan auto-generate invoice |
| **FR-009** | Warga dapat melihat invoice rumah sendiri |
| **FR-010** | Admin dapat mencatat pembayaran via invoice (payment_create) |
| **FR-011** | Warga dapat melakukan pembayaran mandiri dengan upload bukti |
| **FR-012** | Admin dapat memverifikasi atau menolak pembayaran |
| **FR-013** | Admin dapat membuat jadwal penyedotan (ServiceSchedule) |
| **FR-014** | Admin dapat membuat Work Order dan menugaskan petugas |
| **FR-015** | Petugas dapat melihat daftar Work Order yang ditugaskan |
| **FR-016** | Petugas dapat memulai pengerjaan (status IN_PROGRESS) |
| **FR-017** | Petugas dapat mengunggah bukti pekerjaan (3 foto, tanda tangan, GPS, volume) |
| **FR-018** | Petugas dapat mencatat kondisi septic tank saat pengerjaan |
| **FR-019** | Petugas dapat submit pekerjaan untuk diverifikasi |
| **FR-020** | Admin dapat memverifikasi atau menolak laporan pekerjaan |
| **FR-021** | Sistem memperbarui status ServicePeriod dan SepticTank otomatis setelah WO VERIFIED |
| **FR-022** | Setiap aksi sensitif dicatat dalam AuditLog |
| **FR-023** | Dashboard Warga menampilkan: jadwal, invoice, status rumah, riwayat pembayaran |
| **FR-024** | Dashboard Petugas menampilkan: WO aktif, daftar tugas |
| **FR-025** | Dashboard Admin menampilkan: ringkasan sistem, WO pending, pembayaran pending |
| **FR-026** | Warga dapat menghubungi Admin via WhatsApp melalui tombol di dashboard |
| **FR-027** | Admin dapat melihat Audit Log lengkap dengan filter |
| **FR-028** | URL lama `/masyarakat/` dan `/wilayah/` redirect ke `/rumah/` (backward compatibility) |
| **FR-029** | Warga hanya dapat mengakses data rumah miliknya sendiri |
| **FR-030** | Halaman jadwal menampilkan jadwal 7 hari ke depan dengan paginasi 5/halaman |

### 6.2 Non-Functional Requirements

| ID | Aspek | Deskripsi |
|---|---|---|
| **NFR-001** | Security | CSRF protection aktif di semua form POST |
| **NFR-002** | Security | IDOR prevention — warga hanya akses data milik sendiri |
| **NFR-003** | Security | Password di-hash menggunakan Django PBKDF2 |
| **NFR-004** | Security | File upload dibatasi MIME type (image/*) dan ukuran max 5MB |
| **NFR-005** | Auditability | Semua aksi sensitif tercatat di AuditLog dengan IP address |
| **NFR-006** | Usability | Antarmuka Bahasa Indonesia |
| **NFR-007** | Timezone | Asia/Makassar (WITA, UTC+8) |
| **NFR-008** | Performance | Paginasi 5 item/halaman untuk jadwal, 10+ untuk tabel admin |
| **NFR-009** | Reliability | SQLite untuk dev; migrasi ke PostgreSQL untuk production direkomendasikan |
| **NFR-010** | Maintainability | Struktur modular Django (core, billing, scheduling, employees, dashboard) |
| **NFR-011** | Availability | WhiteNoise untuk static file serving |
| **NFR-012** | Localization | Django `LANGUAGE_CODE = 'id'` |

---

## 7. Domain Model

### 7.1 Entities (berdasarkan codebase aktual)

| Entity | Module | Keterangan |
|---|---|---|
| `User` | core | Custom user dengan RBAC (AbstractUser) |
| `House` | core | Rumah + identitas warga + wilayah (terpadu) |
| `SepticTank` | core | Data teknis tangki septik per rumah |
| `AuditLog` | core | Rekam jejak aksi sensitif |
| `ServicePlan` | billing | Paket tarif layanan |
| `ServicePeriod` | billing | Periode layanan 36 bulan |
| `Invoice` | billing | Tagihan bulanan (36 per periode) |
| `Payment` | billing | Catatan pembayaran per invoice |
| `Employee` | employees | Data petugas lapangan |
| `ServiceSchedule` | scheduling | Jadwal penyedotan |
| `WorkOrder` | scheduling | Perintah kerja petugas |
| `ServiceEvidence` | scheduling | Bukti pekerjaan (foto, GPS, TTD) |

### 7.2 Relasi Antar Entity

```
User (1) ──── (0..1) House              [OneToOne via user FK]
User (1) ──── (0..1) Employee           [OneToOne via user FK]
House (1) ─── (0..1) SepticTank        [OneToOne CASCADE]
SepticTank (1) ─── (N) ServicePeriod   [ForeignKey PROTECT]
ServicePlan (1) ── (N) ServicePeriod   [ForeignKey PROTECT]
ServicePeriod (1) ─ (N) Invoice        [ForeignKey CASCADE]
Invoice (1) ───── (N) Payment          [ForeignKey PROTECT]
ServicePeriod (1) ─ (1) ServiceSchedule [OneToOne CASCADE]
ServiceSchedule (1) (1) WorkOrder      [OneToOne CASCADE]
Employee (1) ──── (N) WorkOrder        [ForeignKey PROTECT]
WorkOrder (1) ─── (1) ServiceEvidence  [OneToOne CASCADE]
User (1) ──── (N) AuditLog             [ForeignKey SET_NULL]
```

---

## 8. ERD — Entity Relationship Diagram

### 8.1 Conceptual ERD

```mermaid
erDiagram
    USER ||--o| HOUSE : "memiliki"
    USER ||--o| EMPLOYEE : "adalah"
    HOUSE ||--o| SEPTICTANK : "memiliki"
    SEPTICTANK ||--o{ SERVICEPERIOD : "dilayani"
    SERVICEPLAN ||--o{ SERVICEPERIOD : "menerapkan"
    SERVICEPERIOD ||--o{ INVOICE : "menghasilkan"
    INVOICE ||--o{ PAYMENT : "dibayar"
    SERVICEPERIOD ||--o| SERVICESCHEDULE : "memiliki jadwal"
    SERVICESCHEDULE ||--o| WORKORDER : "memiliki WO"
    EMPLOYEE ||--o{ WORKORDER : "ditugaskan"
    WORKORDER ||--o| SERVICEEVIDENCE : "memiliki bukti"
    USER ||--o{ AUDITLOG : "mencatat"
```

### 8.2 Logical ERD (Physical Table Names)

```
┌─────────────────────────────────────────────┐
│                  core_user                  │
│─────────────────────────────────────────────│
│ id UUID PK                                  │
│ username VARCHAR(150) UNIQUE                │
│ email VARCHAR(254)                          │
│ password VARCHAR(128)                       │
│ role VARCHAR(20) [ADMIN|CUSTOMER|EMPLOYEE|COORDINATOR] │
│ is_active BOOLEAN                           │
│ first_name, last_name VARCHAR(150)          │
│ date_joined, last_login TIMESTAMP           │
└─────────────┬───────────────────────────────┘
              │ 1:1 (user FK)
      ┌───────┴────────┐        ┌──────────────────────┐
      │   core_house   │        │   employees_employee  │
      │────────────────│        │──────────────────────│
      │ id UUID PK     │        │ id UUID PK            │
      │ user_id UUID FK│◄───────│ user_id UUID FK       │
      │ head_of_family │        │ name VARCHAR(150)     │
      │ family_name    │        │ employee_code VARCHAR(20) UNIQUE │
      │ nik VARCHAR(16)│        │ phone VARCHAR(20)     │
      │ phone, email   │        │ employee_role [FIELD|COORDINATOR|DRIVER] │
      │ address, rt, rw│        │ status [ACTIVE|INACTIVE] │
      │ kelurahan, kecamatan    │ created_at, updated_at │
      │ kabupaten, provinsi     └──────────┬───────────┘
      │ latitude, longitude DECIMAL(10,7)  │ 1:N
      │ verification_status [PENDING|VERIFIED|REJECTED]  │
      │ rejection_reason TEXT  │           │
      │ verified_by UUID FK    │   ┌───────┴──────────────────┐
      │ verified_at TIMESTAMP  │   │  scheduling_workorder    │
      │ status [ACTIVE|INACTIVE]│  │──────────────────────────│
      │ created_at, updated_at  │  │ id UUID PK               │
      └─────────┬───────────────┘  │ schedule_id UUID FK 1:1  │
                │ 1:1              │ employee_id UUID FK       │
      ┌─────────┴───────────────┐  │ wo_number VARCHAR(30) UNIQUE │
      │   core_septictank       │  │ start_time, end_time TIMESTAMP │
      │─────────────────────────│  │ status [ASSIGNED|IN_PROGRESS|SUBMITTED|VERIFIED|REJECTED|CANCELLED] │
      │ id UUID PK              │  │ volume_m3 DECIMAL(6,2)   │
      │ house_id UUID FK 1:1    │  │ notes TEXT               │
      │ capacity_m3 DECIMAL(6,2)│  │ submitted_at TIMESTAMP   │
      │ tank_type [CONVENTIONAL|BIOFILTER|OTHER] │ verified_by UUID FK    │
      │ condition [GOOD|FAIR|POOR|REPAIR_NEEDED|DAMAGED|INACCESSIBLE] │ verified_at TIMESTAMP  │
      │ construction_year INT   │  │ rejection_reason TEXT    │
      │ last_service_date DATE  │  │ created_at, updated_at   │
      │ created_at, updated_at  │  └────────────┬─────────────┘
      └─────────┬───────────────┘               │ 1:1
                │ 1:N              ┌────────────┴───────────────────┐
      ┌─────────┴───────────────┐  │  scheduling_serviceevidence    │
      │  billing_serviceperiod  │  │────────────────────────────────│
      │─────────────────────────│  │ id UUID PK                     │
      │ id UUID PK              │  │ work_order_id UUID FK 1:1      │
      │ septic_tank_id UUID FK  │  │ photo_before ImageField        │
      │ service_plan_id UUID FK │  │ photo_during ImageField        │
      │ start_date, end_date DATE│ │ photo_after ImageField         │
      │ service_due_date DATE   │  │ signature ImageField           │
      │ total_amount DECIMAL(12,2)  │ latitude, longitude DECIMAL  │
      │ paid_amount DECIMAL     │  │ recorded_at TIMESTAMP          │
      │ remaining_amount DECIMAL│  │ notes TEXT                     │
      │ payment_status [UNPAID|PARTIAL|PAID|OVERDUE] │ created_at             │
      │ service_status [UPCOMING|DUE_SOON|DUE|SCHEDULED|COMPLETED|OVERDUE] │
      │ status [ACTIVE|CLOSED]  │
      │ created_at, updated_at  │
      └─────────┬───────────────┘
                │ 1:N          1:1
      ┌─────────┴────┐  ┌──────────────────────────────┐
      │billing_invoice│  │ scheduling_serviceschedule   │
      │───────────────│  │──────────────────────────────│
      │ id UUID PK    │  │ id UUID PK                   │
      │ service_period_id FK│ service_period_id UUID FK 1:1│
      │ invoice_number VARCHAR(30) UNIQUE│ scheduled_date DATE        │
      │ period_start, period_end DATE│ scheduled_time TIME (nullable) │
      │ amount DECIMAL(12,2)   │  │ status [PENDING|SCHEDULED|RESCHEDULED|COMPLETED|CANCELLED] │
      │ due_date DATE           │  │ notes TEXT                   │
      │ status [UNPAID|PAID|OVERDUE]│ created_at, updated_at      │
      │ created_at, updated_at  │  └──────────────────────────────┘
      └─────────┬─────┘
                │ 1:N
      ┌─────────┴───────────────┐
      │    billing_payment      │
      │─────────────────────────│
      │ id UUID PK              │
      │ invoice_id UUID FK      │
      │ amount DECIMAL(12,2)    │
      │ payment_method [CASH|TRANSFER|QRIS|OTHER] │
      │ reference_number VARCHAR(100) │
      │ paid_at TIMESTAMP       │
      │ verified_by VARCHAR(100)│
      │ proof_image ImageField  │
      │ user_id UUID FK (nullable) │
      │ service_plan_id UUID FK (nullable) │
      │ rejection_reason TEXT   │
      │ status [PENDING|VERIFIED|REJECTED] │
      │ notes TEXT              │
      │ created_at, updated_at  │
      └─────────────────────────┘
```

---

## 9. Database Design Document (Data Dictionary)

### Table: `core_user`
| Column | Type | Null | Default | Keterangan |
|---|---|---|---|---|
| id | UUID | NO | uuid4 | PK |
| username | VARCHAR(150) | NO | — | UNIQUE, login credential |
| email | VARCHAR(254) | YES | '' | Opsional |
| password | VARCHAR(128) | NO | — | PBKDF2 hashed |
| role | VARCHAR(20) | NO | 'CUSTOMER' | ADMIN\|CUSTOMER\|EMPLOYEE\|COORDINATOR |
| is_active | BOOLEAN | NO | TRUE | Soft deactivate |
| first_name | VARCHAR(150) | YES | '' | |
| last_name | VARCHAR(150) | YES | '' | |
| date_joined | TIMESTAMP | NO | now() | |
| last_login | TIMESTAMP | YES | NULL | |

**Index:** `username` (UNIQUE), `role`

---

### Table: `core_house`
| Column | Type | Null | Default | Keterangan |
|---|---|---|---|---|
| id | UUID | NO | uuid4 | PK |
| user_id | UUID | YES | NULL | FK → core_user SET_NULL |
| head_of_family | VARCHAR(150) | NO | '' | Nama KK |
| family_name | VARCHAR(150) | YES | '' | |
| nik | VARCHAR(16) | YES | '' | |
| phone | VARCHAR(20) | NO | '' | |
| email | VARCHAR(254) | YES | '' | |
| house_number | VARCHAR(20) | YES | '' | |
| address | TEXT | NO | — | |
| rt | VARCHAR(10) | NO | '01' | |
| rw | VARCHAR(10) | NO | '01' | |
| kelurahan | VARCHAR(100) | NO | 'Kelurahan Panji' | |
| kecamatan | VARCHAR(100) | NO | 'Tenggarong' | |
| kabupaten | VARCHAR(100) | NO | 'Kabupaten Kutai Kartanegara' | |
| provinsi | VARCHAR(100) | NO | 'Kalimantan Timur' | |
| latitude | DECIMAL(10,7) | YES | NULL | |
| longitude | DECIMAL(10,7) | YES | NULL | |
| verification_status | VARCHAR(20) | NO | 'VERIFIED' | PENDING\|VERIFIED\|REJECTED |
| rejection_reason | TEXT | YES | '' | |
| verified_by_id | UUID | YES | NULL | FK → core_user SET_NULL |
| verified_at | TIMESTAMP | YES | NULL | |
| status | VARCHAR(20) | NO | 'ACTIVE' | ACTIVE\|INACTIVE |
| created_at | TIMESTAMP | NO | now() | |
| updated_at | TIMESTAMP | NO | now() | auto_now |

**Index:** `user_id`, `rt`, `rw`, `verification_status`

---

### Table: `core_septictank`
| Column | Type | Null | Default | Keterangan |
|---|---|---|---|---|
| id | UUID | NO | uuid4 | PK |
| house_id | UUID | NO | — | FK → core_house CASCADE, UNIQUE |
| capacity_m3 | DECIMAL(6,2) | YES | NULL | |
| tank_type | VARCHAR(20) | NO | 'CONVENTIONAL' | |
| condition | VARCHAR(20) | NO | 'GOOD' | GOOD\|FAIR\|POOR\|REPAIR_NEEDED\|DAMAGED\|INACCESSIBLE |
| construction_year | INTEGER | YES | NULL | |
| last_service_date | DATE | YES | NULL | Diperbarui otomatis setelah WO VERIFIED |
| created_at | TIMESTAMP | NO | now() | |
| updated_at | TIMESTAMP | NO | now() | |

---

### Table: `billing_serviceplan`
| Column | Type | Null | Default | Keterangan |
|---|---|---|---|---|
| id | UUID | NO | uuid4 | PK |
| plan_code | VARCHAR(20) | NO | — | UNIQUE |
| plan_name | VARCHAR(100) | NO | — | |
| total_amount | DECIMAL(12,2) | NO | — | Total biaya per periode |
| service_interval | INTEGER | NO | 3 | Interval layanan (satuan) |
| service_interval_unit | VARCHAR(10) | NO | 'YEAR' | YEAR\|MONTH |
| payment_period | INTEGER | NO | 36 | Jumlah bulan cicilan |
| payment_frequency | VARCHAR(20) | NO | 'MONTHLY' | |
| status | VARCHAR(20) | NO | 'ACTIVE' | |
| created_at, updated_at | TIMESTAMP | | | |

---

### Table: `billing_serviceperiod`
| Column | Type | Null | Default | Keterangan |
|---|---|---|---|---|
| id | UUID | NO | uuid4 | PK |
| septic_tank_id | UUID | NO | — | FK → core_septictank PROTECT |
| service_plan_id | UUID | NO | — | FK → billing_serviceplan PROTECT |
| start_date | DATE | NO | — | |
| end_date | DATE | NO | — | |
| service_due_date | DATE | NO | — | Tanggal jatuh tempo penyedotan |
| total_amount | DECIMAL(12,2) | NO | — | Snapshot dari ServicePlan |
| paid_amount | DECIMAL(12,2) | NO | 0 | |
| remaining_amount | DECIMAL(12,2) | NO | — | Dihitung otomatis |
| payment_status | VARCHAR(20) | NO | 'UNPAID' | |
| service_status | VARCHAR(20) | NO | 'UPCOMING' | |
| status | VARCHAR(20) | NO | 'ACTIVE' | |
| created_at, updated_at | TIMESTAMP | | | |

---

### Table: `billing_invoice`
| Column | Type | Null | Default | Keterangan |
|---|---|---|---|---|
| id | UUID | NO | uuid4 | PK |
| service_period_id | UUID | NO | — | FK → billing_serviceperiod CASCADE |
| invoice_number | VARCHAR(30) | NO | — | UNIQUE |
| period_start | DATE | NO | — | |
| period_end | DATE | NO | — | |
| amount | DECIMAL(12,2) | NO | — | Snapshot monthly_amount |
| due_date | DATE | NO | — | |
| status | VARCHAR(10) | NO | 'UNPAID' | UNPAID\|PAID\|OVERDUE |
| created_at, updated_at | TIMESTAMP | | | |

---

### Table: `billing_payment`
| Column | Type | Null | Default | Keterangan |
|---|---|---|---|---|
| id | UUID | NO | uuid4 | PK |
| invoice_id | UUID | NO | — | FK → billing_invoice PROTECT |
| amount | DECIMAL(12,2) | NO | — | |
| payment_method | VARCHAR(20) | NO | 'CASH' | CASH\|TRANSFER\|QRIS\|OTHER |
| reference_number | VARCHAR(100) | YES | '' | |
| paid_at | TIMESTAMP | NO | now() | |
| verified_by | VARCHAR(100) | YES | '' | Username admin yang verifikasi |
| proof_image | VARCHAR(100) | YES | NULL | ImageField (path relatif) |
| user_id | UUID | YES | NULL | FK → core_user SET_NULL |
| service_plan_id | UUID | YES | NULL | FK → billing_serviceplan SET_NULL |
| rejection_reason | TEXT | YES | '' | |
| status | VARCHAR(20) | NO | 'PENDING' | PENDING\|VERIFIED\|REJECTED |
| notes | TEXT | YES | '' | |
| created_at, updated_at | TIMESTAMP | | | |

---

### Table: `employees_employee`
| Column | Type | Null | Default | Keterangan |
|---|---|---|---|---|
| id | UUID | NO | uuid4 | PK |
| user_id | UUID | YES | NULL | FK → core_user SET_NULL, UNIQUE |
| name | VARCHAR(150) | NO | — | |
| employee_code | VARCHAR(20) | YES | NULL | UNIQUE |
| phone | VARCHAR(20) | NO | — | |
| employee_role | VARCHAR(20) | NO | 'FIELD' | FIELD\|COORDINATOR\|DRIVER |
| status | VARCHAR(20) | NO | 'ACTIVE' | |
| created_at, updated_at | TIMESTAMP | | | |

---

### Table: `scheduling_serviceschedule`
| Column | Type | Null | Default | Keterangan |
|---|---|---|---|---|
| id | UUID | NO | uuid4 | PK |
| service_period_id | UUID | NO | — | FK → billing_serviceperiod CASCADE, UNIQUE |
| scheduled_date | DATE | NO | — | |
| scheduled_time | TIME | YES | NULL | |
| status | VARCHAR(20) | NO | 'PENDING' | PENDING\|SCHEDULED\|RESCHEDULED\|COMPLETED\|CANCELLED |
| notes | TEXT | YES | '' | |
| created_at, updated_at | TIMESTAMP | | | |

---

### Table: `scheduling_workorder`
| Column | Type | Null | Default | Keterangan |
|---|---|---|---|---|
| id | UUID | NO | uuid4 | PK |
| schedule_id | UUID | NO | — | FK → scheduling_serviceschedule CASCADE, UNIQUE |
| employee_id | UUID | NO | — | FK → employees_employee PROTECT |
| wo_number | VARCHAR(30) | NO | — | UNIQUE |
| start_time | TIMESTAMP | YES | NULL | |
| end_time | TIMESTAMP | YES | NULL | |
| status | VARCHAR(20) | NO | 'ASSIGNED' | ASSIGNED\|IN_PROGRESS\|SUBMITTED\|VERIFIED\|REJECTED\|CANCELLED |
| volume_m3 | DECIMAL(6,2) | YES | NULL | |
| notes | TEXT | YES | '' | |
| submitted_at | TIMESTAMP | YES | NULL | |
| verified_by_id | UUID | YES | NULL | FK → core_user SET_NULL |
| verified_at | TIMESTAMP | YES | NULL | |
| rejection_reason | TEXT | YES | '' | |
| created_at, updated_at | TIMESTAMP | | | |

---

### Table: `scheduling_serviceevidence`
| Column | Type | Null | Default | Keterangan |
|---|---|---|---|---|
| id | UUID | NO | uuid4 | PK |
| work_order_id | UUID | NO | — | FK → scheduling_workorder CASCADE, UNIQUE |
| photo_before | VARCHAR(100) | YES | NULL | evidence/before/{filename} |
| photo_during | VARCHAR(100) | YES | NULL | evidence/during/{filename} |
| photo_after | VARCHAR(100) | YES | NULL | evidence/after/{filename} |
| signature | VARCHAR(100) | YES | NULL | evidence/signatures/{filename} |
| latitude | DECIMAL(10,7) | YES | NULL | |
| longitude | DECIMAL(10,7) | YES | NULL | |
| recorded_at | TIMESTAMP | NO | now() | |
| notes | TEXT | YES | '' | |
| created_at | TIMESTAMP | NO | now() | |

---

### Table: `core_auditlog`
| Column | Type | Null | Default | Keterangan |
|---|---|---|---|---|
| id | UUID | NO | uuid4 | PK |
| user_id | UUID | YES | NULL | FK → core_user SET_NULL |
| action | VARCHAR(30) | NO | — | Lihat 6.2 |
| object_type | VARCHAR(50) | YES | '' | Nama model (e.g. "WorkOrder") |
| object_id | VARCHAR(50) | YES | '' | UUID objek |
| details | TEXT | YES | '' | |
| ip_address | GenericIPAddress | YES | NULL | |
| created_at | TIMESTAMP | NO | now() | |

**Index:** `user_id`, `action`, `created_at DESC`

---

## 10. Use Case Specification

### UC-001: Login
- **Actor:** Semua
- **Precondition:** Belum login
- **Main Flow:** Buka `/auth/login/` → isi username & password → submit → redirect dashboard
- **Exception:** Kredensial salah → error message; akun inactive → tolak
- **Business Rule:** BR-010

### UC-002: Pendaftaran Rumah Mandiri (Warga)
- **Actor:** CUSTOMER
- **Precondition:** Login sebagai warga, belum punya rumah terdaftar
- **Main Flow:** Klik tombol "Daftarkan Rumah" → isi form → submit → House.verification_status=PENDING
- **BR:** BR-001

### UC-003: Verifikasi Rumah (Admin)
- **Actor:** ADMIN
- **Precondition:** Rumah dengan status PENDING
- **Main Flow:** Buka detail rumah → klik Verifikasi / Tolak + alasan
- **BR:** BR-001, BR-006

### UC-004: Buat Periode Layanan + Invoice (Admin)
- **Actor:** ADMIN
- **Precondition:** Rumah VERIFIED, SepticTank ada, ServicePlan ACTIVE
- **Main Flow:** Pilih septic tank & paket → set tanggal → generate 36 invoice otomatis
- **BR:** BR-009

### UC-005: Pembayaran Mandiri Warga
- **Actor:** CUSTOMER
- **Main Flow:** Buka `/pembayaran/mandiri/` → pilih invoice → upload bukti → submit
- **BR:** BR-002, BR-003

### UC-006: Verifikasi Pembayaran (Admin)
- **Actor:** ADMIN
- **Main Flow:** Lihat daftar payment PENDING → periksa bukti → Verifikasi / Tolak
- **BR:** BR-003, BR-007

### UC-007: Buat Jadwal & Work Order (Admin)
- **Actor:** ADMIN
- **Main Flow:** Buat ServiceSchedule → Buat WorkOrder → pilih Employee
- **BR:** BR-008

### UC-008: Mulai Pekerjaan (Petugas)
- **Actor:** EMPLOYEE
- **Precondition:** WO status ASSIGNED
- **Main Flow:** Lihat WO → klik Mulai → `status=IN_PROGRESS`, `start_time=now()`, update employee ke petugas aktif

### UC-009: Upload Bukti & Submit (Petugas)
- **Actor:** EMPLOYEE
- **Precondition:** WO status IN_PROGRESS
- **Main Flow:** Isi form detail WO → upload 3 foto + TTD → isi volume & kondisi → submit
- **BR:** BR-004 (update employee ke submitter)

### UC-010: Verifikasi / Tolak Pekerjaan (Admin)
- **Actor:** ADMIN
- **Precondition:** WO status SUBMITTED
- **Main Flow:** Periksa bukti → Verifikasi (cascade update semua status) / Tolak (isi rejection_reason)
- **BR:** BR-005

---

## 11. State Machine / State Diagram

### 11.1 State: House.verification_status

```
[Warga daftar mandiri] ──► PENDING ──► [Admin verifikasi] ──► VERIFIED
                                   │
                                   └──► [Admin tolak] ──► REJECTED
                                                              │
                                   [Warga edit & resubmit] ◄─┘
                                          │
                                          ▼
                                        PENDING (kembali)
```

**Transisi:**
| Dari | Ke | Trigger | Actor |
|---|---|---|---|
| — | PENDING | House baru dibuat warga | CUSTOMER |
| PENDING | VERIFIED | house_verify() | ADMIN |
| PENDING | REJECTED | house_reject() | ADMIN |
| REJECTED | PENDING | HouseUpdateView (warga edit) | CUSTOMER |

### 11.2 State: Payment.status

```
[Warga submit] ──► PENDING ──► [Admin verifikasi] ──► VERIFIED
                          │
                          └──► [Admin tolak] ──► REJECTED
```

### 11.3 State: WorkOrder.status

```
[Admin buat WO] ──► ASSIGNED
                        │
              [Petugas mulai] ──► IN_PROGRESS
                                      │
                            [Petugas submit] ──► SUBMITTED
                                                     │
                          [Admin verifikasi] ──► VERIFIED ──► (Work Done)
                                              │
                          [Admin tolak] ──► REJECTED
                                              │
                          [Petugas resubmit] ──► IN_PROGRESS
```

**Cascade saat VERIFIED:**
- `ServiceSchedule.status = COMPLETED`
- `ServicePeriod.service_status = COMPLETED`
- `SepticTank.last_service_date = today`

### 11.4 State: ServicePeriod.service_status

```
UPCOMING → DUE_SOON (90 hari) → DUE (30 hari) → SCHEDULED (jadwal dibuat)
                                              ↓ (overdue jika lewat)
                                            OVERDUE
                                              │
                                 COMPLETED (setelah WO VERIFIED)
```

### 11.5 State: Invoice.status

```
UNPAID → PAID (setelah Payment VERIFIED)
UNPAID → OVERDUE (jika due_date < today)
```

---

## 12. Architecture Design

### 12.1 Arsitektur: Layered Monolith (Django MVT)

```
┌────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                   │
│           Templates (HTML) + Static (CSS/JS)            │
│  templates/core/ templates/billing/ templates/scheduling/ │
│  templates/dashboard/ templates/employees/              │
└──────────────────────────┬─────────────────────────────┘
                           │ HTTP Request/Response
┌──────────────────────────▼─────────────────────────────┐
│                    APPLICATION LAYER                    │
│              Django Views (Function-Based + CBV)        │
│   core/views.py  billing/views.py  scheduling/views.py  │
│   employees/views.py  dashboard/views.py                │
└──────────────────────────┬─────────────────────────────┘
                           │ ORM Queries
┌──────────────────────────▼─────────────────────────────┐
│                    DOMAIN / MODEL LAYER                 │
│              Django Models (ORM)                        │
│   core/models.py  billing/models.py  scheduling/models.py │
│   employees/models.py                                   │
│   Domain Services: log_audit(), generate_invoices(),    │
│   update_payment_status(), update_service_status()      │
└──────────────────────────┬─────────────────────────────┘
                           │ SQL
┌──────────────────────────▼─────────────────────────────┐
│                  INFRASTRUCTURE LAYER                   │
│   SQLite (dev) / PostgreSQL (prod)                      │
│   Media Storage: MEDIA_ROOT/media/                      │
│   Static Files: WhiteNoise + staticfiles/               │
└────────────────────────────────────────────────────────┘
```

### 12.2 Module Dependency

```
core ◄── billing ◄── scheduling
core ◄── employees ◄── scheduling
core ◄── dashboard
billing ◄── dashboard
scheduling ◄── dashboard
```

### 12.3 Project Structure (Aktual)

```
senja-psu-kukar/
├── manage.py
├── requirements.txt
├── .gitignore
├── db.sqlite3              ← dev database (gitignored)
├── media/                  ← file uploads (gitignored)
├── staticfiles/            ← collectstatic output (gitignored)
├── static/
│   └── css/main.css
├── templates/
│   ├── base.html
│   ├── auth/login.html
│   ├── core/               ← house_list, house_detail, house_form, septictank_form, audit_log_list
│   ├── billing/            ← plan_list, period_list, invoice_list, payment_list, user_payment_form
│   ├── scheduling/         ← schedule_list, workorder_list, workorder_detail, evidence_form
│   ├── employees/          ← employee_list, employee_form
│   └── dashboard/          ← admin_dashboard, staff_dashboard, customer_dashboard, index
├── senja_psu_kukar/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── core/                   ← User, House, SepticTank, AuditLog
├── billing/                ← ServicePlan, ServicePeriod, Invoice, Payment
├── scheduling/             ← ServiceSchedule, WorkOrder, ServiceEvidence
├── employees/              ← Employee
├── notifications/          ← (stub, belum fully implemented)
└── dashboard/              ← Dashboard views per role
```

---

## 13. API Design

> Sistem ini menggunakan Django CBV + FBV (bukan REST API). Endpoint adalah URL web page/form action. Di bawah ini didokumentasikan sebagai tabel URL → View → Role.

### 13.1 Authentication

| Method | URL | View | Role | Keterangan |
|---|---|---|---|---|
| GET/POST | `/auth/login/` | `login_view` | ALL | Form login |
| GET | `/auth/logout/` | `logout_view` | LOGIN | Logout + redirect |

### 13.2 House (Rumah)

| Method | URL | View | Role | Keterangan |
|---|---|---|---|---|
| GET | `/rumah/` | `HouseListView` | ADMIN | Daftar semua rumah |
| GET/POST | `/rumah/tambah/` | `HouseCreateView` | CUSTOMER, ADMIN | Form tambah rumah |
| GET | `/rumah/<uuid:pk>/` | `HouseDetailView` | CUSTOMER (own), ADMIN | Detail rumah |
| GET/POST | `/rumah/<uuid:pk>/edit/` | `HouseUpdateView` | CUSTOMER (own), ADMIN | Edit rumah (IDOR protected) |
| POST | `/rumah/<uuid:pk>/verifikasi/` | `house_verify` | ADMIN | Verifikasi rumah |
| POST | `/rumah/<uuid:pk>/tolak/` | `house_reject` | ADMIN | Tolak rumah |
| GET/POST | `/rumah/<uuid:house_pk>/septic-tank/tambah/` | `SepticTankCreateView` | ADMIN | Tambah septic tank |
| GET/POST | `/septic-tank/<uuid:pk>/edit/` | `SepticTankUpdateView` | ADMIN | Edit septic tank |

### 13.3 Billing

| Method | URL | View | Role | Keterangan |
|---|---|---|---|---|
| GET | `/paket/` | `ServicePlanListView` | ADMIN | Daftar paket |
| GET/POST | `/paket/tambah/` | `ServicePlanCreateView` | ADMIN | Tambah paket |
| GET/POST | `/paket/<uuid:pk>/edit/` | `ServicePlanUpdateView` | ADMIN | Edit paket |
| GET | `/periode/` | `ServicePeriodListView` | ADMIN | Daftar periode |
| GET/POST | `/periode/buat/` | `service_period_create` | ADMIN | Buat periode + invoice |
| GET | `/periode/<uuid:pk>/` | `ServicePeriodDetailView` | ADMIN | Detail periode |
| GET | `/invoice/` | `InvoiceListView` | ADMIN | Daftar invoice |
| GET | `/invoice/<uuid:pk>/` | `InvoiceDetailView` | ADMIN, CUSTOMER | Detail invoice |
| GET/POST | `/invoice/<uuid:invoice_pk>/bayar/` | `payment_create` | ADMIN | Catat pembayaran |
| GET | `/pembayaran/` | `PaymentListView` | ADMIN | Daftar pembayaran |
| GET/POST | `/pembayaran/mandiri/` | `user_payment_create` | CUSTOMER | Pembayaran mandiri |
| POST | `/pembayaran/<uuid:pk>/verifikasi/` | `payment_verify` | ADMIN | Verifikasi bayar |
| POST | `/pembayaran/<uuid:pk>/tolak/` | `payment_reject` | ADMIN | Tolak bayar |

### 13.4 Scheduling

| Method | URL | View | Role | Keterangan |
|---|---|---|---|---|
| GET | `/jadwal/` | `ServiceScheduleListView` | ADMIN, EMPLOYEE | Jadwal 7 hari ke depan |
| GET/POST | `/jadwal/buat/` | `schedule_create` | ADMIN | Buat jadwal |
| GET | `/jadwal/<uuid:pk>/` | `ServiceScheduleDetailView` | ADMIN | Detail jadwal |
| GET | `/work-order/` | `WorkOrderListView` | EMPLOYEE, ADMIN | Daftar WO |
| GET/POST | `/jadwal/<uuid:schedule_pk>/work-order/buat/` | `workorder_create` | ADMIN | Buat WO |
| GET | `/work-order/<uuid:pk>/` | `WorkOrderDetailView` | EMPLOYEE, ADMIN | Detail WO + form laporan |
| POST | `/work-order/<uuid:pk>/status/` | `workorder_update_status` | ADMIN | Update status WO |
| POST | `/work-order/<uuid:pk>/start/` | `workorder_start` | EMPLOYEE | Mulai pekerjaan |
| POST | `/work-order/<uuid:pk>/verify/` | `workorder_verify` | ADMIN | Verifikasi pekerjaan |
| POST | `/work-order/<uuid:pk>/reject/` | `workorder_reject` | ADMIN | Tolak pekerjaan |
| POST | `/work-order/<uuid:wo_pk>/bukti/` | `evidence_create` | EMPLOYEE | Upload bukti |

### 13.5 Employees

| Method | URL | View | Role | Keterangan |
|---|---|---|---|---|
| GET | `/petugas/` | `EmployeeListView` | ADMIN | Daftar petugas |
| GET/POST | `/petugas/tambah/` | `EmployeeCreateView` | ADMIN | Tambah petugas |
| GET/POST | `/petugas/<uuid:pk>/edit/` | `EmployeeUpdateView` | ADMIN | Edit petugas |

### 13.6 Dashboard

| Method | URL | View | Role | Keterangan |
|---|---|---|---|---|
| GET | `/dashboard/` | `index` | ALL | Redirect sesuai role |
| GET | `/dashboard/admin/` | `admin_dashboard` | ADMIN | Dashboard admin |
| GET | `/dashboard/petugas/` | `staff_dashboard` | EMPLOYEE | Dashboard petugas |
| GET | `/dashboard/warga/` | `customer_dashboard` | CUSTOMER | Dashboard warga |

---

## 14. Authentication & Authorization Design

### 14.1 Authentication Flow

```
User → Form Login (/auth/login/)
  → Django authenticate(username, password)
  → Jika valid: login(request, user) → Session dibuat
  → Redirect ke /dashboard/ → index view → redirect sesuai role
  → Jika tidak valid: tampilkan error
```

### 14.2 Session Management

- **Engine:** Django Server-Side Session (default: database-backed via `django.contrib.sessions`)
- **Cookie:** `sessionid` HttpOnly
- **CSRF:** Token via `{% csrf_token %}` + `CsrfViewMiddleware`
- **Expiry:** Django default (2 minggu browser close)
- **Logout:** `auth.logout(request)` → session dihapus → redirect `/auth/login/`

### 14.3 Authorization Pattern (View Level)

```python
# Function-Based View
@login_required
def workorder_start(request, pk):
    if request.user.role == 'CUSTOMER':
        raise PermissionDenied
    if request.user.role == 'EMPLOYEE':
        if not hasattr(request.user, 'employee'):
            raise PermissionDenied

# Class-Based View
class HouseListView(LoginRequiredMixin, ListView):
    def get_queryset(self):
        if self.request.user.role == 'CUSTOMER':
            # IDOR protection: warga hanya lihat rumah sendiri
            return House.objects.filter(user=self.request.user)
        return House.objects.all()
```

---

## 15. Security Design

### 15.1 Threat Model (STRIDE)

| Ancaman | Vektor | Dampak | Kemungkinan | Mitigasi |
|---|---|---|---|---|
| **Authentication Bypass** | URL langsung tanpa login | HIGH | LOW | `@login_required` / `LoginRequiredMixin` semua halaman |
| **IDOR (Broken Access Control)** | Warga akses `/rumah/<uuid_orang_lain>/` | HIGH | MEDIUM | Filter queryset berdasarkan `user=request.user` di warga |
| **CSRF** | Form POST dari domain lain | HIGH | LOW | `CsrfViewMiddleware` aktif, `{% csrf_token %}` |
| **File Upload Attack** | Upload .php / .exe sebagai bukti bayar | HIGH | MEDIUM | Validasi MIME + ekstensi + ukuran max 5MB |
| **Privilege Escalation** | Warga akses endpoint Admin | HIGH | MEDIUM | Role check eksplisit di setiap view sensitif |
| **SQL Injection** | Input malicious di form | HIGH | LOW | Django ORM (parameterized queries by default) |
| **XSS** | Inject script via form input | MEDIUM | LOW | Django template auto-escape |
| **Path Traversal** | Akses file media orang lain via URL | MEDIUM | MEDIUM | Media files di `/media/` tidak di-serve via nginx tanpa auth (dev); prod perlu X-Accel-Redirect |
| **Brute Force** | Serangan password login | MEDIUM | MEDIUM | Django tidak memiliki rate limit bawaan; tambahkan django-axes atau nginx limit |
| **Mass Assignment** | POST field tambahan | LOW | LOW | Django form validation + model field whitelist |
| **Session Hijacking** | Cookie dicuri | HIGH | LOW | HTTPS wajib production, HttpOnly cookie |
| **Data Leakage** | Secret Key expose | CRITICAL | LOW | Secret Key HARUS di-env var production (saat ini hardcoded — HARUS DIPERBAIKI) |

### 15.2 Rekomendasi Security Hardening (Production)

1. `SECRET_KEY` pindah ke environment variable / `.env`
2. `DEBUG = False`
3. `ALLOWED_HOSTS` dibatasi ke domain spesifik
4. HTTPS wajib + `SECURE_SSL_REDIRECT = True`
5. `SESSION_COOKIE_SECURE = True`, `CSRF_COOKIE_SECURE = True`
6. Media files: serve via Nginx dengan X-Accel-Redirect + auth check
7. Rate limiting di endpoint login (nginx atau django-axes)
8. Database: migrasi ke PostgreSQL

---

## 16. File Upload Design

### 16.1 Jenis Upload

| Upload Type | Field | Path | Format | Max Size |
|---|---|---|---|---|
| Bukti Pembayaran | `Payment.proof_image` | `payments/` | JPG, JPEG, PNG, WEBP | 5 MB |
| Foto Sebelum | `ServiceEvidence.photo_before` | `evidence/before/` | JPG, JPEG, PNG, WEBP | 5 MB |
| Foto Saat Pengerjaan | `ServiceEvidence.photo_during` | `evidence/during/` | JPG, JPEG, PNG, WEBP | 5 MB |
| Foto Sesudah | `ServiceEvidence.photo_after` | `evidence/after/` | JPG, JPEG, PNG, WEBP | 5 MB |
| Tanda Tangan | `ServiceEvidence.signature` | `evidence/signatures/` | JPG, JPEG, PNG, WEBP | 5 MB |

### 16.2 Validasi Upload (berdasarkan codebase aktual)

```python
# Dari evidence_create view
max_size = 5 * 1024 * 1024  # 5MB
allowed_exts = ['.jpg', '.jpeg', '.png', '.webp']

for img in [photo_before, photo_during, photo_after]:
    if img and img.size > max_size:
        # reject
    if img and os.path.splitext(img.name)[1].lower() not in allowed_exts:
        # reject
```

### 16.3 Storage

- **Dev:** `MEDIA_ROOT = BASE_DIR / 'media'`, `MEDIA_URL = '/media/'`
- **Prod:** Direkomendasikan migrasi ke object storage (S3/MinIO) via django-storages

---

## 17. Payment Design

### 17.1 Price Integrity

```
ServicePlan.total_amount (master harga)
    │
    ▼ (snapshot saat create ServicePeriod)
ServicePeriod.total_amount  ◄── IMMUTABLE setelah dibuat
    │
    ▼ (monthly_amount = total_amount / payment_period)
Invoice.amount (36 invoice, snapshot)
    │
    ▼ (warga bayar)
Payment.amount (bebas diisi warga — HARUS diverifikasi Admin)
```

**Business Rule:** Harga paket tidak ditentukan oleh frontend. Invoice sudah memiliki `amount` ter-snapshot dari ServicePlan. Verifikasi wajib oleh Admin mencegah manipulasi.

### 17.2 Alur Status Invoice & Payment

```
Invoice.status: UNPAID → PAID (trigger: Payment VERIFIED)
ServicePeriod.paid_amount += Payment.amount (jika VERIFIED)
ServicePeriod.remaining_amount = total_amount - paid_amount
```

---

## 18. Scheduling Design

### 18.1 Relasi Penjadwalan

```
ServicePeriod (1) ──► ServiceSchedule (1) ──► WorkOrder (1) ──► ServiceEvidence
     │                       │                      │
  36 bulan              Tanggal jadwal          Petugas & status
  penyedotan
```

### 18.2 Tampilan Jadwal (berdasarkan codebase)

- **URL:** `/jadwal/`
- **Filter:** `scheduled_date__range=[today, today+7days]`
- **Paginasi:** 5 item per halaman
- **Status yang ditampilkan:** SCHEDULED, PENDING, RESCHEDULED
- **Form buat periode:** Terintegrasi langsung di halaman `/jadwal/`

---

## 19. Work Order Design

### 19.1 Lifecycle WO Lengkap

```
Admin buat WO ──► ASSIGNED (employee awal dari form)
                       │
Petugas klik Mulai ──► IN_PROGRESS (employee diupdate ke petugas aktif)
                       │
Petugas isi form + upload ──► ServiceEvidence dibuat
                       │
Petugas submit ──► SUBMITTED
                       │
Admin review bukti:
    ├── Verifikasi ──► VERIFIED
    │       ├── ServiceSchedule.status = COMPLETED
    │       ├── ServicePeriod.service_status = COMPLETED
    │       └── SepticTank.last_service_date = today
    └── Tolak ──► REJECTED
                       │
               Petugas resubmit ──► ServiceEvidence lama dihapus → IN_PROGRESS
```

### 19.2 Dynamic Employee Assignment

Sejak refactoring terakhir, **semua petugas dengan role EMPLOYEE** dapat memulai/mengisi WO mana saja. Saat memulai pekerjaan, `wo.employee` diperbarui ke petugas yang aktif mengerjakan.

---

## 20. Audit Log Design

### 20.1 Action Catalog (berdasarkan `core_auditlog.ACTION_CHOICES`)

| Action Code | Deskripsi | Trigger |
|---|---|---|
| `CREATE_WORK` | Pembuatan Work Order | `workorder_create` |
| `START_WORK` | Mulai Pengerjaan | `workorder_start` |
| `UPLOAD_ATTACHMENT` | Unggah Bukti Pekerjaan | `evidence_create` |
| `SUBMIT_WORK` | Pengajuan Verifikasi Pekerjaan | `evidence_create` |
| `VERIFY_WORK` | Verifikasi Selesai Pekerjaan | `workorder_verify` |
| `REJECT_WORK` | Penolakan Pekerjaan | `workorder_reject` |
| `CREATE_EMPLOYEE` | Tambah Petugas Baru | `EmployeeCreateView` |
| `UPDATE_EMPLOYEE` | Perbarui Data Petugas | `EmployeeUpdateView` |
| `DISABLE_EMPLOYEE` | Nonaktifkan Petugas | (view employees) |
| `ENABLE_EMPLOYEE` | Aktifkan Petugas | (view employees) |
| `CREATE_HOUSE` | Pendaftaran Rumah | `HouseCreateView` |
| `UPDATE_HOUSE` | Perbarui Data Rumah | `HouseUpdateView` |
| `VERIFY_HOUSE` | Verifikasi Rumah | `house_verify` |
| `REJECT_HOUSE` | Penolakan Rumah | `house_reject` |
| `CREATE_PAYMENT` | Pengajuan Pembayaran | `payment_create`, `user_payment_create` |
| `UPLOAD_PAYMENT_PROOF` | Unggah Bukti Pembayaran | `user_payment_create` |
| `VERIFY_PAYMENT` | Verifikasi Pembayaran | `payment_verify` |
| `REJECT_PAYMENT` | Penolakan Pembayaran | `payment_reject` |
| `LOGIN` | Login Pengguna | `login_view` |
| `LOGOUT` | Logout Pengguna | `logout_view` |

### 20.2 Data yang Dicatat

```python
AuditLog.objects.create(
    user=request.user,          # Siapa
    action='VERIFY_WORK',       # Apa
    object_type='WorkOrder',    # Objek apa
    object_id=str(wo.pk),       # UUID objek
    details="Verifikasi WO...", # Detail pesan
    ip_address='...'            # IP pengirim
)
```

---

## 21. Frontend Information Architecture

### 21.1 Sitemap

```
/ (redirect → /dashboard/)
│
├── /auth/login/
├── /auth/logout/
│
├── /dashboard/
│   ├── /dashboard/admin/        ← Admin: ringkasan, WO pending, payment pending
│   ├── /dashboard/petugas/      ← Petugas: WO aktif hari ini
│   └── /dashboard/warga/        ← Warga: status rumah, invoice, jadwal, kontak WA
│
├── /rumah/                      ← Admin: daftar semua rumah
│   ├── /rumah/tambah/
│   ├── /rumah/<uuid>/
│   ├── /rumah/<uuid>/edit/
│   ├── /rumah/<uuid>/verifikasi/
│   ├── /rumah/<uuid>/tolak/
│   └── /rumah/<uuid>/septic-tank/tambah/
│
├── /paket/                      ← Admin: manajemen ServicePlan
├── /periode/                    ← Admin: manajemen ServicePeriod
├── /invoice/                    ← Admin/Warga: invoice
│
├── /pembayaran/                 ← Admin: daftar payment
│   └── /pembayaran/mandiri/     ← Warga: pembayaran mandiri
│
├── /jadwal/                     ← Admin/Petugas/Warga: jadwal 7 hari
│
├── /work-order/                 ← Admin/Petugas: daftar WO
│   └── /work-order/<uuid>/      ← Detail WO + form laporan petugas
│
├── /petugas/                    ← Admin: manajemen petugas
│
└── /audit-log/                  ← Admin: audit trail
```

### 21.2 WhatsApp Admin

- Nomor dikonfigurasi di `settings.py: ADMIN_WHATSAPP_NUMBER = '6281234567890'`
- Diteruskan ke template via `dashboard/views.py` context
- Link: `https://wa.me/{ADMIN_WHATSAPP_NUMBER}?text=...`

---

## 22. Business Rule Catalog

| ID | Rule | Berlaku |
|---|---|---|
| **BR-001** | Rumah baru yang didaftarkan warga harus memiliki `verification_status=PENDING` dan diverifikasi Admin | House Create |
| **BR-002** | Upload bukti pembayaran tidak otomatis memvalidasi pembayaran | Payment Create |
| **BR-003** | Hanya Admin yang dapat memvalidasi pembayaran | Payment Verify |
| **BR-004** | Saat petugas memulai atau menyelesaikan WO, `wo.employee` diperbarui ke petugas yang aktif | WO Start/Submit |
| **BR-005** | Hanya Admin yang dapat memverifikasi atau menolak pekerjaan | WO Verify/Reject |
| **BR-006** | Saat warga mengedit rumah yang sudah VERIFIED/REJECTED, status direset ke PENDING | House Update |
| **BR-007** | Verifikasi pembayaran otomatis memperbarui `Invoice.status=PAID` dan `ServicePeriod.paid_amount` | Payment Verify |
| **BR-008** | Work Order hanya bisa dibuat jika ServiceSchedule sudah ada | WO Create |
| **BR-009** | Invoice di-generate otomatis sebanyak `ServicePlan.payment_period` saat ServicePeriod dibuat | ServicePeriod Create |
| **BR-010** | Warga tidak aktif (`is_active=False`) tidak dapat login | Login |
| **BR-011** | Hanya petugas dengan `role=EMPLOYEE` dan relasi `employee` yang dapat mengakses endpoint petugas | WO Start/Submit |
| **BR-012** | File upload maksimal 5MB dengan ekstensi JPG, JPEG, PNG, WEBP | Evidence Upload |
| **BR-013** | Setelah WO VERIFIED: ServiceSchedule, ServicePeriod, SepticTank diperbarui secara cascade | WO Verify |
| **BR-014** | Warga hanya dapat melihat dan mengedit data rumah miliknya sendiri (IDOR protection) | House View/Edit |
| **BR-015** | WO yang berstatus REJECTED memungkinkan ServiceEvidence lama dihapus dan petugas resubmit | WO Resubmit |

---

## 23. Validation Matrix

### 23.1 Form Rumah (House)

| Field | Required | Max Length | Format | Rule |
|---|---|---|---|---|
| head_of_family | ✓ | 150 | text | — |
| phone | ✓ | 20 | text | — |
| address | ✓ | — | text | — |
| rt | ✓ | 10 | text | Default '01' |
| rw | ✓ | 10 | text | Default '01' |
| nik | — | 16 | numeric | Opsional |
| email | — | 254 | email | Opsional |

### 23.2 Form Pembayaran Mandiri

| Field | Required | Format | Rule |
|---|---|---|---|
| invoice (select) | ✓ | UUID | Harus milik warga sendiri |
| amount | ✓ | Decimal | > 0 |
| payment_method | ✓ | Choice | CASH\|TRANSFER\|QRIS\|OTHER |
| proof_image | ✓ | Image | Max 5MB, JPG/PNG/WEBP |
| reference_number | — | text | Opsional untuk TRANSFER |

### 23.3 Form Upload Bukti Pekerjaan (ServiceEvidence)

| Field | Required | Format | Rule |
|---|---|---|---|
| photo_before | ✓ | Image | Max 5MB |
| photo_during | ✓ | Image | Max 5MB |
| photo_after | ✓ | Image | Max 5MB |
| volume_m3 | ✓ | Decimal | 0.10 – 20.00 m³ |
| condition | ✓ | Choice | GOOD\|FAIR\|POOR\|REPAIR_NEEDED\|DAMAGED\|INACCESSIBLE |
| signature | — | Image | Opsional |
| latitude/longitude | — | Decimal | Opsional GPS |
| notes | — | text | Opsional |

---

## 24. Testing Strategy & Test Cases

### 24.1 Testing Strategy

| Level | Tool | Coverage |
|---|---|---|
| Unit Testing | `django.test.TestCase` | Views, Models, Business Logic |
| Integration Testing | Django TestClient | Full request-response flow |
| Authorization Testing | Django TestClient | Role-based access, IDOR |
| Security Testing | Manual / testcase | File upload attack, CSRF |
| Regression Testing | `python manage.py test` | Semua 43 test aktual |

### 24.2 Test Cases (berdasarkan struktur aktual)

| ID | Modul | Test | Role | Expected |
|---|---|---|---|---|
| **TC-001** | Auth | Login valid | ALL | Redirect dashboard |
| **TC-002** | Auth | Login invalid | ALL | Error message |
| **TC-003** | House | Create house (warga) | CUSTOMER | House.verification_status=PENDING |
| **TC-004** | House | IDOR: warga akses rumah orang lain | CUSTOMER | 403 / redirect |
| **TC-005** | House | Admin verifikasi rumah | ADMIN | verification_status=VERIFIED |
| **TC-006** | House | Admin tolak rumah | ADMIN | verification_status=REJECTED |
| **TC-007** | House | Warga edit rumah VERIFIED → status direset | CUSTOMER | PENDING |
| **TC-008** | Payment | Warga bayar mandiri | CUSTOMER | Payment.status=PENDING |
| **TC-009** | Payment | Admin verifikasi bayar | ADMIN | Payment.status=VERIFIED, Invoice.status=PAID |
| **TC-010** | Payment | Admin tolak pembayaran | ADMIN | Payment.status=REJECTED |
| **TC-011** | WO | Petugas mulai WO ASSIGNED | EMPLOYEE | status=IN_PROGRESS, employee diperbarui |
| **TC-012** | WO | Petugas upload bukti + submit | EMPLOYEE | ServiceEvidence dibuat, status=SUBMITTED |
| **TC-013** | WO | Admin verifikasi WO | ADMIN | Cascade update (WO, Schedule, Period, SepticTank) |
| **TC-014** | WO | Admin tolak WO | ADMIN | status=REJECTED, rejection_reason terisi |
| **TC-015** | WO | Petugas2 mulai WO milik petugas1 | EMPLOYEE | Berhasil, wo.employee=petugas2 |
| **TC-016** | Upload | Upload file > 5MB | EMPLOYEE | Error 400 |
| **TC-017** | Upload | Upload .html sebagai gambar | EMPLOYEE | Error (ekstensi tidak valid) |
| **TC-018** | Security | CUSTOMER akses `/audit-log/` | CUSTOMER | 302 redirect / 403 |
| **TC-019** | Security | EMPLOYEE akses `/paket/tambah/` | EMPLOYEE | 403 |
| **TC-020** | AuditLog | Login tercatat | ALL | AuditLog.action=LOGIN ada |
| **TC-021** | Billing | ServicePeriod dibuat → 36 invoice | ADMIN | Invoice.count == 36 |
| **TC-022** | Billing | monthly_amount = total/payment_period | — | Kalkulasi benar |

---

## 25. Deployment Design

### 25.1 Environment

| Env | Database | Static | Media | Debug | Keterangan |
|---|---|---|---|---|---|
| **Development** | SQLite (db.sqlite3) | STATICFILES_DIRS | MEDIA_ROOT lokal | True | `runserver` |
| **Staging/PKL** | SQLite atau PostgreSQL | collectstatic + WhiteNoise | /media/ | False | Tunnel (pkl.milannn.my.id) |
| **Production** | PostgreSQL | Nginx + WhiteNoise | Nginx / Object Storage | False | VPS |

### 25.2 Dependency (requirements.txt aktual)

```
Django
Pillow
whitenoise
crispy-bootstrap5
django-crispy-forms
python-dateutil
```

### 25.3 Steps Deploy

```bash
# 1. Clone & setup
git clone https://github.com/milanalfandiismail/Senja-PSU-Kukar.git
cd Senja-PSU-Kukar
python -m venv .venv
.venv\Scripts\activate  # Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Environment variables (production)
export SECRET_KEY="..."
export DEBUG="False"
export DATABASE_URL="postgresql://..."

# 4. Migrate database
python manage.py migrate

# 5. Seed data (demo)
python manage.py seed_data

# 6. Collect static
python manage.py collectstatic --noinput

# 7. Run (development)
python manage.py runserver

# 8. Run (production via gunicorn)
gunicorn senja_psu_kukar.wsgi:application
```

### 25.4 Deployment Diagram (Staging)

```
Browser (Warga/Admin/Petugas)
    │ HTTPS
    ▼
Cloudflare Tunnel / Ngrok
    │
    ▼
Django Dev Server (127.0.0.1:8000)
    │         │           │
SQLite     media/      staticfiles/ (WhiteNoise)
```

---

## 26. Architecture Decision Records (ADR)

### ADR-001: Pemilihan Framework

**Context:** Perlu framework web yang cepat dikembangkan untuk pilot project PKL.  
**Decision:** Django 4.2 (Python)  
**Reason:** ORM built-in, admin panel, auth system, migrations — produktivitas tinggi untuk tim kecil.  
**Consequences:** Tidak ideal untuk microservices, tapi cocok untuk monolith ini.

### ADR-002: Custom User Model

**Context:** Django default User tidak memiliki field `role`.  
**Decision:** `AbstractUser` + field `role` (ADMIN/CUSTOMER/EMPLOYEE/COORDINATOR)  
**Reason:** Lebih fleksibel daripada Groups, mudah dipahami dan di-query.  
**Consequences:** Harus di-set sebelum migrasi pertama (`AUTH_USER_MODEL = 'core.User'`).

### ADR-003: UUID sebagai Primary Key

**Context:** Integer PK membocorkan jumlah record dan mudah di-enumerate.  
**Decision:** `UUIDField(primary_key=True, default=uuid4)` di semua model.  
**Reason:** Security (anti-IDOR enumeration), distribusi friendly.

### ADR-004: Penggabungan Customer + Area ke House

**Context:** Entitas Customer dan Area awalnya terpisah, menyebabkan query join yang kompleks.  
**Decision:** Entitas `House` tunggal yang menggabungkan identitas warga + wilayah.  
**Reason:** Simplifikasi model, satu tempat kebenaran data.  
**Consequences:** Backward-compat URL `/masyarakat/` dan `/wilayah/` di-redirect ke `/rumah/`.

### ADR-005: Strategi File Upload

**Context:** Bukti pembayaran dan foto lapangan perlu disimpan.  
**Decision:** Django `ImageField` → `MEDIA_ROOT` lokal.  
**Reason:** Sederhana untuk dev/pilot. Production: evaluasi django-storages + S3.

### ADR-006: SQLite untuk Development

**Context:** Pilot project PKL, tim kecil, setup cepat.  
**Decision:** SQLite untuk dev, migrasi PostgreSQL untuk production.  
**Risk:** SQLite tidak cocok untuk concurrent write di production.

### ADR-007: Dynamic Employee Assignment

**Context:** Work Order awalnya terikat ke petugas yang di-assign Admin. Petugas lain tidak bisa mengerjakan WO.  
**Decision:** Hapus validasi kesamaan `wo.employee == request.user.employee`. Saat petugas mulai/submit WO, `wo.employee` diperbarui.  
**Reason:** Fleksibilitas operasional — petugas mana saja dengan role EMPLOYEE bisa mengerjakan tugas yang ada.

### ADR-008: Audit Log Centralized

**Context:** Perlu rekam jejak semua aksi sensitif.  
**Decision:** Model `AuditLog` tunggal dengan function helper `log_audit()`.  
**Reason:** Mudah diquery, satu tabel saja, tidak perlu library tambahan.

---

## 27. Risk Register

| ID | Risiko | Kemungkinan | Dampak | Mitigasi |
|---|---|---|---|---|
| **R-001** | Secret Key hardcoded di `settings.py` | HIGH | CRITICAL | Pindahkan ke `.env` + `python-decouple` atau `os.environ` |
| **R-002** | SQLite tidak cocok untuk concurrent access production | HIGH | HIGH | Migrasi ke PostgreSQL sebelum go-live |
| **R-003** | Media files tidak dilindungi autentikasi | MEDIUM | HIGH | Nginx X-Accel-Redirect atau private media |
| **R-004** | Tidak ada rate limiting login | MEDIUM | MEDIUM | django-axes atau nginx limit_req |
| **R-005** | Upload file tidak dicek MIME type secara mendalam (hanya ekstensi) | MEDIUM | MEDIUM | Tambahkan python-magic untuk MIME check |
| **R-006** | `DEBUG=True` bisa terbawa ke production | LOW | HIGH | Environment variable untuk DEBUG |
| **R-007** | `ALLOWED_HOSTS = ['*']` di staging | HIGH | MEDIUM | Batasi ke domain spesifik production |
| **R-008** | Tidak ada backup otomatis database | HIGH | HIGH | Cron backup SQLite/pg_dump |
| **R-009** | COORDINATOR role belum diimplementasikan penuh | LOW | LOW | Dokumentasikan sebagai future scope |
| **R-010** | Notifications module stub belum diimplementasikan | MEDIUM | LOW | In-app notification atau WhatsApp API future |

---

## 28. Traceability Matrix

| Requirement | Use Case | Business Rule | Entity | URL/View | Template | Test Case |
|---|---|---|---|---|---|---|
| FR-003 (daftar rumah mandiri) | UC-002 | BR-001 | House | POST /rumah/tambah/ | house_form.html | TC-003 |
| FR-005 (verifikasi rumah) | UC-003 | BR-001, BR-006 | House | POST /rumah/pk/verifikasi/ | house_detail.html | TC-005 |
| FR-011 (bayar mandiri warga) | UC-005 | BR-002, BR-003 | Payment | POST /pembayaran/mandiri/ | user_payment_form.html | TC-008 |
| FR-012 (verifikasi pembayaran) | UC-006 | BR-003, BR-007 | Payment, Invoice | POST /pembayaran/pk/verifikasi/ | payment_list.html | TC-009 |
| FR-016 (petugas mulai WO) | UC-008 | BR-004, BR-011 | WorkOrder | POST /work-order/pk/start/ | workorder_list.html | TC-011 |
| FR-017 (upload bukti) | UC-009 | BR-012 | ServiceEvidence | POST /work-order/wo_pk/bukti/ | workorder_detail.html | TC-012 |
| FR-020 (verifikasi WO) | UC-010 | BR-005, BR-013 | WorkOrder, Schedule, Period, SepticTank | POST /work-order/pk/verify/ | workorder_detail.html | TC-013 |
| FR-022 (audit log) | — | — | AuditLog | (semua view sensitif) | audit_log_list.html | TC-020 |
| FR-029 (IDOR protection) | UC-002 | BR-014 | House | GET /rumah/pk/ | — | TC-004 |
| NFR-004 (file upload limit) | UC-009 | BR-012 | ServiceEvidence | POST /work-order/wo_pk/bukti/ | workorder_detail.html | TC-016, TC-017 |

---

## 29. Implementation Roadmap

### Phase 1: Foundation ✅ COMPLETED
- Django project setup, Custom User Model, RBAC roles
- Core app: House, SepticTank, AuditLog
- Authentication (login/logout)

### Phase 2: Billing ✅ COMPLETED
- ServicePlan, ServicePeriod, Invoice (auto-generate 36)
- Payment tracking + verifikasi

### Phase 3: Scheduling & Work Order ✅ COMPLETED
- ServiceSchedule, WorkOrder, ServiceEvidence
- Status lifecycle: ASSIGNED → IN_PROGRESS → SUBMITTED → VERIFIED
- Dynamic employee assignment

### Phase 4: RBAC & Security ✅ COMPLETED
- IDOR protection di House views
- Role check di semua view sensitif
- File upload validation
- Audit logging semua aksi

### Phase 5: Dashboard & UX ✅ COMPLETED
- Admin Dashboard (ringkasan, WO pending, payment pending)
- Petugas Dashboard (tugas aktif)
- Warga Dashboard (status, jadwal, kontak WA)
- Inline form laporan petugas di detail WO

### Phase 6: Security Hardening 🔄 IN PROGRESS
- [ ] Secret Key → environment variable
- [ ] Rate limiting login
- [ ] HTTPS & secure cookie settings
- [ ] MIME type validation dengan python-magic
- [ ] Media file authentication

### Phase 7: Production Readiness 📋 PLANNED
- [ ] Migrasi database ke PostgreSQL
- [ ] Nginx reverse proxy config
- [ ] Backup otomatis database & media
- [ ] CI/CD pipeline (GitHub Actions)
- [ ] Error monitoring (Sentry)

### Phase 8: Feature Extension 📋 FUTURE
- [ ] Notifikasi in-app / WhatsApp API
- [ ] Laporan & export Excel/PDF
- [ ] COORDINATOR role implementation
- [ ] Multi-kelurahan support
- [ ] Mobile-friendly PWA

---

## Checklist Final Design Review

- [x] Requirement lengkap (FR-001 s.d. FR-030, NFR-001 s.d. NFR-012)
- [x] Scope jelas (In Scope / Out of Scope)
- [x] Stakeholder lengkap (Warga, Petugas, Admin, Koordinator)
- [x] Role & RBAC Matrix lengkap
- [x] Business Process (BP-01 s.d. BP-11)
- [x] Domain Model (12 entities)
- [x] ERD Conceptual + Logical + Physical
- [x] Data Dictionary (semua tabel)
- [x] Use Case Specification (UC-001 s.d. UC-010)
- [x] State Machine (House, Payment, WorkOrder, ServicePeriod, Invoice)
- [x] Architecture Design (Layered Monolith Django MVT)
- [x] API Design (semua URL/endpoint)
- [x] Authentication & Authorization Design
- [x] Security Design (Threat Model STRIDE)
- [x] File Upload Design
- [x] Payment Design (price integrity)
- [x] Scheduling Design
- [x] Work Order Design (lifecycle + dynamic employee)
- [x] Audit Log Design (20 action codes)
- [x] Frontend Information Architecture (Sitemap)
- [x] Business Rule Catalog (BR-001 s.d. BR-015)
- [x] Validation Matrix
- [x] Testing Strategy & Test Cases (TC-001 s.d. TC-022)
- [x] Deployment Design
- [x] ADR (8 keputusan arsitektur)
- [x] Risk Register (R-001 s.d. R-010)
- [x] Traceability Matrix
- [x] Implementation Roadmap (Phase 1-8)
- [x] Cross-diagram consistency diperiksa (semua nama entitas konsisten)

---

*Dokumen ini dihasilkan berdasarkan investigasi langsung terhadap codebase SENJA PSU Kukar (commit: main branch, 2026-09-05). Tidak ada nama entitas, tabel, URL, atau fungsi yang dikarang — seluruhnya berdasarkan kode aktual.*

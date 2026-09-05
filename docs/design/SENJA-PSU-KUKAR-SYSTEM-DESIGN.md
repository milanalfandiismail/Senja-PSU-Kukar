# SENJA PSU KUKAR — Dokumen Perancangan Sistem

> Dokumen ini merupakan perancangan sistem dari aplikasi **SENJA PSU Kukar** yang sudah dibangun.
> Berdasarkan codebase aktual (branch `main`) — bukan asumsi atau rancangan fiktif.
> Bagian **"Ke Depan"** menandai fitur yang belum ada tapi diusulkan untuk pengembangan selanjutnya.

**Versi:** 2.0.0 | **Tanggal:** 2026-09-05 | **Status:** Final

---

## Daftar Isi

1. [PRD — Product Requirements Document](#1-prd--product-requirements-document)
2. [Gambaran Sistem](#2-gambaran-sistem)
3. [Arsitektur Sistem](#3-arsitektur-sistem)
4. [Modul & Dependensi](#4-modul--dependensi)
5. [ERD — Entity Relationship Diagram](#5-erd--entity-relationship-diagram)
6. [Class Diagram (Model Layer)](#6-class-diagram-model-layer)
7. [Role & Hak Akses (RBAC)](#7-role--hak-akses-rbac)
8. [Use Case Diagram](#8-use-case-diagram)
9. [State Diagram — Status Alur Kerja](#9-state-diagram--status-alur-kerja)
10. [Data Flow Diagram (DFD)](#10-data-flow-diagram-dfd)
11. [Alur Proses Bisnis Utama](#11-alur-proses-bisnis-utama)
12. [Struktur URL (API Web)](#12-struktur-url-api-web)
13. [Desain Database (Data Dictionary)](#13-desain-database-data-dictionary)
14. [Business Rules](#14-business-rules)
15. [Keamanan Sistem](#15-keamanan-sistem)
16. [Rencana Pengujian (Test Plan)](#16-rencana-pengujian-test-plan)
17. [Deployment](#17-deployment)
18. [🚀 Pengembangan Ke Depan (Future Scope)](#18--pengembangan-ke-depan-future-scope)

---

## 1. PRD — Product Requirements Document

### 1.1 Latar Belakang & Masalah

Layanan penyedotan tinja terjadwal di Dinas Perumahan dan Kawasan Permukiman (PKP) Kabupaten Kutai Kartanegara sebelumnya dikelola secara **manual**: pencatatan warga di buku/spreadsheet, pembayaran via kwitansi fisik, penugasan petugas lewat telepon, dan tidak ada rekam jejak yang terstruktur.

**Masalah utama yang diselesaikan:**

| Masalah | Sebelum | Sesudah SENJA |
|---|---|---|
| Pendataan warga | Buku/Excel, mudah hilang/duplikat | Database terpusat + verifikasi Admin |
| Penjadwalan | Manual, tidak terpantau | Otomatis per periode layanan |
| Pembayaran | Kwitansi fisik | Invoice digital, cicilan 36 bulan |
| Penugasan petugas | Telepon/WA informal | Work Order digital, tracking status |
| Bukti pekerjaan | Foto di HP tidak tersimpan | Upload terpusat (3 foto + TTD + GPS) |
| Audit trail | Tidak ada | AuditLog semua aksi sensitif |

### 1.2 Tujuan Produk

1. Mendigitalisasi seluruh alur layanan sedot tinja — dari pendaftaran rumah hingga verifikasi pekerjaan
2. Memberikan transparansi kepada warga soal tagihan, jadwal, dan status pekerjaan
3. Memudahkan petugas lapangan melaporkan hasil kerja secara digital
4. Memberikan Admin tools untuk memantau dan memverifikasi seluruh proses

### 1.3 Pengguna Sistem

| Pengguna | Role | Jumlah Estimasi |
|---|---|---|
| Staff Admin Dinas PKP | ADMIN | 1–3 orang |
| Petugas Lapangan | EMPLOYEE | 2–5 orang |
| Warga/Masyarakat | CUSTOMER | ±100 kepala keluarga (pilot) |
| Koordinator | COORDINATOR | 1 orang (belum full) |

### 1.4 Cakupan (Scope)

**Dalam lingkup (sudah dibangun):**
- Autentikasi & RBAC
- Pendaftaran & verifikasi rumah + septic tank
- Manajemen paket layanan
- Periode layanan 36 bulan + auto-generate 36 invoice
- Pembayaran mandiri warga + upload bukti
- Verifikasi pembayaran oleh Admin
- Penjadwalan penyedotan (7 hari ke depan)
- Work Order + penugasan petugas
- Upload bukti lapangan (3 foto, TTD, GPS, volume, kondisi)
- Verifikasi/penolakan pekerjaan oleh Admin
- Audit log seluruh aksi sensitif
- Dashboard per role

**Di luar lingkup saat ini:**
- Payment gateway otomatis (Midtrans/Xendit)
- Notifikasi push/SMS/email otomatis
- Mobile app native (Android/iOS)
- Integrasi GIS/peta interaktif
- Multi-kelurahan (saat ini pilot Kelurahan Panji)
- Laporan keuangan terintegrasi

### 1.5 Success Metrics

| Metrik | Target |
|---|---|
| Warga terdaftar | ≥ 50 rumah (pilot) |
| Waktu verifikasi rumah | < 2 hari kerja |
| Tingkat pembayaran tepat waktu | Termonitor & terlacak |
| Work Order selesai terverifikasi | 100% ada bukti foto |
| Audit trail | 100% aksi sensitif tercatat |

---

## 2. Gambaran Sistem

**SENJA PSU Kukar** adalah aplikasi web berbasis Django untuk mendigitalisasi layanan penyedotan tinja terjadwal di Dinas PKP Kabupaten Kutai Kartanegara.

| Aspek | Detail |
|---|---|
| **Stack** | Python 3.12 / Django 4.2, SQLite3, Bootstrap 5, WhiteNoise |
| **Lokasi Pilot** | Kelurahan Panji, Kecamatan Tenggarong, Kab. Kutai Kartanegara |
| **Timezone** | Asia/Makassar (WITA, UTC+8) |
| **Bahasa UI** | Bahasa Indonesia (`LANGUAGE_CODE = 'id'`) |
| **Akses** | Web browser (desktop & mobile-friendly) |

---

## 3. Arsitektur Sistem

Sistem menggunakan arsitektur **Monolith Django MVT** (Model–View–Template).

```mermaid
graph TD
    Browser["🌐 Browser\nWarga / Petugas / Admin"]

    subgraph Django["Django Application (Monolith MVT)"]
        direction TB
        Templates["🖥️ Presentation Layer\nTemplates HTML + Static CSS/JS\nWhiteNoise static serving"]
        Views["⚙️ Application Layer\nViews: FBV + CBV\nForm validation, Business logic"]
        Models["📐 Domain Layer\nModels via Django ORM\nDomain services: log_audit, generate_invoices, process_payment"]
    end

    subgraph Infra["Infrastructure"]
        DB[("🗄️ Database\nSQLite dev\nPostgreSQL prod")]
        Media["📁 Media Storage\n/media/\nbukti bayar, foto lapangan, TTD"]
        Static["📦 Static Files\n/staticfiles/\nCSS, JS, images"]
    end

    Browser -->|"HTTP/HTTPS"| Templates
    Templates <--> Views
    Views <--> Models
    Models -->|"SQL ORM"| DB
    Views -->|"Upload"| Media
    Templates -->|"Serve"| Static
```

---

## 4. Modul & Dependensi

```mermaid
graph LR
    core["📦 core\nUser · House · SepticTank · AuditLog\nPermissions"]
    billing["📦 billing\nServicePlan · ServicePeriod\nInvoice · Payment\nservices.py"]
    employees["📦 employees\nEmployee"]
    scheduling["📦 scheduling\nServiceSchedule · WorkOrder\nServiceEvidence"]
    dashboard["📦 dashboard\nViews per role\nAdmin · Petugas · Warga"]
    notifications["📦 notifications\n(stub — belum aktif)"]

    billing --> core
    employees --> core
    scheduling --> billing
    scheduling --> employees
    scheduling --> core
    dashboard --> core
    dashboard --> billing
    dashboard --> scheduling
    dashboard --> employees
```

---

## 5. ERD — Entity Relationship Diagram

### Conceptual ERD

```mermaid
erDiagram
    USER ||--o| HOUSE : "memiliki (1:1)"
    USER ||--o| EMPLOYEE : "adalah (1:1)"
    HOUSE ||--o| SEPTICTANK : "punya (1:1)"
    SEPTICTANK ||--o{ SERVICEPERIOD : "dilayani (1:N)"
    SERVICEPLAN ||--o{ SERVICEPERIOD : "diterapkan (1:N)"
    SERVICEPERIOD ||--o{ INVOICE : "hasilkan 36x (1:N)"
    INVOICE ||--o{ PAYMENT : "dibayar (1:N)"
    SERVICEPERIOD ||--o| SERVICESCHEDULE : "jadwal (1:1)"
    SERVICESCHEDULE ||--o| WORKORDER : "WO (1:1)"
    EMPLOYEE ||--o{ WORKORDER : "ditugaskan (1:N)"
    WORKORDER ||--o| SERVICEEVIDENCE : "bukti (1:1)"
    USER ||--o{ AUDITLOG : "rekam jejak (1:N)"
```

### Relasi Kunci

| Relasi | Jenis | Delete Rule |
|---|---|---|
| `User` → `House` | OneToOne (FK di House) | SET_NULL |
| `User` → `Employee` | OneToOne (FK di Employee) | SET_NULL |
| `House` → `SepticTank` | OneToOne | CASCADE |
| `SepticTank` → `ServicePeriod` | FK | PROTECT |
| `ServicePlan` → `ServicePeriod` | FK | PROTECT |
| `ServicePeriod` → `Invoice` | FK | CASCADE |
| `Invoice` → `Payment` | FK | PROTECT |
| `ServicePeriod` → `ServiceSchedule` | OneToOne | CASCADE |
| `ServiceSchedule` → `WorkOrder` | OneToOne | CASCADE |
| `Employee` → `WorkOrder` | FK | PROTECT |
| `WorkOrder` → `ServiceEvidence` | OneToOne | CASCADE |

---

## 6. Class Diagram (Model Layer)

Menampilkan method dan property penting dari setiap model.

```mermaid
classDiagram
    class User {
        +UUID id
        +str username
        +str role
        +bool is_active
        +is_admin() bool
        +is_field_employee() bool
        +is_customer_user() bool
        +is_coordinator() bool
    }

    class House {
        +UUID id
        +str head_of_family
        +str nik
        +str phone
        +str address
        +str rt, rw, kelurahan
        +Decimal latitude, longitude
        +str verification_status
        +str rejection_reason
        +datetime verified_at
        +str status
        +area_display() str
        +full_address_display() str
        +owner_display() str
        +has_septic_tank() bool
    }

    class SepticTank {
        +UUID id
        +Decimal capacity_m3
        +str tank_type
        +str condition
        +int construction_year
        +date last_service_date
    }

    class ServicePlan {
        +UUID id
        +str plan_code
        +str plan_name
        +Decimal total_amount
        +int payment_period
        +monthly_amount() Decimal
    }

    class ServicePeriod {
        +UUID id
        +date start_date, end_date
        +date service_due_date
        +Decimal total_amount, paid_amount, remaining_amount
        +str payment_status, service_status
        +update_payment_status()
        +update_service_status()
        +save()
    }

    class Invoice {
        +UUID id
        +str invoice_number
        +date period_start, period_end
        +Decimal amount
        +date due_date
        +str status
    }

    class Payment {
        +UUID id
        +Decimal amount
        +str payment_method
        +str reference_number
        +datetime paid_at
        +ImageField proof_image
        +str status
        +str rejection_reason
    }

    class Employee {
        +UUID id
        +str name
        +str employee_code
        +str phone
        +str employee_role
        +str status
    }

    class ServiceSchedule {
        +UUID id
        +date scheduled_date
        +time scheduled_time
        +str status
        +str notes
    }

    class WorkOrder {
        +UUID id
        +str wo_number
        +datetime start_time, end_time
        +str status
        +Decimal volume_m3
        +str notes
        +datetime submitted_at, verified_at
        +str rejection_reason
    }

    class ServiceEvidence {
        +UUID id
        +ImageField photo_before
        +ImageField photo_during
        +ImageField photo_after
        +ImageField signature
        +Decimal latitude, longitude
        +datetime recorded_at
        +str notes
    }

    class AuditLog {
        +UUID id
        +str action
        +str object_type
        +str object_id
        +str details
        +str ip_address
        +datetime created_at
    }

    User "1" --> "0..1" House
    User "1" --> "0..1" Employee
    House "1" --> "0..1" SepticTank
    SepticTank "1" --> "0..*" ServicePeriod
    ServicePlan "1" --> "0..*" ServicePeriod
    ServicePeriod "1" --> "0..*" Invoice
    Invoice "1" --> "0..*" Payment
    ServicePeriod "1" --> "0..1" ServiceSchedule
    ServiceSchedule "1" --> "0..1" WorkOrder
    Employee "1" --> "0..*" WorkOrder
    WorkOrder "1" --> "0..1" ServiceEvidence
    User "1" --> "0..*" AuditLog
```

---

## 7. Role & Hak Akses (RBAC)

Didefinisikan di `core.User.role` dan di-enforce di setiap view via `core.permissions`.

### Matriks Akses Lengkap

| Fitur | Warga | Petugas | Admin |
|---|:---:|:---:|:---:|
| **Autentikasi** | | | |
| Login / Logout | ✓ | ✓ | ✓ |
| **Rumah & Septic Tank** | | | |
| Tambah rumah sendiri | ✓ | — | ✓ |
| Lihat rumah sendiri | ✓ | — | ✓ (semua) |
| Edit rumah sendiri | ✓ | — | ✓ |
| Verifikasi / Tolak rumah | — | — | ✓ |
| Tambah / Edit SepticTank | — | — | ✓ |
| **Billing** | | | |
| Lihat / Tambah paket layanan | — | — | ✓ |
| Buat periode layanan | — | — | ✓ |
| Lihat invoice sendiri | ✓ | — | ✓ (semua) |
| Pembayaran mandiri + bukti | ✓ | — | — |
| Catat pembayaran (Admin) | — | — | ✓ |
| Verifikasi / Tolak pembayaran | — | — | ✓ |
| **Penjadwalan** | | | |
| Lihat jadwal 7 hari | ✓ | ✓ | ✓ |
| Buat jadwal | — | — | ✓ |
| **Work Order** | | | |
| Lihat daftar WO | — | ✓ | ✓ |
| Buat WO + tugaskan petugas | — | — | ✓ |
| Mulai kerja (start) | — | ✓ | — |
| Upload bukti lapangan | — | ✓ | — |
| Submit pekerjaan | — | ✓ | — |
| Verifikasi / Tolak WO | — | — | ✓ |
| **Manajemen Petugas** | | | |
| Lihat / Tambah / Edit petugas | — | — | ✓ |
| **Audit & Monitoring** | | | |
| Lihat Audit Log | — | — | ✓ |
| Dashboard Admin | — | — | ✓ |
| Dashboard Petugas | — | ✓ | — |
| Dashboard Warga | ✓ | — | — |

### Permission Helpers (`core/permissions.py`)

| Mixin / Decorator | Digunakan untuk |
|---|---|
| `AdminRequiredMixin` | CBV yang hanya boleh diakses Admin |
| `StaffRequiredMixin` | CBV untuk Admin + Petugas |
| `@admin_required` | FBV yang hanya boleh diakses Admin |
| `LoginRequiredMixin` | Semua view yang butuh login |

---

## 8. Use Case Diagram

```mermaid
graph TD
    subgraph Sistem["SENJA PSU KUKAR"]
        UC1["UC-01: Login"]
        UC2["UC-02: Daftar Rumah"]
        UC3["UC-03: Verifikasi Rumah"]
        UC4["UC-04: Bayar Mandiri"]
        UC5["UC-05: Verifikasi Bayar"]
        UC6["UC-06: Buat Periode + Invoice"]
        UC7["UC-07: Buat Jadwal"]
        UC8["UC-08: Buat Work Order"]
        UC9["UC-09: Mulai Pekerjaan"]
        UC10["UC-10: Upload Bukti + Submit"]
        UC11["UC-11: Verifikasi WO"]
        UC12["UC-12: Lihat Audit Log"]
        UC13["UC-13: Lihat Dashboard"]
    end

    Warga(["👤 Warga"])
    Petugas(["🔧 Petugas"])
    Admin(["👑 Admin"])

    Warga --> UC1
    Warga --> UC2
    Warga --> UC4
    Warga --> UC13

    Petugas --> UC1
    Petugas --> UC9
    Petugas --> UC10
    Petugas --> UC13

    Admin --> UC1
    Admin --> UC3
    Admin --> UC5
    Admin --> UC6
    Admin --> UC7
    Admin --> UC8
    Admin --> UC11
    Admin --> UC12
    Admin --> UC13
```

### Spesifikasi Use Case Kunci

| UC | Nama | Actor | Precondition | Hasil |
|---|---|---|---|---|
| UC-02 | Daftar Rumah | Warga | Login | House.verification_status = PENDING |
| UC-03 | Verifikasi Rumah | Admin | Rumah PENDING ada | VERIFIED / REJECTED + AuditLog |
| UC-04 | Bayar Mandiri | Warga | Punya invoice UNPAID | Payment.status = PENDING |
| UC-05 | Verifikasi Bayar | Admin | Payment PENDING ada | Invoice=PAID, paid_amount += amount |
| UC-08 | Buat WO | Admin | ServiceSchedule ada, Employee aktif | WorkOrder ASSIGNED |
| UC-09 | Mulai Pekerjaan | Petugas | WO ASSIGNED | WO IN_PROGRESS, wo.employee diperbarui |
| UC-10 | Upload Bukti | Petugas | WO IN_PROGRESS | ServiceEvidence dibuat, WO SUBMITTED |
| UC-11 | Verifikasi WO | Admin | WO SUBMITTED | Cascade: WO+Schedule+Period+SepticTank diperbarui |

---

## 9. State Diagram — Status Alur Kerja

### 9.1 Verifikasi Rumah

```mermaid
stateDiagram-v2
    [*] --> PENDING : Warga daftar rumah

    PENDING --> VERIFIED : Admin verifikasi
    PENDING --> REJECTED : Admin tolak

    REJECTED --> PENDING : Warga edit ulang\n→ status otomatis reset

    VERIFIED --> [*]
```

### 9.2 Work Order

```mermaid
stateDiagram-v2
    [*] --> ASSIGNED : Admin buat WO

    ASSIGNED --> IN_PROGRESS : Petugas klik Mulai\n[wo.employee diperbarui]

    IN_PROGRESS --> SUBMITTED : Petugas upload bukti + submit\n[ServiceEvidence dibuat]

    SUBMITTED --> VERIFIED : Admin verifikasi ✓
    SUBMITTED --> REJECTED : Admin tolak ✗

    REJECTED --> IN_PROGRESS : Petugas resubmit\n[ServiceEvidence lama dihapus]

    VERIFIED --> [*] : Cascade:\n· Schedule = COMPLETED\n· Period = COMPLETED\n· SepticTank.last_service_date = today
```

### 9.3 Pembayaran

```mermaid
stateDiagram-v2
    [*] --> PENDING : Warga / Admin submit

    PENDING --> VERIFIED : Admin verifikasi\n[Invoice = PAID\npaid_amount += amount]
    PENDING --> REJECTED : Admin tolak

    VERIFIED --> [*]
```

### 9.4 Status Layanan (ServicePeriod)

```mermaid
stateDiagram-v2
    [*] --> UPCOMING : ServicePeriod dibuat

    UPCOMING --> DUE_SOON : Sisa ≤ 90 hari
    DUE_SOON --> DUE : Sisa ≤ 30 hari
    DUE --> OVERDUE : Lewat jatuh tempo (tidak dijadwalkan)

    DUE --> SCHEDULED : Admin buat jadwal
    DUE_SOON --> SCHEDULED : Admin buat jadwal lebih awal
    OVERDUE --> SCHEDULED : Admin buat jadwal terlambat

    SCHEDULED --> COMPLETED : WO Verified ✓

    COMPLETED --> [*]
```

---

## 10. Data Flow Diagram (DFD)

### Level 0 — Context Diagram

```mermaid
graph LR
    Warga(["👤 Warga"])
    Petugas(["🔧 Petugas"])
    Admin(["👑 Admin"])

    Sistem["⚙️ SENJA PSU KUKAR"]

    Warga -->|"Data rumah, bukti bayar"| Sistem
    Sistem -->|"Status tagihan, jadwal"| Warga

    Petugas -->|"Laporan pekerjaan, foto bukti"| Sistem
    Sistem -->|"Daftar WO, detail tugas"| Petugas

    Admin -->|"Verifikasi, keputusan, data paket"| Sistem
    Sistem -->|"Laporan, dashboard, audit log"| Admin
```

### Level 1 — Proses Utama

```mermaid
graph TD
    subgraph P1["P1: Manajemen Identitas"]
        P11["P1.1 Login/Logout"]
        P12["P1.2 Kelola Data Rumah"]
        P13["P1.3 Verifikasi Rumah"]
    end

    subgraph P2["P2: Manajemen Tagihan"]
        P21["P2.1 Buat Paket & Periode"]
        P22["P2.2 Generate Invoice (36x)"]
        P23["P2.3 Proses Pembayaran"]
        P24["P2.4 Verifikasi Pembayaran"]
    end

    subgraph P3["P3: Manajemen Pekerjaan"]
        P31["P3.1 Buat Jadwal"]
        P32["P3.2 Buat Work Order"]
        P33["P3.3 Pelaksanaan & Upload Bukti"]
        P34["P3.4 Verifikasi Pekerjaan"]
    end

    subgraph P4["P4: Monitoring"]
        P41["P4.1 Dashboard per Role"]
        P42["P4.2 Audit Log"]
    end

    Warga(["👤 Warga"]) --> P11
    Warga --> P12
    Warga --> P23
    Admin(["👑 Admin"]) --> P13
    Admin --> P21
    Admin --> P24
    Admin --> P31
    Admin --> P32
    Admin --> P34
    Petugas(["🔧 Petugas"]) --> P33

    P22 --> P23
    P31 --> P32
    P32 --> P33
    P33 --> P34
    P34 --> P41
    P34 --> P42
```

---

## 11. Alur Proses Bisnis Utama

### BP-01: Registrasi Rumah oleh Warga

```mermaid
sequenceDiagram
    actor Warga
    participant Sistem
    actor Admin

    Warga->>Sistem: Buka /rumah/tambah/
    Warga->>Sistem: Isi form + submit
    Sistem->>Sistem: House dibuat\n(verification_status=PENDING)
    Sistem-->>Warga: "Menunggu Verifikasi"

    Admin->>Sistem: Lihat daftar rumah PENDING
    alt Disetujui
        Admin->>Sistem: Klik Verifikasi
        Sistem->>Sistem: status=VERIFIED\nverified_by=Admin\nAuditLog: VERIFY_HOUSE
        Sistem-->>Admin: Sukses
    else Ditolak
        Admin->>Sistem: Klik Tolak + isi alasan
        Sistem->>Sistem: status=REJECTED\nrejection_reason=...\nAuditLog: REJECT_HOUSE
    end
```

### BP-02: Pembayaran Mandiri Warga

```mermaid
sequenceDiagram
    actor Warga
    participant Sistem
    actor Admin

    Warga->>Sistem: Buka /pembayaran/mandiri/
    Warga->>Sistem: Pilih invoice + isi jumlah\n+ upload foto bukti
    Sistem->>Sistem: Payment dibuat (status=PENDING)\nAuditLog: CREATE_PAYMENT, UPLOAD_PAYMENT_PROOF

    Admin->>Sistem: Lihat daftar payment PENDING
    alt Bukti valid
        Admin->>Sistem: Klik Verifikasi
        Sistem->>Sistem: Payment=VERIFIED\nInvoice.status=PAID\nServicePeriod.paid_amount += amount\nAuditLog: VERIFY_PAYMENT
    else Tidak valid
        Admin->>Sistem: Klik Tolak + alasan
        Sistem->>Sistem: Payment=REJECTED\nAuditLog: REJECT_PAYMENT
    end
```

### BP-03: Lifecycle Work Order

```mermaid
sequenceDiagram
    actor Admin
    actor Petugas
    participant Sistem

    Admin->>Sistem: Buat ServiceSchedule\n(tanggal jadwal dari ServicePeriod DUE)
    Admin->>Sistem: Buat WorkOrder → pilih petugas
    Sistem->>Sistem: WO.status=ASSIGNED\nAuditLog: CREATE_WORK

    Petugas->>Sistem: Login → lihat daftar WO
    Petugas->>Sistem: Klik "Mulai Pengerjaan"
    Sistem->>Sistem: WO.status=IN_PROGRESS\nstart_time=now()\nwo.employee=petugas aktif\nAuditLog: START_WORK

    Petugas->>Sistem: Upload 3 foto + TTD + volume + kondisi + GPS
    Petugas->>Sistem: Submit laporan
    Sistem->>Sistem: ServiceEvidence dibuat\nWO.status=SUBMITTED\nAuditLog: UPLOAD_ATTACHMENT + SUBMIT_WORK

    Admin->>Sistem: Review bukti di detail WO
    alt WO Valid
        Admin->>Sistem: Verifikasi
        Sistem->>Sistem: WO=VERIFIED\nSchedule=COMPLETED\nPeriod.service_status=COMPLETED\nSepticTank.last_service_date=today\nAuditLog: VERIFY_WORK
    else WO Perlu Diperbaiki
        Admin->>Sistem: Tolak + alasan
        Sistem->>Sistem: WO=REJECTED\nAuditLog: REJECT_WORK
        Petugas->>Sistem: Resubmit\n[ServiceEvidence lama dihapus]
    end
```

---

## 12. Struktur URL (API Web)

### Autentikasi

| URL | Method | View | Role |
|---|---|---|---|
| `/auth/login/` | GET/POST | `login_view` | Semua |
| `/auth/logout/` | GET | `logout_view` | Login |

### Rumah & SepticTank

| URL | Method | Role | Keterangan |
|---|---|---|---|
| `/rumah/` | GET | Admin | Semua rumah (search, filter RT/RW) |
| `/rumah/tambah/` | GET/POST | Warga, Admin | Form daftar rumah |
| `/rumah/<uuid>/` | GET | Warga (own), Admin | Detail + septic tank |
| `/rumah/<uuid>/edit/` | GET/POST | Warga (own), Admin | Edit data rumah |
| `/rumah/<uuid>/verifikasi/` | POST | Admin | Verifikasi rumah |
| `/rumah/<uuid>/tolak/` | POST | Admin | Tolak rumah |
| `/rumah/<uuid>/septic-tank/tambah/` | GET/POST | Admin | Tambah ST |
| `/septic-tank/<uuid>/edit/` | GET/POST | Admin | Edit ST |

### Billing

| URL | Method | Role | Keterangan |
|---|---|---|---|
| `/paket/` | GET | Admin | Daftar paket |
| `/paket/tambah/` | GET/POST | Admin | Tambah paket |
| `/paket/<uuid>/edit/` | GET/POST | Admin | Edit paket |
| `/periode/` | GET | Admin | Daftar periode layanan |
| `/periode/buat/` | GET/POST | Admin | Buat periode + 36 invoice |
| `/periode/<uuid>/` | GET | Admin | Detail periode |
| `/invoice/` | GET | Admin | Semua invoice |
| `/invoice/<uuid>/` | GET | Admin, Warga | Detail invoice |
| `/invoice/<uuid>/bayar/` | GET/POST | Admin | Catat bayar via Admin |
| `/pembayaran/` | GET | Admin | Semua pembayaran |
| `/pembayaran/mandiri/` | GET/POST | Warga | Bayar mandiri + upload bukti |
| `/pembayaran/<uuid>/verifikasi/` | POST | Admin | Verifikasi bayar |
| `/pembayaran/<uuid>/tolak/` | POST | Admin | Tolak bayar |

### Penjadwalan & Work Order

| URL | Method | Role | Keterangan |
|---|---|---|---|
| `/jadwal/` | GET | Semua | Jadwal 7 hari ke depan (paginasi 5/hal) |
| `/jadwal/buat/` | GET/POST | Admin | Buat jadwal dari periode DUE |
| `/jadwal/<uuid>/` | GET | Admin | Detail jadwal |
| `/work-order/` | GET | Petugas, Admin | Daftar semua WO |
| `/jadwal/<uuid>/work-order/buat/` | GET/POST | Admin | Buat WO + pilih petugas |
| `/work-order/<uuid>/` | GET | Petugas, Admin | Detail WO + form laporan inline |
| `/work-order/<uuid>/start/` | POST | Petugas | Mulai kerja |
| `/work-order/<uuid>/verify/` | POST | Admin | Verifikasi WO |
| `/work-order/<uuid>/reject/` | POST | Admin | Tolak WO |
| `/work-order/<uuid>/bukti/` | POST | Petugas | Upload bukti lapangan |

### Petugas & Lainnya

| URL | Method | Role | Keterangan |
|---|---|---|---|
| `/petugas/` | GET | Admin | Daftar petugas |
| `/petugas/tambah/` | GET/POST | Admin | Tambah petugas |
| `/petugas/<uuid>/edit/` | GET/POST | Admin | Edit petugas |
| `/audit-log/` | GET | Admin | Log semua aktivitas |
| `/dashboard/` | GET | Semua | Redirect ke dashboard sesuai role |

---

## 13. Desain Database (Data Dictionary)

### Ringkasan Tabel

| Tabel | App | PK | Penting |
|---|---|---|---|
| `core_user` | core | UUID | role, is_active |
| `core_house` | core | UUID | user_id (FK), verification_status |
| `core_septictank` | core | UUID | house_id (1:1), condition, last_service_date |
| `core_auditlog` | core | UUID | user_id, action, ip_address |
| `billing_serviceplan` | billing | UUID | plan_code (UNIQUE), total_amount, payment_period |
| `billing_serviceperiod` | billing | UUID | septic_tank_id, service_plan_id, paid_amount, service_status |
| `billing_invoice` | billing | UUID | invoice_number (UNIQUE), amount, status |
| `billing_payment` | billing | UUID | invoice_id, proof_image, status |
| `employees_employee` | employees | UUID | user_id (1:1), employee_code (UNIQUE) |
| `scheduling_serviceschedule` | scheduling | UUID | service_period_id (1:1), scheduled_date |
| `scheduling_workorder` | scheduling | UUID | schedule_id (1:1), employee_id, status |
| `scheduling_serviceevidence` | scheduling | UUID | work_order_id (1:1), 4x ImageField, GPS |

### Enum / Status Values

| Field | Nilai yang Diizinkan |
|---|---|
| `User.role` | `ADMIN` `CUSTOMER` `EMPLOYEE` `COORDINATOR` |
| `House.verification_status` | `PENDING` `VERIFIED` `REJECTED` |
| `SepticTank.condition` | `GOOD` `FAIR` `POOR` `REPAIR_NEEDED` `DAMAGED` `INACCESSIBLE` |
| `SepticTank.tank_type` | `CONVENTIONAL` `BIOFILTER` `OTHER` |
| `ServicePeriod.payment_status` | `UNPAID` `PARTIAL` `PAID` `OVERDUE` |
| `ServicePeriod.service_status` | `UPCOMING` `DUE_SOON` `DUE` `SCHEDULED` `COMPLETED` `OVERDUE` |
| `Invoice.status` | `UNPAID` `PAID` `OVERDUE` |
| `Payment.status` | `PENDING` `VERIFIED` `REJECTED` |
| `Payment.payment_method` | `CASH` `TRANSFER` `QRIS` `OTHER` |
| `Employee.employee_role` | `FIELD` `COORDINATOR` `DRIVER` |
| `ServiceSchedule.status` | `PENDING` `SCHEDULED` `RESCHEDULED` `COMPLETED` `CANCELLED` |
| `WorkOrder.status` | `ASSIGNED` `IN_PROGRESS` `SUBMITTED` `VERIFIED` `REJECTED` `CANCELLED` |

---

## 14. Business Rules

| ID | Aturan | Di mana |
|---|---|---|
| BR-01 | Rumah baru dari warga wajib `PENDING` → diverifikasi Admin | HouseCreateView |
| BR-02 | Upload bukti bayar tidak otomatis memvalidasi — harus Admin verifikasi | user_payment_create |
| BR-03 | Verifikasi bayar: `Invoice=PAID`, `paid_amount += amount`, `remaining_amount` dikurangi | payment_verify |
| BR-04 | Saat petugas mulai/submit WO, `wo.employee` diperbarui ke petugas yang aktif | workorder_start |
| BR-05 | Hanya Admin yang dapat verifikasi/tolak WO | workorder_verify/reject |
| BR-06 | Warga edit rumah VERIFIED/REJECTED → status reset ke PENDING | HouseUpdateView |
| BR-07 | 36 Invoice di-generate otomatis saat ServicePeriod dibuat (via `generate_invoices()`) | service_period_create |
| BR-08 | WO hanya bisa dibuat jika ServiceSchedule ada | workorder_create |
| BR-09 | WO VERIFIED → cascade update: Schedule, Period, SepticTank.last_service_date | workorder_verify |
| BR-10 | Warga hanya akses data rumah sendiri (`House.objects.filter(user=request.user)`) | HouseListView/DetailView |
| BR-11 | File upload max 5MB, ekstensi: `.jpg` `.jpeg` `.png` `.webp` | evidence_create |
| BR-12 | WO REJECTED → petugas bisa resubmit (ServiceEvidence lama dihapus) | evidence_create |
| BR-13 | Admin search rumah bisa by: nama, NIK, telepon, alamat | HouseListView.get_queryset |

---

## 15. Keamanan Sistem

### Sudah Diterapkan

| Aspek | Detail |
|---|---|
| **Autentikasi** | Django session-based, PBKDF2 hashed password |
| **CSRF** | `CsrfViewMiddleware` + `{% csrf_token %}` wajib di semua form POST |
| **IDOR Protection** | Warga: `House.objects.filter(user=request.user)` |
| **Role Enforcement** | `AdminRequiredMixin`, `StaffRequiredMixin`, `@admin_required` |
| **File Upload** | Validasi ekstensi (`.jpg/.jpeg/.png/.webp`) + max 5MB |
| **Audit Trail** | `log_audit()` di semua aksi sensitif, dengan IP address |
| **SQL Injection** | Aman — Django ORM parameterized queries |
| **XSS** | Aman — Django template auto-escape |

### Perlu Diperbaiki Sebelum Production

| # | Masalah | Solusi |
|---|---|---|
| 1 | `SECRET_KEY` hardcoded di `settings.py` | Pindah ke `.env` + `python-decouple` |
| 2 | `DEBUG = True` | Env var → `False` di production |
| 3 | `ALLOWED_HOSTS = ['*']` | Batasi ke domain spesifik |
| 4 | SQLite → concurrent write terbatas | Migrasi ke PostgreSQL |
| 5 | Media files tidak terproteksi auth | Nginx X-Accel-Redirect atau private media endpoint |
| 6 | Login tidak ada rate limiting | Tambah `django-axes` atau Nginx `limit_req` |

---

## 16. Rencana Pengujian (Test Plan)

### Skenario Pengujian Utama

| ID | Skenario | Role | Expected |
|---|---|---|---|
| TC-01 | Login dengan kredensial valid | Semua | Redirect ke dashboard sesuai role |
| TC-02 | Login dengan kredensial salah | Semua | Error message, tidak masuk |
| TC-03 | Warga daftar rumah → status PENDING | Warga | House dibuat, verification_status=PENDING |
| TC-04 | Warga akses rumah orang lain (IDOR) | Warga | 403 / redirect |
| TC-05 | Admin verifikasi rumah PENDING | Admin | status=VERIFIED, AuditLog ada |
| TC-06 | Admin tolak rumah PENDING | Admin | status=REJECTED, rejection_reason terisi |
| TC-07 | Warga edit rumah VERIFIED → status reset | Warga | status=PENDING |
| TC-08 | Warga bayar mandiri + upload bukti | Warga | Payment.status=PENDING |
| TC-09 | Admin verifikasi pembayaran | Admin | Invoice=PAID, paid_amount bertambah |
| TC-10 | Admin tolak pembayaran | Admin | Payment.status=REJECTED |
| TC-11 | Buat ServicePeriod → 36 invoice | Admin | Invoice.count() == 36 |
| TC-12 | Petugas mulai WO ASSIGNED | Petugas | status=IN_PROGRESS, employee diperbarui |
| TC-13 | Petugas upload bukti + submit WO | Petugas | ServiceEvidence ada, status=SUBMITTED |
| TC-14 | Admin verifikasi WO → cascade update | Admin | WO=VERIFIED, Schedule=COMPLETED, Period=COMPLETED, SepticTank updated |
| TC-15 | Admin tolak WO | Admin | status=REJECTED, rejection_reason ada |
| TC-16 | Upload file > 5MB | Petugas | Error, upload ditolak |
| TC-17 | Upload file .html / .exe | Petugas | Error, ekstensi tidak valid |
| TC-18 | Warga akses `/audit-log/` | Warga | Forbidden / redirect |
| TC-19 | Petugas akses `/paket/tambah/` | Petugas | Forbidden |
| TC-20 | Login berhasil → AuditLog ada | Semua | AuditLog.action=LOGIN tercatat |

### Cara Jalankan Test

```bash
python manage.py test                  # semua test
python manage.py test core             # hanya app core
python manage.py test billing          # hanya app billing
python manage.py test scheduling       # hanya app scheduling
```

---

## 17. Deployment

### 17.1 Arsitektur Production yang Disarankan

Gunakan stack **VPS + Nginx + Gunicorn + PostgreSQL** — ini adalah standar deployment Django production yang stabil, murah, dan mudah dikelola.

```mermaid
graph TD
    Browser["🌐 Browser\nWarga / Petugas / Admin"]

    subgraph VPS["☁️ VPS / Server Linux (Ubuntu 22.04)"]
        Nginx["🔀 Nginx\n- HTTPS termination (SSL/TLS)\n- Reverse proxy ke Gunicorn\n- Serve /static/ dan /media/"]
        Gunicorn["⚙️ Gunicorn\nWSGI Server\n(3–4 worker processes)"]
        Django["📦 Django Application\nSENJA PSU Kukar"]
        PG[("🐘 PostgreSQL\nDatabase Production")]
        Media["📁 /var/www/senja/media/\n(foto, bukti, TTD)"]
        Static["📂 /var/www/senja/staticfiles/\n(CSS, JS)"]
    end

    Certbot["🔒 Let's Encrypt\n(SSL gratis via Certbot)"]
    Domain["🌐 Domain\ne.g. senja.disperkim-kukar.go.id"]

    Browser -->|"HTTPS :443"| Domain
    Domain --> Nginx
    Certbot --> Nginx
    Nginx -->|"proxy_pass :8000"| Gunicorn
    Nginx -->|"serve langsung"| Static
    Nginx -->|"serve langsung"| Media
    Gunicorn --> Django
    Django --> PG
    Django --> Media
```

### 17.2 Pilihan Platform Hosting

| Platform | Harga | Cocok untuk | Catatan |
|---|---|---|---|
| **VPS (Contabo / DigitalOcean / Hetzner)** | Rp 50–150rb/bulan | Production | Kontrol penuh, paling fleksibel |
| **Railway.app** | Free tier ada | Demo / staging | Auto-deploy dari GitHub, mudah setup |
| **PythonAnywhere** | Free tier ada | Demo ringan | Terbatas bandwidth, tidak ideal production |
| **Render.com** | Free tier ada | Staging | Auto-deploy GitHub, PostgreSQL tersedia |
| **VPS Lokal (Biznet/IDCloudHost)** | Rp 60–200rb/bulan | Production Instansi | Latency rendah, data lokal |

> **Rekomendasi untuk Dinas PKP Kukar:** VPS lokal Indonesia (IDCloudHost / Biznet Gio) karena data sensitif warga sebaiknya disimpan di server Indonesia.

### 17.3 Langkah Deploy ke VPS (Step-by-step)

#### Tahap 1 — Persiapan Server

```bash
# Update sistem
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install python3 python3-pip python3-venv postgresql postgresql-contrib nginx git -y
```

#### Tahap 2 — Setup PostgreSQL

```bash
sudo -u postgres psql

# Di dalam psql:
CREATE DATABASE senja_db;
CREATE USER senja_user WITH PASSWORD 'password_kuat_disini';
GRANT ALL PRIVILEGES ON DATABASE senja_db TO senja_user;
\q
```

#### Tahap 3 — Clone & Setup Aplikasi

```bash
# Buat folder project
sudo mkdir -p /var/www/senja
sudo chown $USER:$USER /var/www/senja
cd /var/www/senja

# Clone repo
git clone https://github.com/milanalfandiismail/Senja-PSU-Kukar.git .

# Virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies + tambahkan yang dibutuhkan production
pip install -r requirements.txt
pip install gunicorn psycopg2-binary python-decouple
```

#### Tahap 4 — Konfigurasi Environment

Buat file `.env` di root project:

```ini
# .env — JANGAN di-commit ke git!
SECRET_KEY=ganti_dengan_secret_key_panjang_dan_acak
DEBUG=False
ALLOWED_HOSTS=senja.disperkim-kukar.go.id,www.senja.disperkim-kukar.go.id

DB_ENGINE=django.db.backends.postgresql
DB_NAME=senja_db
DB_USER=senja_user
DB_PASSWORD=password_kuat_disini
DB_HOST=localhost
DB_PORT=5432
```

Kemudian buat `settings_production.py` atau ubah `settings.py` dengan:

```python
from decouple import config

SECRET_KEY = config('SECRET_KEY')
DEBUG = config('DEBUG', default=False, cast=bool)
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='').split(',')

DATABASES = {
    'default': {
        'ENGINE': config('DB_ENGINE'),
        'NAME': config('DB_NAME'),
        'USER': config('DB_USER'),
        'PASSWORD': config('DB_PASSWORD'),
        'HOST': config('DB_HOST', default='localhost'),
        'PORT': config('DB_PORT', default='5432'),
    }
}

# Security (wajib production)
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
```

#### Tahap 5 — Migrasi & Static Files

```bash
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser   # buat akun admin pertama
```

#### Tahap 6 — Setup Gunicorn

Buat systemd service `/etc/systemd/system/senja.service`:

```ini
[Unit]
Description=SENJA PSU Kukar — Gunicorn Service
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/senja
ExecStart=/var/www/senja/.venv/bin/gunicorn \
    --workers 3 \
    --bind unix:/var/www/senja/senja.sock \
    senja_psu_kukar.wsgi:application

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable senja
sudo systemctl start senja
sudo systemctl status senja   # pastikan Running
```

#### Tahap 7 — Setup Nginx

Buat file `/etc/nginx/sites-available/senja`:

```nginx
server {
    listen 80;
    server_name senja.disperkim-kukar.go.id www.senja.disperkim-kukar.go.id;

    # Redirect ke HTTPS
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl;
    server_name senja.disperkim-kukar.go.id;

    ssl_certificate /etc/letsencrypt/live/senja.disperkim-kukar.go.id/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/senja.disperkim-kukar.go.id/privkey.pem;

    # Static files (CSS, JS)
    location /static/ {
        alias /var/www/senja/staticfiles/;
        expires 30d;
    }

    # Media files (foto, bukti bayar, TTD)
    location /media/ {
        alias /var/www/senja/media/;
    }

    # Django app via Gunicorn
    location / {
        include proxy_params;
        proxy_pass http://unix:/var/www/senja/senja.sock;
        proxy_read_timeout 60s;
        client_max_body_size 10M;   # untuk upload foto
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/senja /etc/nginx/sites-enabled/
sudo nginx -t       # test konfigurasi
sudo systemctl restart nginx
```

#### Tahap 8 — SSL dengan Let's Encrypt (Gratis)

```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d senja.disperkim-kukar.go.id
# Certbot otomatis perbarui konfigurasi Nginx dan setup auto-renew
```

### 17.4 Update Aplikasi (Deploy Ulang)

```bash
cd /var/www/senja
git pull origin main
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
sudo systemctl restart senja
```

### 17.5 Dependencies Production Tambahan

Tambahkan ke `requirements.txt` saat siap production:

```
gunicorn          # WSGI server
psycopg2-binary   # PostgreSQL adapter
python-decouple   # .env management
```

### 17.6 Status Phase

| Phase | Status | Keterangan |
|---|---|---|
| Core + RBAC | ✅ Selesai | User, House, SepticTank, Auth |
| Billing | ✅ Selesai | ServicePlan, ServicePeriod, Invoice, Payment |
| Scheduling + WO | ✅ Selesai | ServiceSchedule, WorkOrder, ServiceEvidence |
| Dashboard | ✅ Selesai | Per role: Admin / Petugas / Warga |
| Seed Data | ✅ Selesai | `management/commands/seed_data.py` |
| Security Hardening | 🔄 Sebagian | Secret Key + DEBUG perlu pindah ke `.env` |
| Production Deploy | 📋 Planned | VPS + Nginx + Gunicorn + PostgreSQL |

---

## 18. 🚀 Pengembangan Ke Depan (Future Scope)

> Bagian ini berisi fitur yang **belum ada** di codebase saat ini, namun direkomendasikan untuk pengembangan selanjutnya. Tidak ada yang diimplementasikan — hanya usulan.

### F-01: Notifikasi Otomatis

**Tujuan:** Memberikan pemberitahuan otomatis ke warga tanpa harus cek manual.

| Sub-fitur | Keterangan |
|---|---|
| WhatsApp API (WA Cloud API) | Kirim pesan ke warga saat: tagihan jatuh tempo, jadwal H-3, WO selesai |
| Email notifikasi | Backup jika WA gagal |
| In-app notification | Bell icon di navbar, belum ada (notifications app sudah ada stub) |

**Yang perlu ditambahkan:**
- Integrasi `notifications` app yang sudah ada tapi masih stub
- Cron job / Django management command untuk trigger notifikasi terjadwal

---

### F-02: Ekspor Laporan (Excel / PDF)

**Tujuan:** Admin bisa download laporan pembayaran, WO selesai, daftar rumah.

| Laporan | Format |
|---|---|
| Rekap pembayaran per bulan | Excel (`.xlsx`) |
| Daftar WO selesai per periode | Excel / PDF |
| Daftar rumah per RT/RW | Excel |
| Laporan audit log | Excel |

**Library yang bisa digunakan:** `openpyxl` (Excel), `WeasyPrint` / `xhtml2pdf` (PDF)

---

### F-03: Peta Interaktif (GIS)

**Tujuan:** Visualisasi lokasi rumah dan jadwal penyedotan di peta.

- Field `latitude` dan `longitude` sudah ada di model `House` dan `ServiceEvidence`
- Tampilkan peta dengan marker per rumah terdaftar
- Filter berdasarkan RT/RW di peta
- **Library:** Leaflet.js (gratis, open source)

---

### F-04: Dashboard Analytics

**Tujuan:** Grafik dan statistik untuk monitoring manajemen.

| Metrik | Visualisasi |
|---|---|
| Pembayaran per bulan | Bar chart |
| Status WO (pie chart) | Pie chart |
| Rumah per RT/RW | Bar chart |
| Tren keterlambatan bayar | Line chart |

**Library:** Chart.js (sudah umum dipakai dengan Django template)

---

### F-05: Multi-Kelurahan

**Tujuan:** Ekspansi dari 1 kelurahan pilot (Panji) ke seluruh Kecamatan Tenggarong.

- Tambah model `Kelurahan` / `Wilayah`
- Filter data per kelurahan di semua view
- Petugas bisa di-assign ke kelurahan tertentu
- Laporan per kelurahan

---

### F-06: Keamanan Production

**Tujuan:** Hardening sebelum go-live.

```python
# settings_production.py (contoh)
import os
SECRET_KEY = os.environ['DJANGO_SECRET_KEY']
DEBUG = False
ALLOWED_HOSTS = ['pkl.milannn.my.id']
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ['DB_NAME'],
        ...
    }
}
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
```

**Library tambahan:** `python-decouple` atau `django-environ`, `django-axes` (brute-force protection)

---

### F-07: Mobile PWA (Progressive Web App)

**Tujuan:** Petugas bisa akses di HP tanpa instal app native.

- Tambahkan `manifest.json` dan Service Worker
- Optimasi UI untuk layar kecil (sudah sebagian Bootstrap 5)
- Offline mode untuk melihat detail WO saat di lapangan tanpa internet
- **Tidak butuh ganti stack** — bisa ditambahkan di atas Django existing

---

*Dokumen ini dibuat berdasarkan investigasi langsung codebase SENJA PSU Kukar — branch `main`, commit `2ca5968`, tanggal 2026-09-05.*

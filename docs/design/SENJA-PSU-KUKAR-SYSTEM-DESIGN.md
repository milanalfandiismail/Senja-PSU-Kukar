# SENJA PSU KUKAR — Dokumen Perancangan Sistem

> Dokumen ini merupakan perancangan sistem dari aplikasi **SENJA PSU Kukar** yang sudah dibangun.
> Berdasarkan codebase aktual (branch `main`), bukan asumsi atau rancangan fiktif.

**Versi:** 1.0.0 | **Tanggal:** 2026-09-05 | **Status:** Final

---

## Daftar Isi

1. [Gambaran Sistem](#1-gambaran-sistem)
2. [Arsitektur Sistem](#2-arsitektur-sistem)
3. [Modul & Dependensi](#3-modul--dependensi)
4. [ERD — Entity Relationship Diagram](#4-erd--entity-relationship-diagram)
5. [Role & Hak Akses (RBAC)](#5-role--hak-akses-rbac)
6. [State Diagram — Status Alur Kerja](#6-state-diagram--status-alur-kerja)
7. [Alur Proses Bisnis Utama](#7-alur-proses-bisnis-utama)
8. [Struktur URL (API Web)](#8-struktur-url-api-web)
9. [Desain Database (Data Dictionary)](#9-desain-database-data-dictionary)
10. [Business Rules](#10-business-rules)
11. [Keamanan Sistem](#11-keamanan-sistem)
12. [Deployment](#12-deployment)

---

## 1. Gambaran Sistem

**SENJA PSU Kukar** adalah aplikasi web berbasis Django untuk mendigitalisasi layanan penyedotan tinja terjadwal di Dinas PKP Kabupaten Kutai Kartanegara.

| Aspek | Detail |
|---|---|
| **Nama Resmi** | Sistem Informasi Layanan Penyedotan Septic Tank — PSU Kukar |
| **Stack** | Python 3.12 / Django 4.2, SQLite3, Bootstrap 5, WhiteNoise |
| **Lokasi Pilot** | Kelurahan Panji, Kecamatan Tenggarong, Kabupaten Kutai Kartanegara |
| **Pengguna** | Admin (Dinas PKP), Petugas Lapangan, Warga/Masyarakat |
| **Akses** | Web browser (desktop & mobile) |

### Fitur Utama yang Sudah Berjalan

- ✅ Login & RBAC (Admin / Petugas / Warga)
- ✅ Pendaftaran & verifikasi data rumah + septic tank
- ✅ Manajemen paket layanan & periode cicilan 36 bulan
- ✅ Invoice bulanan auto-generate
- ✅ Pembayaran mandiri warga + upload bukti
- ✅ Penjadwalan penyedotan (ServiceSchedule)
- ✅ Work Order + penugasan petugas lapangan
- ✅ Upload bukti lapangan (3 foto + tanda tangan + GPS)
- ✅ Verifikasi/penolakan pekerjaan oleh Admin
- ✅ Audit Log semua aksi sensitif
- ✅ Dashboard per role (Admin / Petugas / Warga)

---

## 2. Arsitektur Sistem

Sistem menggunakan arsitektur **Monolith Django MVT** (Model–View–Template).

```mermaid
graph TD
    Browser["🌐 Browser\n(Warga / Petugas / Admin)"]

    subgraph Django["Django Application"]
        Templates["Presentation Layer\nTemplates HTML + Static CSS/JS"]
        Views["Application Layer\nViews (FBV + CBV)"]
        Models["Domain Layer\nModels (ORM)"]
    end

    subgraph Storage["Infrastructure"]
        DB[("SQLite / PostgreSQL\nDatabase")]
        Media["📁 Media Storage\n/media/\n(foto, bukti, TTD)"]
        Static["📦 Static Files\nWhiteNoise"]
    end

    Browser -->|HTTP Request| Templates
    Templates --> Views
    Views --> Models
    Models --> DB
    Views --> Media
    Templates --> Static
```

---

## 3. Modul & Dependensi

Sistem terdiri dari 6 Django app dengan ketergantungan sebagai berikut:

```mermaid
graph LR
    core["core\n(User, House, SepticTank, AuditLog)"]
    billing["billing\n(ServicePlan, ServicePeriod, Invoice, Payment)"]
    employees["employees\n(Employee)"]
    scheduling["scheduling\n(ServiceSchedule, WorkOrder, ServiceEvidence)"]
    dashboard["dashboard\n(views per role)"]
    notifications["notifications\n(stub)"]

    billing --> core
    employees --> core
    scheduling --> billing
    scheduling --> employees
    dashboard --> core
    dashboard --> billing
    dashboard --> scheduling
```

---

## 4. ERD — Entity Relationship Diagram

### Conceptual ERD

```mermaid
erDiagram
    USER ||--o| HOUSE : "memiliki (OneToOne)"
    USER ||--o| EMPLOYEE : "adalah (OneToOne)"
    HOUSE ||--o| SEPTICTANK : "memiliki (OneToOne)"
    SEPTICTANK ||--o{ SERVICEPERIOD : "dilayani (1:N)"
    SERVICEPLAN ||--o{ SERVICEPERIOD : "menerapkan (1:N)"
    SERVICEPERIOD ||--o{ INVOICE : "menghasilkan 36x (1:N)"
    INVOICE ||--o{ PAYMENT : "dibayar (1:N)"
    SERVICEPERIOD ||--o| SERVICESCHEDULE : "memiliki jadwal (1:1)"
    SERVICESCHEDULE ||--o| WORKORDER : "memiliki WO (1:1)"
    EMPLOYEE ||--o{ WORKORDER : "ditugaskan (1:N)"
    WORKORDER ||--o| SERVICEEVIDENCE : "bukti lapangan (1:1)"
    USER ||--o{ AUDITLOG : "rekam jejak (1:N)"
```

### Penjelasan Relasi Kunci

| Relasi | Tipe | Keterangan |
|---|---|---|
| User → House | OneToOne | Satu akun warga → satu data rumah |
| User → Employee | OneToOne | Satu akun petugas → satu data petugas |
| House → SepticTank | OneToOne CASCADE | Setiap rumah punya satu septic tank |
| SepticTank → ServicePeriod | ForeignKey PROTECT | Satu ST bisa punya banyak periode layanan |
| ServicePeriod → ServiceSchedule | OneToOne CASCADE | Satu periode = satu jadwal penyedotan |
| ServiceSchedule → WorkOrder | OneToOne CASCADE | Satu jadwal = satu work order |
| WorkOrder → ServiceEvidence | OneToOne CASCADE | Satu WO = satu set bukti lapangan |

---

## 5. Role & Hak Akses (RBAC)

Sistem memiliki 4 role yang didefinisikan di `core.User.role`:

```mermaid
graph LR
    subgraph Roles["Role System"]
        ADMIN["👑 ADMIN\nFull Access"]
        EMPLOYEE["🔧 EMPLOYEE\nWO + Laporan"]
        CUSTOMER["🏠 CUSTOMER\nRumah + Bayar"]
        COORDINATOR["📋 COORDINATOR\n(Belum Full)"]
    end
```

### Matriks Akses

| Fitur | Warga | Petugas | Admin |
|---|:---:|:---:|:---:|
| Login / Logout | ✓ | ✓ | ✓ |
| Tambah rumah sendiri | ✓ | — | ✓ |
| Lihat rumah sendiri | ✓ | — | ✓ (semua) |
| Verifikasi / Tolak rumah | — | — | ✓ |
| Tambah SepticTank | — | — | ✓ |
| Kelola paket layanan | — | — | ✓ |
| Lihat invoice sendiri | ✓ | — | ✓ (semua) |
| Pembayaran mandiri | ✓ | — | — |
| Bayar via Admin | — | — | ✓ |
| Verifikasi pembayaran | — | — | ✓ |
| Lihat jadwal (7 hari) | ✓ | ✓ | ✓ |
| Buat jadwal & Work Order | — | — | ✓ |
| Lihat & mulai Work Order | — | ✓ | ✓ |
| Upload bukti lapangan | — | ✓ | — |
| Submit pekerjaan | — | ✓ | — |
| Verifikasi / Tolak WO | — | — | ✓ |
| Kelola petugas | — | — | ✓ |
| Audit Log | — | — | ✓ |

---

## 6. State Diagram — Status Alur Kerja

### 6.1 Status Verifikasi Rumah (`House.verification_status`)

```mermaid
stateDiagram-v2
    [*] --> PENDING : Warga daftar rumah mandiri

    PENDING --> VERIFIED : Admin verifikasi
    PENDING --> REJECTED : Admin tolak

    REJECTED --> PENDING : Warga edit ulang data

    VERIFIED --> [*]
```

### 6.2 Status Work Order (`WorkOrder.status`)

```mermaid
stateDiagram-v2
    [*] --> ASSIGNED : Admin buat WO + tugaskan petugas

    ASSIGNED --> IN_PROGRESS : Petugas klik "Mulai"\n[wo.employee diperbarui ke petugas aktif]

    IN_PROGRESS --> SUBMITTED : Petugas upload bukti + submit\n[ServiceEvidence dibuat]

    SUBMITTED --> VERIFIED : Admin verifikasi
    SUBMITTED --> REJECTED : Admin tolak + alasan

    REJECTED --> IN_PROGRESS : Petugas resubmit\n[ServiceEvidence lama dihapus]

    VERIFIED --> [*] : Cascade update:\nServiceSchedule = COMPLETED\nServicePeriod = COMPLETED\nSepticTank.last_service_date = today
```

### 6.3 Status Pembayaran (`Payment.status`)

```mermaid
stateDiagram-v2
    [*] --> PENDING : Warga/Admin submit pembayaran

    PENDING --> VERIFIED : Admin verifikasi\n[Invoice.status = PAID\nServicePeriod.paid_amount += amount]
    PENDING --> REJECTED : Admin tolak

    VERIFIED --> [*]
```

### 6.4 Status Layanan (`ServicePeriod.service_status`)

```mermaid
stateDiagram-v2
    [*] --> UPCOMING : ServicePeriod dibuat

    UPCOMING --> DUE_SOON : Sisa ≤ 90 hari
    DUE_SOON --> DUE : Sisa ≤ 30 hari
    DUE --> OVERDUE : Lewat jatuh tempo

    DUE --> SCHEDULED : Jadwal dibuat (ServiceSchedule)
    DUE_SOON --> SCHEDULED : Jadwal dibuat lebih awal
    OVERDUE --> SCHEDULED : Jadwal dibuat terlambat

    SCHEDULED --> COMPLETED : WO Verified oleh Admin

    COMPLETED --> [*]
```

---

## 7. Alur Proses Bisnis Utama

### BP-01: Registrasi Rumah oleh Warga

```mermaid
sequenceDiagram
    actor Warga
    participant Sistem
    actor Admin

    Warga->>Sistem: Buka /rumah/tambah/
    Warga->>Sistem: Isi form + submit
    Sistem->>Sistem: House dibuat (status=PENDING)
    Sistem-->>Warga: Notif "Menunggu Verifikasi"

    Admin->>Sistem: Lihat daftar rumah PENDING
    alt Disetujui
        Admin->>Sistem: Klik Verifikasi
        Sistem->>Sistem: verification_status = VERIFIED
    else Ditolak
        Admin->>Sistem: Klik Tolak + isi alasan
        Sistem->>Sistem: verification_status = REJECTED
    end
```

### BP-02: Pembayaran Mandiri Warga

```mermaid
sequenceDiagram
    actor Warga
    participant Sistem
    actor Admin

    Warga->>Sistem: Buka /pembayaran/mandiri/
    Warga->>Sistem: Pilih invoice + isi jumlah + upload bukti
    Sistem->>Sistem: Payment dibuat (status=PENDING)

    Admin->>Sistem: Lihat daftar payment PENDING
    alt Bukti valid
        Admin->>Sistem: Verifikasi
        Sistem->>Sistem: Payment=VERIFIED, Invoice=PAID\npaid_amount += amount
    else Bukti tidak valid
        Admin->>Sistem: Tolak + alasan
        Sistem->>Sistem: Payment=REJECTED
    end
```

### BP-03: Lifecycle Work Order Penyedotan

```mermaid
sequenceDiagram
    actor Admin
    actor Petugas
    participant Sistem

    Admin->>Sistem: Buat ServiceSchedule (tanggal jadwal)
    Admin->>Sistem: Buat WorkOrder → pilih petugas
    Sistem->>Sistem: WO.status = ASSIGNED

    Petugas->>Sistem: Login → lihat daftar WO
    Petugas->>Sistem: Klik "Mulai Pengerjaan"
    Sistem->>Sistem: WO.status = IN_PROGRESS\nstart_time = now()\nwo.employee = petugas aktif

    Petugas->>Sistem: Upload 3 foto + tanda tangan + isi volume/kondisi
    Petugas->>Sistem: Klik Submit
    Sistem->>Sistem: ServiceEvidence dibuat\nWO.status = SUBMITTED

    Admin->>Sistem: Review bukti lapangan
    alt Pekerjaan Valid
        Admin->>Sistem: Verifikasi
        Sistem->>Sistem: WO=VERIFIED\nSchedule=COMPLETED\nPeriod=COMPLETED\nSepticTank.last_service_date=today
    else Perlu Perbaikan
        Admin->>Sistem: Tolak + alasan
        Petugas->>Sistem: Edit & resubmit
    end
```

---

## 8. Struktur URL (API Web)

### Autentikasi

| URL | Method | View | Role |
|---|---|---|---|
| `/auth/login/` | GET/POST | `login_view` | Semua |
| `/auth/logout/` | GET | `logout_view` | Login |

### Data Rumah & Septic Tank

| URL | Method | Role | Keterangan |
|---|---|---|---|
| `/rumah/` | GET | Admin | Semua rumah |
| `/rumah/tambah/` | GET/POST | Warga, Admin | Daftar rumah |
| `/rumah/<uuid>/` | GET | Warga (own), Admin | Detail |
| `/rumah/<uuid>/edit/` | GET/POST | Warga (own), Admin | Edit |
| `/rumah/<uuid>/verifikasi/` | POST | Admin | Verifikasi |
| `/rumah/<uuid>/tolak/` | POST | Admin | Tolak |
| `/rumah/<uuid>/septic-tank/tambah/` | GET/POST | Admin | Tambah ST |
| `/septic-tank/<uuid>/edit/` | GET/POST | Admin | Edit ST |

### Billing

| URL | Method | Role | Keterangan |
|---|---|---|---|
| `/paket/` | GET | Admin | Daftar paket |
| `/paket/tambah/` | GET/POST | Admin | Tambah paket |
| `/periode/` | GET | Admin | Daftar periode |
| `/periode/buat/` | GET/POST | Admin | Buat periode + 36 invoice |
| `/invoice/` | GET | Admin | Semua invoice |
| `/invoice/<uuid>/` | GET | Admin, Warga | Detail invoice |
| `/pembayaran/` | GET | Admin | Semua pembayaran |
| `/pembayaran/mandiri/` | GET/POST | Warga | Bayar mandiri |
| `/pembayaran/<uuid>/verifikasi/` | POST | Admin | Verifikasi bayar |
| `/pembayaran/<uuid>/tolak/` | POST | Admin | Tolak bayar |

### Penjadwalan & Work Order

| URL | Method | Role | Keterangan |
|---|---|---|---|
| `/jadwal/` | GET | Semua | Jadwal 7 hari ke depan |
| `/jadwal/buat/` | GET/POST | Admin | Buat jadwal |
| `/jadwal/<uuid>/` | GET | Admin | Detail jadwal |
| `/work-order/` | GET | Petugas, Admin | Daftar WO |
| `/jadwal/<uuid>/work-order/buat/` | GET/POST | Admin | Buat WO |
| `/work-order/<uuid>/` | GET | Petugas, Admin | Detail WO + form laporan |
| `/work-order/<uuid>/start/` | POST | Petugas | Mulai kerja |
| `/work-order/<uuid>/verify/` | POST | Admin | Verifikasi WO |
| `/work-order/<uuid>/reject/` | POST | Admin | Tolak WO |
| `/work-order/<uuid>/bukti/` | POST | Petugas | Upload bukti |

### Lainnya

| URL | Role | Keterangan |
|---|---|---|
| `/petugas/` | Admin | Daftar petugas |
| `/petugas/tambah/` | Admin | Tambah petugas |
| `/audit-log/` | Admin | Log aktivitas |
| `/dashboard/` | Semua | Redirect sesuai role |

---

## 9. Desain Database (Data Dictionary)

### Ringkasan Tabel

| Tabel | App | Jumlah Field Utama |
|---|---|---|
| `core_user` | core | id, username, role, is_active |
| `core_house` | core | id, user, head_of_family, nik, address, rt/rw, verification_status |
| `core_septictank` | core | id, house, capacity_m3, tank_type, condition, last_service_date |
| `core_auditlog` | core | id, user, action, object_type, object_id, ip_address |
| `billing_serviceplan` | billing | id, plan_code, plan_name, total_amount, payment_period |
| `billing_serviceperiod` | billing | id, septic_tank, service_plan, start/end_date, payment_status, service_status |
| `billing_invoice` | billing | id, service_period, invoice_number, amount, due_date, status |
| `billing_payment` | billing | id, invoice, amount, payment_method, proof_image, status |
| `employees_employee` | employees | id, user, name, employee_code, employee_role, status |
| `scheduling_serviceschedule` | scheduling | id, service_period, scheduled_date, status |
| `scheduling_workorder` | scheduling | id, schedule, employee, wo_number, status, volume_m3 |
| `scheduling_serviceevidence` | scheduling | id, work_order, photo_before/during/after, signature, latitude, longitude |

### Enum / Status Values

| Model.Field | Nilai |
|---|---|
| `User.role` | ADMIN, CUSTOMER, EMPLOYEE, COORDINATOR |
| `House.verification_status` | PENDING, VERIFIED, REJECTED |
| `SepticTank.condition` | GOOD, FAIR, POOR, REPAIR_NEEDED, DAMAGED, INACCESSIBLE |
| `SepticTank.tank_type` | CONVENTIONAL, BIOFILTER, OTHER |
| `ServicePeriod.payment_status` | UNPAID, PARTIAL, PAID, OVERDUE |
| `ServicePeriod.service_status` | UPCOMING, DUE_SOON, DUE, SCHEDULED, COMPLETED, OVERDUE |
| `Invoice.status` | UNPAID, PAID, OVERDUE |
| `Payment.status` | PENDING, VERIFIED, REJECTED |
| `Payment.payment_method` | CASH, TRANSFER, QRIS, OTHER |
| `Employee.employee_role` | FIELD, COORDINATOR, DRIVER |
| `ServiceSchedule.status` | PENDING, SCHEDULED, RESCHEDULED, COMPLETED, CANCELLED |
| `WorkOrder.status` | ASSIGNED, IN_PROGRESS, SUBMITTED, VERIFIED, REJECTED, CANCELLED |

---

## 10. Business Rules

| ID | Aturan | Berlaku Pada |
|---|---|---|
| BR-01 | Rumah baru yang didaftar warga wajib diverifikasi Admin sebelum bisa digunakan | Pendaftaran rumah |
| BR-02 | Upload bukti bayar tidak otomatis memvalidasi pembayaran — harus verifikasi Admin | Pembayaran |
| BR-03 | Verifikasi bayar otomatis update `Invoice.status=PAID` dan tambah `ServicePeriod.paid_amount` | Verifikasi bayar |
| BR-04 | Saat petugas mulai/submit WO, `wo.employee` diperbarui ke petugas yang aktif mengerjakan | Start/Submit WO |
| BR-05 | Hanya Admin yang dapat verifikasi/tolak WO | Verifikasi WO |
| BR-06 | Jika warga edit rumah yang sudah VERIFIED/REJECTED, status direset ke PENDING | Edit rumah |
| BR-07 | Invoice (36x) di-generate otomatis saat ServicePeriod dibuat | Buat ServicePeriod |
| BR-08 | WO hanya bisa dibuat jika ServiceSchedule sudah ada | Buat WO |
| BR-09 | Setelah WO VERIFIED: cascade update ServiceSchedule, ServicePeriod, SepticTank | Verifikasi WO |
| BR-10 | Warga hanya bisa akses data rumah miliknya sendiri (IDOR protection) | Semua akses house |
| BR-11 | File upload maksimal 5MB, ekstensi: `.jpg`, `.jpeg`, `.png`, `.webp` | Upload bukti |
| BR-12 | Petugas WO REJECTED bisa resubmit — ServiceEvidence lama dihapus dulu | Resubmit WO |

---

## 11. Keamanan Sistem

### Langkah yang Sudah Diterapkan

| Aspek | Implementasi |
|---|---|
| Autentikasi | Django session-based, PBKDF2 password hash |
| CSRF | `CsrfViewMiddleware` aktif, `{% csrf_token %}` di semua form |
| IDOR | Warga queryset di-filter `House.objects.filter(user=request.user)` |
| Role Check | Explicit check `request.user.role` di setiap view sensitif |
| File Upload | Validasi ekstensi + ukuran di `evidence_create` dan `user_payment_create` |
| Audit Trail | `log_audit()` di setiap aksi sensitif |
| SQL Injection | Aman — Django ORM parameterized queries |
| XSS | Aman — Django template auto-escape |

### Yang Perlu Diperbaiki Sebelum Production

| # | Masalah | Solusi |
|---|---|---|
| 1 | `SECRET_KEY` hardcoded di `settings.py` | Pindah ke `.env` + `python-decouple` |
| 2 | `DEBUG = True` | Set `False` via env var |
| 3 | `ALLOWED_HOSTS = ['*']` | Batasi ke domain spesifik |
| 4 | SQLite tidak cocok concurrent write | Migrasi ke PostgreSQL |
| 5 | Media files tidak dilindungi auth | Nginx + X-Accel-Redirect |

---

## 12. Deployment

### Environment Saat Ini (Development/PKL)

```mermaid
graph LR
    Browser["🌐 Browser\nWarga / Admin / Petugas"]
    Tunnel["🔗 Cloudflare Tunnel\npkl.milannn.my.id"]
    Django["⚙️ Django\n127.0.0.1:8000"]
    DB[("📂 SQLite\ndb.sqlite3")]
    Media["📁 /media/"]

    Browser -->|HTTPS| Tunnel
    Tunnel --> Django
    Django --> DB
    Django --> Media
```

### Perintah Dasar

```bash
# Setup awal
git clone https://github.com/milanalfandiismail/Senja-PSU-Kukar.git
cd Senja-PSU-Kukar
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# Siapkan database
python manage.py migrate
python manage.py seed_data   # isi data contoh

# Jalankan
python manage.py runserver
```

### Dependencies (`requirements.txt`)

```
Django
Pillow
whitenoise
crispy-bootstrap5
django-crispy-forms
python-dateutil
```

### Roadmap Produksi

| Phase | Status | Keterangan |
|---|---|---|
| Core + RBAC | ✅ Selesai | User, House, SepticTank, Auth |
| Billing | ✅ Selesai | ServicePlan, ServicePeriod, Invoice, Payment |
| Scheduling + WO | ✅ Selesai | ServiceSchedule, WorkOrder, ServiceEvidence |
| Dashboard | ✅ Selesai | Dashboard Admin/Petugas/Warga |
| Security Hardening | 🔄 Sebagian | Secret Key, rate limit, HTTPS |
| Production Deploy | 📋 Planned | PostgreSQL, Nginx, CI/CD |
| Notifikasi | 📋 Future | WhatsApp API / push notif |
| Export Laporan | 📋 Future | Excel / PDF |

---

*Dokumen dibuat berdasarkan investigasi langsung codebase SENJA PSU Kukar — branch `main`, 2026-09-05.*

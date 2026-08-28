# 🚽 Senja PSU Kukar — Sistem Informasi Pembayaran & Penjadwalan Sedot Tinja

> **Dinas Perumahan dan Kawasan Permukiman (Disperkim) Kabupaten Kutai Kartanegara**  
> Solusi digital terintegrasi untuk Layanan Lumpur Tinja Terjadwal (LLTT), pengelolaan retribusi cicilan bulanan, penjadwalan berkala (siklus 3 tahun), penerbitan *Work Order*, dan validasi bukti layanan berbasis GPS & foto.

---

## 📋 Daftar Isi
1. [Tentang Aplikasi](#-tentang-aplikasi)
2. [Fitur Utama](#-fitur-utama)
3. [Arsitektur & Struktur Proyek](#-arsitektur--struktur-proyek)
4. [Skema Basis Data & Model](#-skema-basis-data--model)
5. [Alur Kerja Sistem (Workflow)](#-alur-kerja-sistem-workflow)
6. [Panduan Instalasi & Menjalankan](#-panduan-instalasi--menjalankan)
7. [Akun Default & Data Awal](#-akun-default--data-awal)
8. [Panduan Penggunaan per Modul](#-panduan-penggunaan-per-modul)
9. [Teknologi yang Digunakan](#-teknologi-yang-digunakan)

---

## 🌟 Tentang Aplikasi

**Senja PSU Kukar** dirancang untuk mendigitalisasi dan menertibkan tata kelola sanitasi air limbah domestik di Kabupaten Kutai Kartanegara melalui mekanisme **Layanan Lumpur Tinja Terjadwal (LLTT)**. 

### Masalah yang Diselesaikan:
- **Biaya Sedot Tinja yang Dirasa Berat Jika Sekaligus**: Sistem menyediakan skema cicilan retribusi bulanan yang terjangkau (misal Rp10.000/bulan selama 36 bulan untuk total biaya Rp360.000).
- **Septic Tank Jarang Disedot Berkala**: Sistem secara otomatis melacak masa 3 tahunan dan memberikan *early warning* jadwal penyedotan yang jatuh tempo.
- **Monitoring Petugas Lapangan yang Sulit**: Dilengkapi dengan Surat Perintah Kerja (*Work Order*) serta pencatatan bukti layanan digital (*geotagging* GPS, foto sebelum & sesudah, serta tanda tangan digital pelanggan).

---

## 🚀 Fitur Utama

### 1. 📊 Dashboard Operasional & Real-time KPI
- Ringkasan total masyarakat terdaftar, unit rumah, septic tank, dan siklus layanan aktif.
- Rasio penagihan retribusi bulan berjalan (Lunas vs Belum Lunas).
- Peringatan dini (*Early Warning System*) untuk septic tank yang mendekati batas waktu penyedotan (180 hari / 6 bulan ke depan).
- Daftar tagihan jatuh tempo (*overdue invoices*).
- Monitoring Work Order terbaru dan jadwal 7 hari ke depan.

### 2. 👥 Manajemen Wilayah, Masyarakat, & Aset Fisik (`core`)
- **Wilayah Administratif**: Pendataan Kelurahan, RT, dan RW.
- **Data Masyarakat / Pelanggan**: NIK, nama lengkap, kontak WhatsApp/telepon, email, dan akun pengguna.
- **Data Rumah & Titik Lokasi**: Alamat lengkap, nomor rumah, serta koordinat peta (*latitude/longitude*).
- **Data Septic Tank**: Kapasitas ($m^3$), tipe tangki (Konvensional, Biofilter, dll), kondisi fisik, dan riwayat penyedotan terakhir.

### 3. 💳 Pengelolaan Retribusi & Billing (`billing`)
- **Paket Layanan (`ServicePlan`)**: Pengaturan tarif total (misal Rp360.000), durasi cicilan (misal 36 bulan), dan interval layanan (misal 3 tahun).
- **Periode Layanan (`ServicePeriod`)**: Siklus layanan per rumah yang mengikat paket tarif, tanggal mulai, tanggal jatuh tempo sedot, serta kalkulasi sisa saldo.
- **Generator Invoice Otomatis**: Sekali periode dibuat, sistem otomatis menerbitkan 36 invoice bulanan berurutan lengkap dengan tanggal jatuh tempo setiap tanggal 10.
- **Pencatatan Pembayaran (`Payment`)**: Dukungan multi-metode (Tunai, Transfer Bank, QRIS), validasi nominal, serta pembaruan status periode secara *real-time*.

### 4. 📅 Penjadwalan & Perintah Kerja Lapangan (`scheduling`)
- **Jadwal Penyedotan (`ServiceSchedule`)**: Pembuatan jadwal tanggal & jam berdasarkan periode layanan yang jatuh tempo.
- **Work Order Petugas (`WorkOrder`)**: Penugasan tugas ke Petugas Lapangan / Driver dengan nomor WO unik (`WO-YYYYMM-XXXX`).
- **Bukti Layanan Digital (`ServiceEvidence`)**:
  - Foto Sebelum (*Before*) dan Foto Sesudah (*After*).
  - Tanda tangan digital pelanggan/pemilik rumah.
  - Koordinat GPS saat pelaksanaan.
  - Pencatatan volume lumpur tinja yang disedot ($m^3$).

### 5. 👷 Manajemen Petugas (`employees`)
- Master data petugas lapangan (*Field Employee*), supir armada (*Driver*), dan koordinator wilayah.

### 6. 🔔 Log Pengingat & Notifikasi (`notifications`)
- Pencatatan log pesan pengingat tagihan bulanan (H-7, H-1, Jatuh Tempo) dan pengingat jadwal penyedotan (6 bulan, 3 bulan, 1 bulan sebelum).

---

## 🏗 Arsitektur & Struktur Proyek

```
Senja PSU Kukar/
├── billing/                   # Aplikasi Pengelolaan Paket, Invoice, dan Pembayaran
│   ├── models.py              # ServicePlan, ServicePeriod, Invoice, Payment
│   ├── services.py            # Business logic pembuatan invoice & proses bayar
│   ├── views.py               # View paket, periode, invoice, dan pembayaran
│   └── urls.py
├── core/                      # Aplikasi Inti (Pengguna, Wilayah, Rumah, Septic Tank)
│   ├── management/commands/   # Command: seed_data.py untuk populasi data awal
│   ├── models.py              # User, Area, Customer, House, SepticTank
│   ├── views.py               # View CRUD master data
│   └── urls.py
├── dashboard/                 # Aplikasi Halaman Utama & Analitik KPI
│   ├── views.py               # Agregasi data statistik & warning sistem
│   └── urls.py
├── employees/                 # Aplikasi Manajemen Petugas & Driver
│   ├── models.py              # Employee
│   ├── views.py
│   └── urls.py
├── notifications/             # Aplikasi Log Notifikasi & Reminder
│   └── models.py              # ReminderLog
├── scheduling/                # Aplikasi Penjadwalan, Work Order, & Bukti Layanan
│   ├── models.py              # ServiceSchedule, WorkOrder, ServiceEvidence
│   ├── views.py               # Alur penugasan & unggah bukti
│   └── urls.py
├── senja_psu_kukar/           # Konfigurasi Utama Django (Settings & Root URL)
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── static/                    # Aset Statis (CSS kustom, JS, Ikon)
│   └── css/main.css           # Desain antarmuka modern responsif
├── templates/                 # Template HTML (Bootstrap Icons, Crispy Forms)
│   ├── auth/                  # Halaman Login
│   ├── base.html              # Template induk navigasi & tata letak
│   ├── billing/               # Tampilan modul keuangan
│   ├── core/                  # Tampilan modul master data
│   ├── dashboard/             # Tampilan modul dashboard
│   ├── employees/             # Tampilan modul petugas
│   └── scheduling/            # Tampilan modul jadwal & work order
├── db.sqlite3                 # Basis data SQLite lokal
├── manage.py                  # Skrip CLI manajemen Django
└── requirements.txt           # Daftar dependensi Python
```

---

## 🗄 Skema Basis Data & Model

```mermaid
erDiagram
    User ||--o| Customer : "memiliki akun"
    User ||--o| Employee : "memiliki akun"
    Area ||--o{ House : "mencakup"
    Customer ||--o{ House : "memiliki"
    House ||--|| SepticTank : "memiliki tangki"
    
    ServicePlan ||--o{ ServicePeriod : "berdasarkan"
    SepticTank ||--o{ ServicePeriod : "menjalani siklus"
    
    ServicePeriod ||--o{ Invoice : "memiliki tagihan 36 bln"
    Invoice ||--o{ Payment : "dibayar via"
    
    ServicePeriod ||--o| ServiceSchedule : "dijadwalkan pada"
    ServiceSchedule ||--o| WorkOrder : "diterbitkan menjadi"
    Employee ||--o{ WorkOrder : "ditugaskan pada"
    WorkOrder ||--o| ServiceEvidence : "didokumentasikan oleh"
```

---

## 🔄 Alur Kerja Sistem (Workflow)

```mermaid
sequenceDiagram
    autonumber
    actor Admin as Administrator
    actor Petugas as Petugas Lapangan
    actor Warga as Masyarakat / Pelanggan

    Note over Admin,Warga: FASE 1: Registrasi & Pendaftaran Siklus
    Admin->>Admin: Daftarkan Wilayah (RT/RW), Pelanggan, & Rumah
    Admin->>Admin: Input Data Septic Tank Rumah
    Admin->>Admin: Buat Periode Layanan (Paket 36 Bulan)
    Note right of Admin: Sistem otomatis membuat 36 Invoice bulanan (Jatuh tempo tgl 10)

    Note over Admin,Warga: FASE 2: Pembayaran Cicilan Bulanan
    Warga->>Admin: Membayar retribusi bulanan (Tunai / Transfer / QRIS)
    Admin->>Admin: Input & Verifikasi Pembayaran Invoice
    Note right of Admin: Saldo ServicePeriod diperbarui otomatis

    Note over Admin,Petugas: FASE 3: Penjadwalan & Pelaksanaan
    Admin->>Admin: Dashboard mendeteksi tangki yang DUE / DUE SOON
    Admin->>Admin: Buat Jadwal Penyedotan (ServiceSchedule)
    Admin->>Petugas: Terbitkan Work Order & Tugaskan Petugas
    Petugas->>Warga: Datang ke lokasi & lakukan penyedotan
    Petugas->>Petugas: Ambil foto Before/After, Geo GPS, & Tanda Tangan Warga
    Petugas->>Admin: Input Bukti Layanan & Volume Tinja (m3) -> Status SELESAI
```

---

## 💻 Panduan Instalasi & Menjalankan

### 1. Prasyarat Sistem
- Python **3.10** atau lebih baru
- `pip` dan `virtualenv`

### 2. Langkah Setup Proyek

1. **Buka Terminal / Command Prompt** pada direktori proyek:
   ```bash
   cd "c:\Ariandra\Senja PSU Kukar"
   ```

2. **Aktifkan Virtual Environment**:
   - Di Windows:
     ```powershell
     .\venv\Scripts\activate
     ```

3. **Install Dependensi** (jika belum terpasang):
   ```powershell
   pip install -r requirements.txt
   ```

4. **Jalankan Migrasi Database**:
   ```powershell
   python manage.py migrate
   ```

5. **Isi Data Awal / Seed Data Uji Coba**:
   ```powershell
   python manage.py seed_data
   ```

6. **Jalankan Server Lokal**:
   ```powershell
   python manage.py runserver
   ```

7. **Akses Aplikasi**:
   Buka peramban (*browser*) dan kunjungi: **[http://127.0.0.1:8000/](http://127.0.0.1:8000/)**

---

## 🔑 Akun Default & Data Awal

Setelah menjalankan perintah `python manage.py seed_data`, sistem sudah memiliki akun dan sampel data siap uji:

| Role | Username | Password | Keterangan |
|---|---|---|---|
| **Administrator** | `admin` | `admin123` | Akses penuh ke seluruh fitur dan Django Admin |

### Data Sampel yang Disiapkan:
- **Paket Layanan**: `REGULER-01` — Sedot Tinja Reguler (Rp360.000 / 36 Bulan = Rp10.000/bulan).
- **Wilayah**: Kelurahan Panji (RT 01, 02, 03).
- **Masyarakat & Rumah**: 5 Pelanggan contoh dengan simulasi masa pembayaran yang variatif (ada yang baru mulai, berjalan 6 bulan, dan berjalan 24 bulan).
- **Petugas Lapangan**: Sutrisno, Hendra Wijaya, dan Koordinator Rizky.

---

## 📖 Panduan Penggunaan per Modul

### 1. Modul Dashboard (`/dashboard/`)
- Menampilkan ringkasan data, status tagihan bulan ini, tagihan terlambat (*overdue*), dan **Septic Tank Mendekati Batas Waktu**.
- Tombol aksi cepat tersedia untuk langsung membuat jadwal dari daftar tangki yang mendekati jatuh tempo.

### 2. Modul Masyarakat & Rumah (`/masyarakat/`, `/rumah/`, `/wilayah/`)
- Tambah data pelanggan dengan NIK 16 digit.
- Tambah data rumah dan pilih titik wilayah RT/RW.
- Tambah spesifikasi **Septic Tank** pada halaman detail rumah.

### 3. Modul Pembayaran & Retribusi (`/periode/`, `/invoice/`, `/pembayaran/`)
- **Buat Periode Baru**: Pilih Septic Tank dan Paket Layanan. Sistem akan menghitung otomatis tanggal selesai 36 bulan ke depan dan membuat 36 invoice.
- **Detail Periode**: Menampilkan progress bar pembayaran, rekap total bayar, sisa tagihan, serta tabel 36 invoice.
- **Bayar Invoice**: Klik tombol "Bayar" pada invoice yang bersangkutan, masukkan metode bayar dan nomor referensi.

### 4. Modul Penjadwalan & Work Order (`/jadwal/`, `/work-order/`)
- **Buat Jadwal**: Masukkan tanggal dan waktu rencana penyedotan.
- **Terbitkan Work Order**: Dari jadwal yang ada, klik "Buat Work Order" dan pilih petugas lapangan yang bertugas.
- **Update Status & Bukti Layanan**:
  - Petugas/Admin dapat mengubah status (*Assigned* $\to$ *In Progress* $\to$ *Completed*).
  - Unggah foto sebelum, sesudah, tanda tangan digital, serta koordinat latitude/longitude.

---

## 🛠 Teknologi yang Digunakan

- **Backend**: [Python 3](https://www.python.org/) & [Django 4.2 LTS](https://www.djangoproject.com/)
- **Frontend**: HTML5, Vanilla CSS3 Modern (Custom Design System dengan variabel warna HSL, glassmorphism, dan badge dinamis), Bootstrap Icons, Google Fonts (Inter)
- **Form Styling**: `django-crispy-forms` & `crispy-bootstrap5`
- **Database**: SQLite (dapat dialihkan ke PostgreSQL/MySQL untuk tahap *production*)
- **Static & Media Handling**: WhiteNoise & Django Media File Storage (Pillow)

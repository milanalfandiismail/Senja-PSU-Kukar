# PERANCANGAN SISTEM APLIKASI
## Sistem Informasi Pembayaran dan Penjadwalan Sedot Tinja
### Pilot Project 1 Kelurahan — Dinas Perumahan dan Kawasan Permukiman Kabupaten Kutai Kartanegara

---

# 1. PENDAHULUAN

## 1.1 Latar Belakang

Layanan penyedotan tinja merupakan salah satu upaya untuk menjaga sanitasi dan lingkungan permukiman. Penyedotan septic tank perlu dilakukan secara berkala, dengan rancangan layanan pada sistem ini menggunakan periode **3 tahun sekali**.

Permasalahan yang menjadi dasar pengembangan aplikasi adalah masyarakat terkadang lupa melakukan penyedotan septic tank karena layanan tersebut tidak dilakukan setiap bulan. Selain itu, biaya penyedotan yang harus dibayarkan sekaligus, dengan kisaran sekitar **Rp300.000–Rp400.000**, dapat menjadi beban bagi masyarakat.

Oleh karena itu, dirancang sebuah sistem informasi yang memungkinkan masyarakat melakukan **pembayaran secara berkala setiap bulan**, sementara sistem mencatat akumulasi pembayaran dan periode layanan penyedotan selama 3 tahun.

Aplikasi pada tahap awal dirancang sebagai **pilot project pada satu kelurahan**. Sistem dapat dikembangkan ke wilayah yang lebih luas setelah tahap uji coba berhasil.

# 2. TUJUAN APLIKASI

Aplikasi bertujuan untuk:

1. Mendata masyarakat dan rumah yang memiliki septic tank.
2. Mendata kondisi dan informasi septic tank.
3. Mengelola tarif layanan penyedotan tinja.
4. Memungkinkan pembayaran layanan secara berkala setiap bulan.
5. Mencatat seluruh riwayat pembayaran masyarakat.
6. Menghitung periode layanan penyedotan selama 3 tahun.
7. Memberikan pengingat kepada masyarakat sebelum jadwal penyedotan.
8. Menampilkan daftar rumah yang mendekati atau telah memasuki jadwal penyedotan.
9. Mengelola jadwal penyedotan dan petugas lapangan.
10. Menyimpan bukti bahwa penyedotan telah dilakukan.
11. Menyediakan dashboard bagi admin untuk memantau pembayaran dan layanan.
12. Menyediakan laporan berdasarkan wilayah RT/RW dan rumah.

# 3. RUANG LINGKUP PILOT PROJECT

Karena sistem pada tahap awal hanya digunakan untuk **1 kelurahan**, ruang lingkup dibatasi agar aplikasi dapat dikembangkan dan diuji secara realistis.

## 3.1 Modul Utama

| Modul | Fungsi |
|---|---|
| Manajemen Pengguna | Login dan pengelolaan akun |
| Data Masyarakat | Data pemilik/pengguna rumah |
| Data Rumah | Informasi alamat dan wilayah rumah |
| Data Septic Tank | Informasi septic tank |
| Data Tarif | Pengaturan biaya layanan |
| Periode Layanan | Pengelolaan periode 3 tahunan |
| Tagihan | Pembuatan tagihan bulanan |
| Pembayaran | Pencatatan pembayaran |
| Reminder | Pengingat pembayaran dan penyedotan |
| Jadwal Penyedotan | Pengaturan jadwal layanan |
| Petugas | Data petugas lapangan |
| Work Order | Tugas penyedotan |
| Bukti Layanan | Foto, lokasi, waktu dan hasil penyedotan |
| Dashboard | Monitoring dan laporan |

## 3.2 Fitur yang Belum Menjadi Fokus MVP

Fitur berikut dapat dikembangkan pada tahap berikutnya:

- Optimasi rute otomatis.
- Integrasi fasilitas IPLT.
- Pelacakan volume lumpur secara kompleks.
- Payment gateway penuh.
- Aplikasi mobile khusus petugas.
- Integrasi banyak kelurahan.
- Integrasi seluruh wilayah Kabupaten Kutai Kartanegara.
- Analitik lanjutan.

# 4. KONSEP BISNIS SISTEM

## 4.1 Konsep Pembayaran

Biaya layanan penyedotan dilakukan secara berkala melalui pembayaran bulanan.

Sebagai contoh simulasi:

> Tarif layanan: Rp360.000  
> Periode layanan: 36 bulan  
> Pembayaran bulanan: Rp10.000/bulan

Rumus:

```text
Pembayaran Bulanan = Total Tarif Layanan / 36 Bulan
```

Contoh lain:

| Tarif Layanan | Periode | Pembayaran/Bulan |
|---:|---:|---:|
| Rp300.000 | 36 bulan | ± Rp8.333 |
| Rp360.000 | 36 bulan | Rp10.000 |
| Rp400.000 | 36 bulan | ± Rp11.111 |

**Catatan:** angka tarif di atas merupakan simulasi rancangan sistem. Tarif resmi harus ditentukan oleh pihak yang berwenang.

# 5. KONSEP PERIODE LAYANAN

Sistem membedakan antara:

1. **Pembayaran** — dilakukan setiap bulan.
2. **Periode layanan** — berlangsung selama 3 tahun.
3. **Penyedotan** — dilakukan ketika periode layanan memasuki jadwal penyedotan.

Contoh:

```text
01 Januari 2026
      ↓
Periode layanan dimulai
      ↓
Pembayaran Januari 2026
      ↓
Pembayaran Februari 2026
      ↓
...
      ↓
Pembayaran Desember 2028
      ↓
Periode 36 bulan selesai
      ↓
Jadwal penyedotan
      ↓
Penyedotan dilakukan
      ↓
Periode layanan baru dimulai
```

# 6. AKTOR SISTEM

## 6.1 Masyarakat

Masyarakat dapat:

- Login.
- Melihat data rumah.
- Melihat data septic tank.
- Melihat tagihan.
- Melakukan pembayaran.
- Melihat riwayat pembayaran.
- Melihat status periode layanan.
- Melihat jadwal penyedotan.
- Menerima reminder.

## 6.2 Admin

Admin dapat:

- Mengelola data masyarakat.
- Mengelola data rumah.
- Mengelola septic tank.
- Mengelola tarif.
- Mengelola tagihan.
- Memverifikasi pembayaran.
- Mengelola jadwal.
- Mengelola petugas.
- Melihat laporan.

## 6.3 Koordinator/Petugas Penjadwalan

Koordinator dapat:

- Melihat daftar rumah yang jatuh tempo.
- Membuat jadwal penyedotan.
- Menugaskan petugas.
- Mengubah jadwal.
- Memantau status pekerjaan.

## 6.4 Petugas Lapangan

Petugas dapat:

- Melihat tugas penyedotan.
- Melihat data rumah.
- Melihat lokasi.
- Mengubah status pekerjaan.
- Menginput hasil penyedotan.
- Mengunggah foto bukti.
- Menginput volume hasil penyedotan.
- Menyelesaikan Work Order.

## 6.5 Sistem

Sistem secara otomatis:

- Membuat tagihan bulanan.
- Menghitung periode layanan.
- Mengidentifikasi pembayaran yang belum dilakukan.
- Mengidentifikasi rumah yang mendekati jadwal penyedotan.
- Mengirim reminder.
- Membuat daftar calon penyedotan.

# 7. ALUR UTAMA SISTEM

```text
Masyarakat didaftarkan
        ↓
Data Rumah dimasukkan
        ↓
Data Septic Tank dimasukkan
        ↓
Tarif Layanan ditentukan
        ↓
Service Period dibuat
        ↓
Tagihan bulanan dibuat
        ↓
Masyarakat melakukan pembayaran
        ↓
Sistem mencatat pembayaran
        ↓
Sistem menghitung periode 3 tahun
        ↓
Reminder dikirim
        ↓
Mendekati / memasuki jatuh tempo
        ↓
Admin/Koordinator membuat jadwal
        ↓
Petugas ditugaskan
        ↓
Petugas melakukan penyedotan
        ↓
Bukti layanan dimasukkan
        ↓
Status penyedotan COMPLETED
        ↓
Periode layanan berikutnya dibuat
```

# 8. PERANCANGAN BASIS DATA

## 8.1 Konsep ERD

ERD dirancang dengan fokus utama pada:

```text
CUSTOMER
    ↓
HOUSE
    ↓
SEPTIC_TANK
    ↓
SERVICE_PERIOD
    ├── INVOICE
    │      ↓
    │   PAYMENT
    │
    └── SERVICE_SCHEDULE
             ↓
         WORK_ORDER
             ↓
      SERVICE_EVIDENCE
```

Struktur ini membuat **SERVICE_PERIOD** menjadi penghubung antara pembayaran dan layanan penyedotan.

# 9. ENTITY RELATIONSHIP DIAGRAM

```mermaid
erDiagram

    USER ||--o| CUSTOMER : memiliki
    USER ||--o| EMPLOYEE : memiliki

    CUSTOMER ||--o{ HOUSE : memiliki
    AREA ||--o{ HOUSE : mencakup

    HOUSE ||--|| SEPTIC_TANK : memiliki

    SERVICE_PLAN ||--o{ SERVICE_PERIOD : menentukan
    SEPTIC_TANK ||--o{ SERVICE_PERIOD : memiliki

    SERVICE_PERIOD ||--o{ INVOICE : menghasilkan
    INVOICE ||--o{ PAYMENT : menerima

    SERVICE_PERIOD ||--o| SERVICE_SCHEDULE : memiliki
    SERVICE_SCHEDULE ||--o| WORK_ORDER : menghasilkan

    EMPLOYEE ||--o{ WORK_ORDER : ditugaskan

    WORK_ORDER ||--o| SERVICE_EVIDENCE : memiliki

    USER {
        uuid id PK
        string username
        string email
        string password_hash
        string role
        boolean is_active
    }

    CUSTOMER {
        uuid id PK
        uuid user_id FK
        string nik
        string name
        string phone
        string email
        string status
    }

    AREA {
        uuid id PK
        string kelurahan
        string rt
        string rw
        string status
    }

    HOUSE {
        uuid id PK
        uuid customer_id FK
        uuid area_id FK
        string house_number
        string address
        decimal latitude
        decimal longitude
        string status
    }

    SEPTIC_TANK {
        uuid id PK
        uuid house_id FK
        decimal capacity_m3
        string tank_type
        string condition
        int construction_year
        date last_service_date
    }

    SERVICE_PLAN {
        uuid id PK
        string plan_code
        string plan_name
        decimal total_amount
        int service_interval
        string service_interval_unit
        int payment_period
        string payment_frequency
        string status
    }

    SERVICE_PERIOD {
        uuid id PK
        uuid septic_tank_id FK
        uuid service_plan_id FK
        date start_date
        date end_date
        date service_due_date
        decimal total_amount
        decimal paid_amount
        decimal remaining_amount
        string payment_status
        string service_status
        string status
    }

    INVOICE {
        uuid id PK
        uuid service_period_id FK
        string invoice_number
        date period_start
        date period_end
        decimal amount
        date due_date
        string status
    }

    PAYMENT {
        uuid id PK
        uuid invoice_id FK
        decimal amount
        string payment_method
        string reference_number
        datetime paid_at
        string status
    }

    SERVICE_SCHEDULE {
        uuid id PK
        uuid service_period_id FK
        date scheduled_date
        string scheduled_time
        string status
        string notes
    }

    WORK_ORDER {
        uuid id PK
        uuid schedule_id FK
        uuid employee_id FK
        string wo_number
        datetime start_time
        datetime end_time
        string status
        decimal volume_m3
        string notes
    }

    SERVICE_EVIDENCE {
        uuid id PK
        uuid work_order_id FK
        string photo_before_url
        string photo_after_url
        string signature_url
        decimal latitude
        decimal longitude
        datetime recorded_at
        string notes
    }

    EMPLOYEE {
        uuid id PK
        uuid user_id FK
        string name
        string phone
        string employee_role
        string status
    }
```

# 10. PENJELASAN RELASI ERD

## 10.1 USER → CUSTOMER

Satu akun pengguna dapat terhubung dengan satu data masyarakat.

```text
USER 1 ─── 0..1 CUSTOMER
```

Digunakan untuk autentikasi masyarakat.

## 10.2 USER → EMPLOYEE

Akun petugas juga menggunakan tabel USER.

```text
USER 1 ─── 0..1 EMPLOYEE
```

Dengan demikian masyarakat dan petugas memiliki sistem login yang terpusat.

## 10.3 CUSTOMER → HOUSE

Satu masyarakat dapat memiliki satu atau lebih rumah.

```text
CUSTOMER 1 ─── N HOUSE
```

Relasi ini tetap dipertahankan agar sistem tidak membatasi satu masyarakat hanya memiliki satu rumah.

## 10.4 AREA → HOUSE

Satu wilayah RT/RW dapat memiliki banyak rumah.

```text
AREA 1 ─── N HOUSE
```

Pada pilot project, `AREA` dapat digunakan untuk menyimpan:

- Kelurahan
- RT
- RW

Contoh:

```text
Kelurahan X
    ├── RT 01 / RW 01
    ├── RT 02 / RW 01
    └── RT 03 / RW 02
```

Jika sistem dikembangkan ke banyak kelurahan, struktur wilayah dapat dipisahkan menjadi tabel `KELURAHAN`, `RT`, dan `RW`.

## 10.5 HOUSE → SEPTIC_TANK

Satu rumah memiliki satu septic tank dalam rancangan MVP.

```text
HOUSE 1 ─── 1 SEPTIC_TANK
```

Jika kebutuhan di lapangan memungkinkan satu rumah memiliki lebih dari satu septic tank, relasi dapat diubah menjadi:

```text
HOUSE 1 ─── N SEPTIC_TANK
```

## 10.6 SEPTIC_TANK → SERVICE_PERIOD

Satu septic tank dapat memiliki banyak periode layanan sepanjang waktu.

```text
SEPTIC_TANK 1 ─── N SERVICE_PERIOD
```

Contoh:

```text
Septic Tank Rumah Budi

Periode 1:
2026 – 2029

Periode 2:
2029 – 2032

Periode 3:
2032 – 2035
```

Dengan struktur ini, riwayat penyedotan dapat disimpan tanpa menghapus data periode sebelumnya.

## 10.7 SERVICE_PLAN → SERVICE_PERIOD

`SERVICE_PLAN` menyimpan aturan tarif layanan.

Contoh:

```text
Nama Paket:
Sedot Tinja Reguler

Total:
Rp360.000

Periode:
36 bulan

Pembayaran:
Bulanan

Nominal:
Rp10.000/bulan
```

`SERVICE_PERIOD` kemudian menggunakan aturan tersebut untuk periode layanan tertentu.

## 10.8 SERVICE_PERIOD → INVOICE

Satu periode layanan menghasilkan beberapa tagihan.

Contoh:

```text
Service Period:
Januari 2026 – Desember 2028

Invoice:
Januari 2026
Februari 2026
Maret 2026
...
Desember 2028
```

Dengan demikian:

```text
SERVICE_PERIOD 1 ─── N INVOICE
```

## 10.9 INVOICE → PAYMENT

Satu tagihan dapat memiliki satu atau lebih catatan pembayaran tergantung kebijakan pembayaran.

```text
INVOICE 1 ─── N PAYMENT
```

Jika sistem mengizinkan pembayaran sebagian, satu invoice dapat memiliki beberapa transaksi pembayaran.

Business rule pembayaran sebagian harus ditentukan oleh pihak Dinas sebelum implementasi.

## 10.10 SERVICE_PERIOD → SERVICE_SCHEDULE

Satu periode layanan memiliki satu jadwal penyedotan ketika sudah memasuki waktu layanan.

```text
SERVICE_PERIOD 1 ─── 0..1 SERVICE_SCHEDULE
```

Status jadwal dapat berupa:

```text
PENDING
SCHEDULED
RESCHEDULED
COMPLETED
CANCELLED
```

## 10.11 SERVICE_SCHEDULE → WORK_ORDER

Jadwal penyedotan menghasilkan pekerjaan untuk petugas.

```text
SERVICE_SCHEDULE 1 ─── 0..1 WORK_ORDER
```

Contoh:

```text
Jadwal:
10 Januari 2029
Rumah Budi

        ↓

Work Order:
WO-00001
Petugas: Ahmad
Status: ASSIGNED
```

## 10.12 EMPLOYEE → WORK_ORDER

Satu petugas dapat mengerjakan banyak Work Order.

```text
EMPLOYEE 1 ─── N WORK_ORDER
```

Untuk MVP, satu Work Order memiliki satu petugas utama.

## 10.13 WORK_ORDER → SERVICE_EVIDENCE

Satu pekerjaan memiliki bukti layanan.

```text
WORK_ORDER 1 ─── 0..1 SERVICE_EVIDENCE
```

Bukti dapat meliputi:

- Foto sebelum penyedotan.
- Foto sesudah penyedotan.
- Lokasi GPS.
- Waktu pelaksanaan.
- Tanda tangan.
- Volume tinja.
- Catatan petugas.

# 11. STATUS SERVICE PERIOD

`SERVICE_PERIOD` memiliki dua jenis status penting.

## Payment Status

```text
UNPAID
PARTIAL
PAID
OVERDUE
```

## Service Status

```text
UPCOMING
DUE_SOON
DUE
SCHEDULED
COMPLETED
OVERDUE
```

Dengan memisahkan kedua status tersebut, sistem dapat membedakan:

> **Pembayaran belum lunas**

dengan:

> **Penyedotan sudah jatuh tempo.**

Ini penting karena pembayaran dilakukan bulanan, sedangkan penyedotan dilakukan setiap 3 tahun.

# 12. SISTEM REMINDER

Reminder merupakan fitur utama karena salah satu masalah yang ingin diselesaikan adalah masyarakat sering lupa melakukan penyedotan.

## Reminder Pembayaran

```text
H-7 pembayaran
        ↓
H-1 pembayaran
        ↓
Jatuh tempo
        ↓
Terlambat
```

## Reminder Penyedotan

```text
6 bulan sebelum
        ↓
3 bulan sebelum
        ↓
1 bulan sebelum
        ↓
Jatuh tempo
        ↓
Terlambat
```

Media notifikasi dapat dikembangkan menggunakan:

- Notifikasi aplikasi/web.
- Email.
- WhatsApp.
- SMS.

Untuk MVP, media notifikasi dapat dimulai dari notifikasi dalam sistem.

# 13. CONTOH DATA SATU RUMAH

```text
Nama:
Budi

Kelurahan:
Kelurahan X

RT/RW:
RT 02 / RW 01

Alamat:
Jl. Contoh No. 10

Septic Tank:
ST-0001

Tarif:
Rp360.000

Periode:
01 Januari 2026 – 31 Desember 2028

Pembayaran:
Rp10.000/bulan

Total Dibayar:
Rp360.000

Status Pembayaran:
LUNAS

Jadwal Penyedotan:
Januari 2029

Status Layanan:
DUE_SOON
```

Setelah penyedotan:

```text
Status:
COMPLETED

Tanggal Penyedotan:
10 Januari 2029

Volume:
2,5 m³

Bukti:
Foto + GPS + tanda tangan

Periode Baru:
01 Januari 2029 – 31 Desember 2031
```

# 14. TABEL INTI UNTUK MVP

```text
1. USER
2. CUSTOMER
3. AREA
4. HOUSE
5. SEPTIC_TANK
6. SERVICE_PLAN
7. SERVICE_PERIOD
8. INVOICE
9. PAYMENT
10. SERVICE_SCHEDULE
11. WORK_ORDER
12. SERVICE_EVIDENCE
13. EMPLOYEE
```

Tabel berikut belum wajib pada MVP:

```text
ROUTE
SLUDGE_RECORD
TREATMENT_FACILITY
EMPLOYEE_ASSIGNMENT
ENTITLEMENT_LEDGER
VEHICLE
```

Tabel tersebut dapat ditambahkan apabila sistem sudah dikembangkan ke tahap operasional yang lebih besar.

# 15. PERBANDINGAN DENGAN ERD SEBELUMNYA

| Komponen | ERD Sebelumnya | ERD Revisi |
|---|---|---|
| Customer | Ada | Ada |
| Household | Ada | Disederhanakan menjadi House |
| Property | Ada | Disederhanakan |
| Septic Tank | Ada | Ada |
| Service Plan | Ada | Ada |
| Subscription | Ada | Fokus diganti menjadi Service Period |
| Entitlement Ledger | Ada | Ditunda |
| Invoice | Ada | Ada |
| Payment | Ada | Ada |
| Service Schedule | Ada | Ada |
| Work Order | Ada | Ada |
| Employee | Ada | Ada |
| Vehicle | Ada | Ditunda |
| Route | Ada | Ditunda |
| Service Evidence | Ada | Ada |
| Sludge Record | Ada | Ditunda |
| Treatment Facility | Ada | Ditunda |
| Area RT/RW | Belum menjadi entitas utama | Ditambahkan |

# 16. ALASAN REVISI ERD

Revisi dilakukan bukan karena rancangan sebelumnya salah, tetapi karena sistem sekarang ditujukan sebagai **pilot project satu kelurahan**.

Rancangan baru memprioritaskan:

1. Data masyarakat.
2. Data rumah.
3. Data septic tank.
4. Pembayaran bulanan.
5. Periode layanan 3 tahunan.
6. Reminder.
7. Jadwal penyedotan.
8. Petugas.
9. Bukti penyedotan.
10. Monitoring admin.

Dengan demikian, sistem lebih mudah dikembangkan, diuji dan dipresentasikan sebelum diperluas ke wilayah yang lebih besar.

# 17. REKOMENDASI TEKNOLOGI

| Komponen | Teknologi |
|---|---|
| Backend | Python + Django |
| API | Django REST Framework |
| Database Development | SQLite |
| Database Production | PostgreSQL |
| Frontend | Django Template / React |
| Authentication | Session/JWT |
| File/Bukti | Local Storage/Object Storage |
| Map | Latitude/Longitude |
| Notification | Web Notification terlebih dahulu |

SQLite masih dapat digunakan untuk **prototype/pengembangan awal**, sedangkan PostgreSQL lebih sesuai apabila sistem sudah digunakan secara nyata dan jumlah transaksi/pengguna meningkat.

# 18. ROADMAP

## Fase 1 — MVP Pilot Kelurahan

```text
Data masyarakat
Data rumah
Data septic tank
Data tarif
Service Period
Tagihan
Pembayaran
Dashboard
Reminder
```

## Fase 2 — Operasional Penyedotan

```text
Jadwal
Petugas
Work Order
Bukti layanan
GPS
Foto
Laporan
```

## Fase 3 — Pengembangan

```text
Payment Gateway
WhatsApp Notification
Peta
Route Optimization
IPLT
Sludge Tracking
Aplikasi Mobile
```

## Fase 4 — Perluasan Wilayah

```text
1 Kelurahan
      ↓
Beberapa Kelurahan
      ↓
1 Kecamatan
      ↓
Seluruh Kabupaten Kutai Kartanegara
```

# 19. KESIMPULAN

ERD revisi menempatkan **SERVICE_PERIOD** sebagai komponen utama yang menghubungkan pembayaran bulanan dengan layanan penyedotan tiga tahunan.

Konsep utama sistem adalah:

```text
RUMAH
  ↓
SEPTIC TANK
  ↓
PERIODE LAYANAN 3 TAHUN
  ├── TAGIHAN BULANAN
  │       ↓
  │    PEMBAYARAN
  │
  └── JADWAL PENYEDOTAN
          ↓
      WORK ORDER
          ↓
    BUKTI LAYANAN
```

Dengan rancangan ini, aplikasi tidak hanya berfungsi sebagai sistem pembayaran, tetapi juga sebagai sistem monitoring siklus penyedotan septic tank.

Rancangan ini sesuai untuk digunakan sebagai **MVP/pilot project pada satu kelurahan**, kemudian dapat dikembangkan secara bertahap sesuai kebutuhan operasional Dinas.

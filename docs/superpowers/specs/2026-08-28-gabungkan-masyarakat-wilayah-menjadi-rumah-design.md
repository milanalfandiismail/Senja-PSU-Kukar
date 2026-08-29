# Spec: Penggabungan Entitas Masyarakat & Wilayah Menjadi Entitas Rumah

**Tanggal:** 28 Agustus 2026  
**Status:** Proposed / Draft  
**Target Sistem:** Senja PSU Kukar (Sistem Informasi Pembayaran dan Penjadwalan Sedot Tinja - Dinas Perumahan dan Kawasan Permukiman Kabupaten Kutai Kartanegara)

---

## 1. Latar Belakang & Alasan Perubahan

Pada arsitektur awal aplikasi, sistem memisahkan 3 entitas utama yang saling berelasi:
1. `Customer` (Masyarakat / Pelanggan): Menyimpan NIK, Nama Lengkap, Telepon, Email.
2. `Area` (Wilayah RT/RW): Menyimpan Kelurahan, RT, RW.
3. `House` (Rumah): Menyimpan Foreign Key ke `Customer`, Foreign Key ke `Area`, Alamat Lengkap, No. Rumah, dan Koordinat GPS.

### Masalah pada Struktur Lama:
- **Redundansi & Kompleksitas Input**: Petugas harus membuat Data Wilayah terlebih dahulu, lalu membuat Data Masyarakat, baru kemudian bisa membuat Data Rumah dan Septic Tank. Ini memperlambat proses pendataan di lapangan.
- **Pemisahan Konseptual yang Tidak Efektif**: Pada operasional layanan sedot tinja tingkat kelurahan/desa, unit layanan yang nyata dan memiliki aset fisik (septic tank) serta titik penagihan adalah **Rumah/Bangunan fisik**. Pemilik atau kepala keluarga serta letak administratif (RT/RW/Kelurahan) merupakan atribut integral dari Rumah tersebut.
- **Relasi yang Berbelit-belit**: Seluruh query penagihan, invoice, jadwal, dan work order harus melakukan join berlapis: `ServicePeriod -> SepticTank -> House -> Customer` dan `House -> Area`.

### Solusi Baru:
Menggabungkan data **Masyarakat** dan **Wilayah** langsung ke dalam satu entitas utama: **`Rumah` (`House`)**.
Setiap Rumah menyimpan informasi identitas kepala keluarga/pemilik serta data wilayah administratifnya secara langsung.

---

## 2. Struktur Data Lama vs Struktur Data Baru

### 2.1 Struktur Data Lama (3 Tabel Terpisah)
```
[ Customer ] (Masyarakat)
  ├── id (UUID)
  ├── user_id (FK to User, null)
  ├── nik (varchar 16)
  ├── name (varchar 150)
  ├── phone (varchar 20)
  ├── email (varchar 254)
  └── status (ACTIVE/INACTIVE)

[ Area ] (Wilayah RT/RW)
  ├── id (UUID)
  ├── kelurahan (varchar 100)
  ├── rt (varchar 10)
  ├── rw (varchar 10)
  └── status (ACTIVE/INACTIVE)

[ House ] (Rumah)
  ├── id (UUID)
  ├── customer_id (FK to Customer)
  ├── area_id (FK to Area)
  ├── house_number (varchar 20)
  ├── address (text)
  ├── latitude (decimal)
  ├── longitude (decimal)
  └── status (ACTIVE/INACTIVE)
```

### 2.2 Struktur Data Baru (Entitas Tunggal: `House`)
```
[ House ] (Rumah — Pusat Data Terpadu)
  ├── id (UUID, PK)
  │
  ├── -- IDENTITAS KEPALA KELUARGA / WARGA --
  ├── head_of_family (varchar 150)        -- Nama Kepala Keluarga / Pemilik
  ├── family_name (varchar 150, blank)     -- Nama Keluarga (e.g. Keluarga Budi Santoso)
  ├── nik (varchar 16, blank)              -- NIK Kepala Keluarga
  ├── phone (varchar 20)                   -- No. Telepon / WhatsApp Warga
  ├── email (varchar 254, blank)           -- Email Warga
  ├── user_id (OneToOne to User, null)     -- Akun Login Warga (Opsional)
  │
  ├── -- LOKASI & WILAYAH ADMINISTRATIF --
  ├── address (text)                       -- Alamat Lengkap / Nama Jalan
  ├── house_number (varchar 20, blank)     -- Nomor Rumah / Blok
  ├── rt (varchar 10)                      -- Nomor RT (e.g. '01')
  ├── rw (varchar 10)                      -- Nomor RW (e.g. '01')
  ├── kelurahan (varchar 100)              -- Kelurahan / Desa (default: 'Kelurahan Panji')
  ├── kecamatan (varchar 100)              -- Kecamatan (default: 'Tenggarong')
  ├── kabupaten (varchar 100)              -- Kabupaten / Kota (default: 'Kabupaten Kutai Kartanegara')
  ├── provinsi (varchar 100)               -- Provinsi (default: 'Kalimantan Timur')
  ├── latitude (decimal, null)             -- Koordinat GPS
  ├── longitude (decimal, null)            -- Koordinat GPS
  │
  ├── -- STATUS & TIMESTAMPS --
  ├── status (varchar 20)                  -- ACTIVE / INACTIVE
  ├── created_at (datetime)
  └── updated_at (datetime)
```

---

## 3. Relasi Antar Entitas Baru

```mermaid
erDiagram
    USER ||--o| HOUSE : "akun login (opsional)"
    HOUSE ||--o| SEPTIC_TANK : "memiliki 1 septic tank"
    SEPTIC_TANK ||--o{ SERVICE_PERIOD : "memiliki periode layanan 3 tahun"
    SERVICE_PLAN ||--o{ SERVICE_PERIOD : "paket tarif"
    SERVICE_PERIOD ||--o{ INVOICE : "36 tagihan bulanan"
    INVOICE ||--o{ PAYMENT : "pembayaran"
    SERVICE_PERIOD ||--o| SERVICE_SCHEDULE : "jadwal penyedotan"
    SERVICE_SCHEDULE ||--o| WORK_ORDER : "surat perintah kerja"
    EMPLOYEE ||--o{ WORK_ORDER : "ditugaskan ke petugas"
    WORK_ORDER ||--o| SERVICE_EVIDENCE : "bukti dokumentasi kerja"
```

---

## 4. Dampak Perubahan & Strategi Migrasi Data

### 4.1 Strategi Migrasi Database
1. **Schema Update**:
   - Menambahkan kolom data keluarga (`head_of_family`, `family_name`, `nik`, `phone`, `email`, `user`) dan kolom wilayah (`rt`, `rw`, `kelurahan`, `kecamatan`, `kabupaten`, `provinsi`) ke tabel `core_house`.
2. **Data Transformation Migration**:
   - Menjalankan migrasi data Python (`RunPython`):
     - Membaca data `customer` dari masing-masing `house` dan mengisi kolom `head_of_family`, `nik`, `phone`, `email`, `user`.
     - Membaca data `area` dari masing-masing `house` dan mengisi kolom `rt`, `rw`, `kelurahan`.
     - Mengisi default `kecamatan='Tenggarong'`, `kabupaten='Kabupaten Kutai Kartanegara'`, `provinsi='Kalimantan Timur'`.
3. **Deprecate & Drop Old References**:
   - Menghapus Foreign Key `customer_id` dan `area_id` dari model `House`.
   - Menghapus model `Customer` dan `Area` secara aman tanpa merusak data `House` yang telah terisi.

### 4.2 Dampak Backend & Views
- **Model Properties Helper**:
  - `area_display`: `RT {self.rt}/RW {self.rw}, {self.kelurahan}`
  - `full_address_display`: `{self.address}, RT {self.rt}/RW {self.rw}, {self.kelurahan}, {self.kecamatan}`
  - `owner_display`: `{self.head_of_family} ({self.nik})` jika NIK tersedia, atau `{self.head_of_family}`.
- **Core Views**:
  - `HouseListView`: Menyediakan pencarian terpadu (nama kepala keluarga, NIK, no telepon, alamat lengkap) dan filter wilayah berdasarkan RT, RW, Kelurahan, serta Status.
  - `HouseDetailView`: Halaman terpadu yang menampilkan profil Rumah, data Kepala Keluarga, Wilayah Administratif, Septic Tank, dan Riwayat Tagihan / Layanan.
  - `HouseCreateView` & `HouseUpdateView`: Form komprehensif 1 langkah untuk mendaftarkan Rumah beserta Kepala Keluarga dan Wilayahnya.
  - Legacy URLs (`/masyarakat/`, `/wilayah/`) dibuatkan redirect helper ke `/rumah/` agar navigasi bookmark lama tetap aman.
- **Billing & Scheduling Services**:
  - Penyederhanaan query dari `septic_tank__house__customer__name` menjadi `septic_tank__house__head_of_family`.
  - Penyesuaian `select_related('septic_tank__house')` yang jauh lebih efisien.
- **Dashboard**:
  - Menampilkan metrik utama "Rumah Terdaftar", "Septic Tank", "Periode Aktif".
  - Tabel tagihan overdue, jadwal sedot, dan work order langsung menampilkan nama Kepala Keluarga dan Alamat Rumah.

### 4.3 Dampak Frontend / UI
- **Navigasi Utama (`templates/base.html`)**:
  - Menghapus menu terpisah "Masyarakat" dan "Wilayah".
  - Menjadikan "Rumah" sebagai menu utama master data dengan ikon rumah (`bi-house-fill`).
- **Form Rumah Terpadu**:
  - Desain antarmuka bersih bergaya modern dashboard, terbagi menjadi 3 section:
    1. *Data Kepala Keluarga & Kontak* (Nama, NIK, No Telp/WA, Email).
    2. *Alamat & Wilayah Administratif* (Alamat, No. Rumah, RT, RW, Kelurahan, Kecamatan, Kab/Kota, Provinsi).
    3. *Titik Lokasi & Status* (Latitude, Longitude, Status Aktif).
- **Detail Rumah**:
  - Tampilan card informasi Rumah & Kepala Keluarga yang rapi, info Septic Tank, dan tabel riwayat periode layanan.

---

## 5. Rencana Pengujian (Testing Strategy)
1. **Model & Validation Test**: Verifikasi pembuatan instans `House` baru dengan seluruh atribut keluarga & wilayah, pengecekan helper properties (`area_display`, `owner_display`).
2. **Data Migration Test**: Memastikan data existing (5 customer & 4 wilayah dari seeder) berhasil terisi secara utuh ke entitas `House`.
3. **Workflow Integration Test**:
   - Pendaftaran Rumah baru.
   - Penambahan Septic Tank ke Rumah.
   - Pembuatan Service Period 36 bulan dan generate invoice.
   - Pencatatan pembayaran invoice.
   - Pembuatan Jadwal dan Work Order untuk Rumah tersebut.
4. **UI & Regression Test**: Verifikasi seluruh halaman web (Dashboard, List Rumah, Detail Rumah, Create/Edit Rumah, Tagihan, Penjadwalan) dapat diakses tanpa error 500 dan semua data tampil akurat.

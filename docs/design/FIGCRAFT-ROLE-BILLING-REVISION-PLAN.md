# Rencana Revisi UI/UX FigCraft: Perbaikan Billing System & Pemisahan Role (Termasuk Portal User/Masyarakat)

Dokumen ini adalah rencana revisi terstruktur untuk memperbarui `docs/design/senja-psu-kukar.figcraft` beserta paket ekspor Seminar PKL (`docs/design/exports/`) berdasarkan audit visual hasil ekspor sebelumnya dan struktur RBAC aktual pada kode Django (`core/models.py`, `core/permissions.py`, `templates/`).

---

## 1. Masalah yang Ditemukan (Audit Visual & Kodebase)

1. **Teks Billing System Berantakan / Terjepit hingga 4–6 Baris (`06.2` & `05.4`):**
   - Pada `06.2 · Langganan Rumah` (dan `05.4 · Tangki Septik`), layout split (`680px` panel tabel kiri + `380px` panel form kanan) memakai komponen `Data Table Row` 4-kolom horizontal yang dirancang untuk lebar penuh (`1040px`). Akibatnya kolom alamat (`Ahmad Fauzi · Jl. Wolter Monginsidi RT 04, Tenggarong`) menyusut dan pecah menjadi **5–6 baris** bahkan memotong kata (`Monginsid-i`, `Tenggaron-g`).
   - Pada `06.1 · Paket Layanan` & `06.2 · Langganan Rumah`, beberapa instance `Select / Dropdown` pada form samping masih tertinggal teks default (`Kecamatan / Wilayah` / `Kec. Tenggarong`) belum di-override sesuai konteks Billing.
   - Halaman verifikasi pembayaran mandiri warga (`billing/payment_list.html` + `payment_verify`/`payment_reject`) dan rincian periode 36 bulan (`billing/period_detail.html`) belum ada di modul Billing.

2. **Semua Layar Masih Memakai Shell Admin (`Rizal · Admin`) & Belum Ada Role `User / Masyarakat`:**
   - Hampir seluruh layar desktop (termasuk `04.2 · Dashboard Petugas`, `04.4 · Dashboard Koordinator`, dan `07.3 · Detail Verifikasi Lapangan`) masih memakai **Sidebar 7 menu Admin** dan **Topbar `Rizal · Admin ▼` + judul `Dashboard Operasional`**.
   - Pada `04.4 · Dashboard Koordinator Wilayah`, baris tabel masih menampilkan aksi `Detail · Edit · WA` padahal Koordinator bersifat **Read-Only**.
   - **Role `CUSTOMER` (Masyarakat / User)** belum dibuatkan halaman khusus di FigCraft, padahal di kode Django terdapat fitur lengkap untuk warga:
     - `dashboard/customer_dashboard.html` (Beranda Warga + status verifikasi rumah `PENDING` / `VERIFIED` / `REJECTED` + sisa tagihan + jadwal berikutnya + quick action WA & bayar mandiri)
     - `core/house_form.html` & `core/septictank_form.html` mode pendaftaran mandiri warga
     - `billing/user_payment_form.html` (Pengajuan Pembayaran Mandiri & unggah bukti transfer oleh warga)

---

## 2. Arsitektur 4 Role Terpisah (Sesuai `core/models.py` & `core/permissions.py`)

| Role (Kode) | Persona Demo | Menu Sidebar / Navigasi | Batasan Hak Akses di UI |
|---|---|---|---|
| **Admin** (`ADMIN`) | `Rizal · Admin` (`AD`) | Dashboard, Data Rumah & KK, Tangki Septik, Penjadwalan & WO, Billing & Pembayaran, Notifikasi & WA, Petugas & Armada, Audit Log & RBAC | Akses penuh CRUD, Verifikasi Pendaftaran Rumah Warga, Verifikasi Pembayaran Mandiri, Verifikasi Work Order, Generator Jadwal, Konfigurasi Fonnte WA |
| **Koordinator** (`COORDINATOR`) | `Hendra · Koordinator` (`HK`) | Dashboard Wilayah, Data Rumah & KK, Penjadwalan & WO, Rekap Billing Wilayah, Notifikasi & WA | **Read-Only** per kecamatan binaan (tanpa tombol Tambah/Edit/Hapus/Audit Log; fokus ekspor rekap & monitoring kepatuhan) |
| **Petugas** (`EMPLOYEE`) | `Budi · Petugas` (`BP`) | Dashboard Lapangan, Jadwal Lapangan, Pekerjaan (Work Order) Saya, Notifikasi Tugas | Fokus daftar tugas harian armada, mulai kerja (`IN_PROGRESS`), input volume aktual & unggah bukti foto (`SUBMITTED`), hubungi WA pemilik |
| **Masyarakat / User** (`CUSTOMER`) | `Ahmad Fauzi · Masyarakat` (`AF`) | Beranda Saya, Rumah & Tangki Saya, Tagihan & Bayar Mandiri, Jadwal & Notif WA | Daftar rumah & tangki mandiri, pantau status verifikasi (`Pending/Verified/Rejected`), lihat tagihan bulanan, ajukan pembayaran mandiri (`user_payment_create`), pantau jadwal sedot & pesan WA |

---

## 3. Rencana Eksekusi Perubahan di FigCraft

### Fase A — Perbaikan Component Library (`02 · Component Library`)
1. **Pisahkan `Sidebar Shell` menjadi 4 komponen per-role:**
   - `Sidebar / Admin` (7 menu lengkap + badge unread WA)
   - `Sidebar / Koordinator` (4 menu monitoring + badge "Mode Read-Only")
   - `Sidebar / Petugas` (4 menu operasional lapangan)
   - `Sidebar / Masyarakat (User)` (4 menu portal warga + tombol cepat "Chat Admin WA")
2. **Pisahkan / Parameterisasi `Topbar Shell`:**
   - Judul halaman & breadcrumb dinamis sesuai modul/layar (tidak lagi semua berlabel `Dashboard Operasional`).
   - Avatar & nama user di kanan atas menyesuaikan role (`AD · Rizal · Admin`, `HK · Hendra · Koordinator`, `BP · Budi · Petugas`, `AF · Ahmad Fauzi · Warga`).
3. **Tambah Komponen `Compact Entity Row` & `User Verification Banner`:**
   - `Compact Entity Row` (2 baris rapi: Baris 1 = Kode + Nama + Status Badge; Baris 2 = Alamat lengkap + Metadata + Aksi) untuk panel tabel sempit / split-view agar teks alamat **maksimal 1 baris** dan tidak pernah terpotong menjadi 4–6 baris.
   - `Verification Alert Banner` varian `Pending (Amber)`, `Rejected + Alasan (Rose)`, dan `Verified (Emerald)` untuk portal Masyarakat.

### Fase B — Perbaikan Total Modul Billing (`06 · Modul Billing`)
1. **Perbaiki `06.1 · Paket Layanan & Tarif`:**
   - Override dropdown `Quick Edit Paket` yang masih tertulis `Kecamatan / Wilayah` menjadi `Interval Siklus (24 Bulan)` & `Status Paket (Aktif)`.
2. **Perbaiki `06.2 · Langganan Rumah (billing.ServicePeriod)`:**
   - Ganti baris tabel sempit 4-kolom dengan `Compact Entity Row` (atau perlebar tabel & tata ulang 2 baris terstruktur) sehingga **Nama + Alamat + Paket + Status** tampil bersih dalam **1–2 baris maksimal** tanpa pemenggalan kata.
   - Perbaiki label 2 dropdown di panel `Aktivasi Langganan Baru` menjadi `Pilih Rumah Terverifikasi *` dan `Pilih Paket Layanan LLTT *`.
3. **Rapikan `06.3 · Daftar Tagihan` & `06.4 · Detail Tagihan & Catat Pembayaran`:**
   - Gunakan Topbar spesifik (`Manajemen Billing & Pembayaran / Daftar Invoice` dan `Detail Tagihan #INV-2026-0118`).
   - Pastikan tiap kolom nominal (`Rp 250.000`), tanggal jatuh tempo, badge status, dan tombol aksi sejajar rapi (`single-line`).
4. **Tambah Layar `06.5 · Verifikasi Pembayaran Mandiri Warga` (`billing/payment_list.html` + modal/panel verifikasi):**
   - Daftar pengajuan bukti transfer dari role `CUSTOMER` berstatus `Menunggu Verifikasi (PENDING)`, preview foto bukti transfer, tombol **Setujui & Terbitkan Kwitansi WA** serta **Tolak dengan Alasan**.

### Fase C — Pemisahan Role pada Layar Eksisting (`03` s.d. `08`)
1. **`03 · Auth & Global Shell`:**
   - Tambah perbandingan visual **4 Shell Role** (`Admin`, `Koordinator`, `Petugas`, `Masyarakat`) dan layar **Daftar Akun Masyarakat (Register Warga)** di samping layar Login.
2. **`04 · Dashboard Multi-Role`:**
   - `04.1` -> `Sidebar / Admin` + Topbar `Rizal · Admin` (`Dashboard Operasional Admin`)
   - `04.2` -> `Sidebar / Petugas` + Topbar `Budi · Petugas` (`Dashboard Petugas Lapangan`)
   - `04.3` -> `Petugas Mobile 390×844` (sudah khusus Petugas, selaraskan badge & tombol aksi)
   - `04.4` -> `Sidebar / Koordinator` + Topbar `Hendra · Koordinator` (`Dashboard Koordinator Wilayah`), ubah aksi tabel menjadi `Detail · Ekspor` (Read-Only, hapus `Edit`).
3. **`05 · Modul Core`, `07 · Scheduling`, `08 · Notifications`:**
   - Update seluruh Topbar title & breadcrumb agar sesuai modul masing-masing (mis. `Master Data Rumah`, `Inventaris Tangki`, `Audit Log Sistem`, `Kalender & Work Order`, `Pusat Notifikasi`).
   - Pada `07.3 · Detail Verifikasi Lapangan`, sediakan pemisahan jelas antara **Aksi Petugas (Mulai & Submit Bukti Foto/Volume)** vs **Aksi Admin (Verifikasi / Tolak Work Order)** sesuai `scheduling/views.py`.
   - Pada `05.4 · Tangki Septik`, perbaiki juga `Compact Entity Row` & label 2 dropdown form (`Pilih Rumah Terdaftar *` dan `Tipe & Kondisi Tangki *`) agar tidak ikut wrap 5 baris seperti di Billing.

### Fase D — Halaman Baru Khusus User / Masyarakat (`09 · Portal Masyarakat (User)`)
Geser `Prototype Flows & Paket PKL` menjadi **`10 · Prototype Flows & Paket PKL`** (halaman ke-11, atau susun 11 halaman rapi `00` s.d. `10`), lalu bangun halaman baru **`09 · Portal Masyarakat (User)`** dengan 4–5 layar lengkap:
1. **`09.1 · Dashboard Masyarakat (Beranda Saya)`** (`templates/dashboard/customer_dashboard.html`):
   - `Sidebar / Masyarakat` + Topbar `Ahmad Fauzi · Masyarakat`.
   - Banner status verifikasi rumah (`Verified` / preview state `Pending` & `Rejected`), 4 KPI card (Alamat & Status Rumah, Sisa Tagihan, Jadwal Sedot Berikutnya, Kartu Aksi Cepat `Bayar Mandiri` & `Chat WhatsApp Admin`), tabel ringkas Tagihan Terakhir, dan Riwayat Konfirmasi Pembayaran.
2. **`09.2 · Pendaftaran Rumah & Tangki Mandiri (User)`** (`core/house_form.html` & `core/septictank_form.html` mode `CUSTOMER`):
   - Form pendaftaran rumah mandiri (Nama KK, NIK, No. WhatsApp, Kecamatan/Desa, RT/RW, Alamat) + form spesifikasi tangki septik + preview kartu status `Menunggu Verifikasi Admin` / `Ditolak (Edit Ulang)`.
3. **`09.3 · Pengajuan Pembayaran Mandiri (User)`** (`templates/billing/user_payment_form.html`):
   - Form pilih rumah terverifikasi, pilih paket layanan (auto-info cicilan/total), input nominal transfer, pilih metode (`QRIS / Transfer Bank`), unggah bukti transfer (dropzone + preview), dan tabel status pengajuan (`Menunggu Verifikasi`, `Disetujui`, `Ditolak`).
4. **`09.4 · Jadwal Sedot, Notifikasi WA & Mobile Portal Warga (390×844)`**:
   - Sisi kiri (Desktop): Timeline jadwal penyedotan rumah warga (Terjadwal → Petugas Menuju Lokasi → Selesai) + riwayat notifikasi WhatsApp H-7/H-3/H-1 & tombol konfirmasi.
   - Sisi kanan (Mobile `390×844`): Tampilan Portal Warga di HP (cek tagihan, unggah bukti bayar, pantau jadwal, chat WA Admin) lengkap dengan Bottom Navigation Warga (`Beranda`, `Tagihan`, `Jadwal`, `Profil`).

### Fase E — Sinkronisasi Cover, Prototype Flows & Ekspor Seminar PKL
1. Update `00 · Cover & Arsitektur Informasi` (`00.2 Sitemap`, `00.3 Matriks RBAC 4 Role`, `00.4 Alur End-to-End Warga ↔ Petugas ↔ Admin ↔ Koordinator`).
2. Update `10 · Prototype Flows & Paket PKL`: tambah **Flow 7 · Portal Masyarakat (Daftar Rumah → Bayar Mandiri → Pantau Jadwal & WA)** dan **Flow 8 · Verifikasi Admin atas Rumah & Bukti Bayar Warga**.
3. Jalankan audit otomatis nol-cacat (0 literal `\n`, 0 teks overflow/4-baris, 0 label dropdown default, 0 shell role tertukar), set `readyForDev`, simpan `.figcraft`, dan ekspor ulang PNG `@2x` + PDF Gabungan Seminar PKL ke `docs/design/exports/`.

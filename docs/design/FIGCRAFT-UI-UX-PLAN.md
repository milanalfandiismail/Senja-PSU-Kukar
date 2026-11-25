# Rencana Desain UI/UX FigCraft — Senja PSU Kukar (Full Scope)

> **Tujuan Dokumen:** Blueprint lengkap perancangan UI/UX dan prototipe interaktif aplikasi **Senja PSU Kukar** (*Sistem Informasi Pembayaran dan Penjadwalan Sedot Tinja — Dinas Perumahan dan Kawasan Permukiman Kabupaten Kutai Kartanegara*) di **FigCraft**, mencakup seluruh halaman aktual di kode sumber ditambah cakupan penuh modul **Notifikasi / Reminder (`ReminderLog`)**, peran **Koordinator (`COORDINATOR`)**, peningkatan UX, serta paket aset untuk **Laporan & Demo Seminar PKL**.
>
> **Basis Audit Kode Sumber:** Disusun dari audit langsung atas `senja_psu_kukar/`, `core/`, `employees/`, `billing/`, `scheduling/`, `dashboard/`, `notifications/`, `static/css/main.css`, `docs/superpowers/specs/`, serta seluruh **30 file template** di `templates/`.

---

## 1. Ringkasan Proyek & Cakupan Penuh

| Atribut | Detail |
| :--- | :--- |
| **Nama Aplikasi** | **Senja PSU Kukar** (*Sedot Tinja Kukar*) |
| **Instansi** | Dinas Perumahan dan Kawasan Permukiman (Disperkim) Kab. Kutai Kartanegara |
| **Stack & Bahasa Aktual** | Django SSR (`LANGUAGE_CODE = 'id'`, `TIME_ZONE = 'Asia/Makassar'`), SQLite, Font `Inter`, Bootstrap Icons `v1.11.1`, Custom CSS ([main.css](file:///C:/Project%20GIT/Senja%20PSU%20Kukar/static/css/main.css)) |
| **Bahasa Desain** | **"Senja Teal"** — Top Navbar gelap (`--navy-900`) + aksen teal (`--teal-500`) di atas kanvas terang (`--slate-50`) |
| **Peran Pengguna (RBAC)** | 1. `ADMIN` (Administrator Disperkim)<br>2. `COORDINATOR` (Koordinator Lapangan — terdaftar di `User.Role` & `staff_required`)<br>3. `EMPLOYEE` (Petugas Lapangan / Driver)<br>4. `CUSTOMER` (Masyarakat / Warga) |
| **Cakupan Template Aktual** | **30 file template** (`templates/base.html` global shell + **29 halaman/layar** termasuk `dashboard/index.html` sebagai referensi *legacy*) |
| **Cakupan Ekspansi Penuh** | + **4 Layar/Komponen Modul Notifikasi** (`ReminderLog` Admin Log, Pengaturan Template WA, Pusat Notifikasi Warga/Petugas, Bell Dropdown Navbar)<br>+ **Tampilan Khusus `COORDINATOR`** pada navigasi & dashboard<br>+ **Standarisasi UX** (`--emerald-*`, Modal Konfirmasi/Penolakan, Lightbox Foto, Signature Pad & Auto GPS)<br>+ **Frame Mobile `390×844`** untuk seluruh alur Warga & Petugas |
| **Target File FigCraft** | `docs/design/senja-psu-kukar.figcraft` (dieksekusi via FigCraft / `figcraft --control 47800`) |

---

## 2. Struktur 10 Page di FigCraft

Susun 1 dokumen FigCraft (`senja-psu-kukar.figcraft`) ke dalam **10 Page** berurutan agar terstruktur untuk implementasi, *Dev Mode*, presentasi seminar PKL, dan ekspor gambar laporan:

| No. | Nama Page di FigCraft | Fokus Isi | Jumlah Perkiraan Frame |
| :-: | :--- | :--- | :---: |
| 1 | `00 · Cover & Arsitektur Informasi` | Sampul Laporan, Sitemap Lengkap, Matriks RBAC (4 Role), Alur Bisnis End-to-End | 4 |
| 2 | `01 · Design System (Tokens & Styles)` | Variable Collections (`Colors`, `Spacing`, `Radius`), Paint/Text/Effect Styles, Grid `1440px` & `390px` | 4 |
| 3 | `02 · Component Library (Master & Variants)` | 16 Master Component + Variants (Navbar, Bell Dropdown, StatCard, Badge, Button, Table, Form, Modal, Evidence, Signature Pad, dll.) | 16+ set |
| 4 | `03 · Auth & Global Shell` | `auth/login.html` (Default, Error, Mobile) + `base.html` (4 Role Desktop + Mobile Drawer + Notification Popover) | 9 |
| 5 | `04 · Dashboard Multi-Role` | `admin_dashboard`, `coordinator_dashboard` (ekspansi), `staff_dashboard` (Desktop, Mobile, No-Profile), `customer_dashboard` (4 state + Mobile), `dashboard/index` (Legacy) | 12 |
| 6 | `05 · Modul Core (Rumah, Tangki & Audit)` | `house_list`, `house_detail` (Admin/Warga/Rejected), `house_form` (Admin/Warga), `septictank_form`, `audit_log_list` | 9 |
| 7 | `06 · Modul Billing (Paket s.d. Pembayaran)` | `plan_list`, `plan_form`, `period_list`, `period_detail`, `period_form`, `invoice_list`, `invoice_detail`, `payment_list` (+Modal/Lightbox), `payment_form`, `user_payment_form` (Desktop & Mobile) | 13 |
| 8 | `07 · Modul Scheduling & Petugas` | `schedule_list` (Admin 2-col + Employee), `schedule_detail`, `schedule_form`, `workorder_list`, `workorder_detail` (5 state + Mobile), `workorder_form`, `evidence_form`, `employee_list`, `employee_form` | 15 |
| 9 | `08 · Modul Notifications & Reminder (Full)` | Navbar Bell Popover, `reminder_list` (Admin Log `ReminderLog`), `reminder_settings` (Template WA 7 Trigger), `notification_center` (Warga & Petugas Desktop/Mobile), Kartu Simulasi Pesan WhatsApp | 7 |
| 10 | `09 · Prototype Flows & Paket PKL` | 4 Interactive Prototype Flow (`Warga`, `Admin`, `Petugas Mobile`, `Notifikasi & Verifikasi`), Device Mockup Presentation, & Asset Sheet Ekspor Bab Laporan PKL | 6+ |

---

## 3. Design System "Senja Teal" (`01 · Design System`)

Seluruh token diambil dari [static/css/main.css](file:///C:/Project%20GIT/Senja%20PSU%20Kukar/static/css/main.css) dan dipetakan ke **FigCraft Variable Collection** (`SenjaTokens` mode `Light`, siap dikembangkan bila butuh `HighContrast`/`Dark` untuk presentasi) serta **Paint / Text / Effect Styles**.

### 3.1 Color Variables

| Grup | Token CSS / Nama Variable FigCraft | Hex | Penggunaan Utama |
| :--- | :--- | :--- | :--- |
| **Brand Navy** | `navy/900` (`--navy-900`) | `#0f172a` | Top Navbar background, panel kiri Login, teks kontras gelap |
| | `navy/800` (`--navy-800`) | `#1e293b` | Hover item navbar, surface gelap sekunder |
| | `navy/700` (`--navy-700`) | `#334155` | Divider & border gelap pada navbar |
| | `navy/600` (`--navy-600`) | `#475569` | Aksen sekunder gelap |
| **Primary Teal** | `teal/50` (`--teal-50`) | `#f0fdfa` | Background highlight halus, hover baris aktif |
| | `teal/100` (`--teal-100`) | `#ccfbf1` | Background icon box primary & badge teal |
| | `teal/200` (`--teal-200`) | `#99f6e4` | Border highlight teal |
| | `teal/400` (`--teal-400`) | `#2dd4bf` | Focus ring input, aksen ikon di atas navy |
| | `teal/500` (`--teal-500`) | `#14b8a6` | Logo droplet, indikator aktif, aksen brand utama |
| | `teal/600` (`--teal-600`) | `#0d9488` | Tombol `btn-primary`, link utama |
| | `teal/700` (`--teal-700`) | `#0f766e` | Hover state `btn-primary` |
| **Semantic Success** | `emerald/50` (`--emerald-50`) | `#ecfdf5` | Background alert/card terverifikasi |
| | `emerald/100` (`--emerald-100`) | `#d1fae5` | Background badge sukses (`VERIFIED`, `PAID`, `COMPLETED`, `SENT`) |
| | `emerald/500` (`--emerald-500`) | `#10b981` | Ikon sukses, indikator progres penuh |
| | `emerald/600` (`--emerald-600`) | `#059669` | Teks badge sukses, tombol `Setujui & Verifikasi` |
| **Semantic Warning** | `amber/50` (`--amber-50`) | `#fffbeb` | Background banner menunggu verifikasi |
| | `amber/100` (`--amber-100`) | `#fef3c7` | Background badge (`PENDING`, `IN_PROGRESS`, `DUE_SOON`, `PARTIAL`) |
| | `amber/500` (`--amber-500`) | `#f59e0b` | Ikon peringatan & indikator antrean |
| | `amber/600` (`--amber-600`) | `#d97706` | Teks badge warning |
| **Semantic Danger** | `rose/50` (`--rose-50`) | `#fff1f2` | Background banner penolakan / terlambat |
| | `rose/100` (`--rose-100`) | `#ffe4e6` | Background badge (`REJECTED`, `OVERDUE`, `DAMAGED`, `FAILED`) |
| | `rose/500` (`--rose-500`) | `#f43f5e` | Badge angka notifikasi belum dibaca, error border |
| | `rose/600` (`--rose-600`) | `#e11d48` | Tombol `Tolak` / `Hapus`, teks error |
| **Semantic Info** | `sky/50` (`--sky-50`) | `#f0f9ff` | Background info box (kalkulator paket / menunggu tinjauan) |
| | `sky/100` (`--sky-100`) | `#e0f2fe` | Background badge (`SCHEDULED`, `ASSIGNED`, `SUBMITTED`, `H7/H1`) |
| | `sky/500` (`--sky-500`) | `#0ea5e9` | Ikon info |
| | `sky/600` (`--sky-600`) | `#0284c7` | Teks badge info |
| **Accent Violet** | `violet/50` / `100` | `#f5f3ff` / `#ede9fe` | Background stat card ke-6 & badge `COORDINATOR` |
| | `violet/500` / `600` | `#8b5cf6` / `#7c3aed` | Ikon & aksen Koordinator / Periode Aktif |
| **External Brand** | `whatsapp/500` | `#25D366` | Tombol `Chat WhatsApp Admin` & badge kirim WA |
| **Neutrals (Slate)** | `slate/50` | `#f8fafc` | Kanvas background aplikasi (`body`) |
| | `slate/100` | `#f1f5f9` | Header tabel (`thead`), surface input disabled |
| | `slate/200` | `#e2e8f0` | Border card, garis tabel, divider |
| | `slate/300` | `#cbd5e1` | Border input form default |
| | `slate/400` / `500` | `#94a3b8` / `#64748b` | Placeholder, caption, `.page-subtitle`, `.info-label` |
| | `slate/700` / `800` / `900` | `#334155` / `#1e293b` / `#0f172a` | Body text, subheading, heading utama |

> [!IMPORTANT]
> **Temuan Standarisasi Token:** Pada kode aktual [workorder_detail.html](file:///C:/Project%20GIT/Senja%20PSU%20Kukar/templates/scheduling/workorder_detail.html#L202-L250), tombol `Setujui & Verifikasi` menggunakan `var(--green-600)` dan kotak status `VERIFIED` memakai `#f6fff8` yang belum didefinisikan di `main.css`. Di FigCraft seluruh elemen sukses diseragamkan ke token **`emerald/50` (`#ecfdf5`)** dan **`emerald/600` (`#059669`)**.

### 3.2 Typography Styles (Font: `Inter`)

| Style Name FigCraft | Size | Weight | Line Height | Kegunaan |
| :--- | :---: | :---: | :---: | :--- |
| `Display / Auth Title` | `30px` | `800` ExtraBold | `1.2` | Hero branding sisi kiri Login |
| `Heading / Page Title` | `24px` | `700` Bold | `1.3` | `.page-header h1` di setiap halaman |
| `Heading / Section` | `18px` | `700` Bold | `1.35` | Judul grup / sub-bagian utama |
| `Stat / KPI Value` | `26px` | `800` ExtraBold | `1.1` | Angka utama pada `.stat-value` |
| `Card / Title` | `16px` | `700` Bold | `1.4` | `.card-title`, header modal |
| `Body / Regular` | `14px` | `400` Regular | `1.6` | Teks default halaman, isi tabel, paragraf |
| `Body / Medium` | `14px` | `500` Medium | `1.5` | Label input, menu navbar, deskripsi |
| `Body / SemiBold` | `14px` | `600` SemiBold | `1.4` | Tombol, `.info-value`, nama warga |
| `Caption / Muted` | `12px` | `500` Medium | `1.4` | `.page-subtitle`, `.info-label`, breadcrumb, timestamp |
| `Micro / Badge & Code` | `11px` | `600` SemiBold | `1.2` | `.badge`, kode `WO-...`, `INV-...`, `EMP-...` |

### 3.3 Layout Grid, Radius & Effects

- **Desktop Frame:** `1440 × 900` (tinggi diperpanjang sesuai isi; Navbar tinggi `64px`; container konten max-width `1280px` terpusat dengan **12-Column Grid**, gutter `24px`, margin `80px`).
- **Mobile Frame:** `390 × 844` (**4-Column Grid**, gutter `12px`, margin `16px`, Navbar `60px` + hamburger menu).
- **Spacing Scale (`Spacing` collection):** `4`, `8`, `12`, `16`, `20`, `24`, `32`, `48`.
- **Corner Radius (`Radius` collection):** `sm: 6px`, `md: 10px`, `lg: 14px`, `xl: 18px`, `full: 9999px`.
- **Effect Styles:**
  - `shadow/xs`: `0 1px 2px rgba(15, 23, 42, 0.04)` (input & tombol outline)
  - `shadow/sm`: `0 1px 3px rgba(15, 23, 42, 0.06), 0 1px 2px rgba(15, 23, 42, 0.04)` (card standar)
  - `shadow/md`: `0 4px 12px rgba(15, 23, 42, 0.08)` (dropdown menu, popover notifikasi)
  - `shadow/lg`: `0 12px 32px rgba(15, 23, 42, 0.14)` (modal dialog, auth card)

---

## 4. Arsitektur Navigasi & Matriks RBAC (`00 · Cover & Arsitektur`)

```mermaid
flowchart LR
    Login["Login (/auth/login/)"] --> RoleCheck{"Cek Role User"}
    RoleCheck -->|ADMIN| AdminDash["Admin Dashboard"]
    RoleCheck -->|COORDINATOR| CoordDash["Coordinator Dashboard (Ekspansi)"]
    RoleCheck -->|EMPLOYEE| StaffDash["Staff Dashboard (Petugas)"]
    RoleCheck -->|CUSTOMER| CustDash["Customer Dashboard (Warga)"]

    AdminDash --> Core["Core: Rumah, Septic Tank, Audit Log"]
    AdminDash --> Billing["Billing: Paket, Periode, Invoice, Verifikasi Bayar"]
    AdminDash --> Sched["Scheduling: Jadwal, Work Order, Petugas"]
    AdminDash --> Notif["Notifications: Log ReminderLog & Template WA"]

    CoordDash --> CoordSched["Monitoring Jadwal 7 Hari & Assign WO"]
    CoordDash --> CoordVerify["Tinjau & Verifikasi Work Order"]
    CoordDash --> CoordNotif["Monitoring Reminder Layanan (6M/3M/1M)"]

    StaffDash --> EmpSched["Jadwal Lapangan (Read)"]
    StaffDash --> EmpWO["Pekerjaan Saya -> Mulai -> Upload 3 Foto, GPS & TTD"]
    StaffDash --> EmpNotif["Notifikasi Tugas & Penolakan"]

    CustDash --> SelfHouse["Daftar / Edit Rumah & Tangki Mandiri"]
    CustDash --> SelfPay["Unggah Bukti Bayar Mandiri"]
    CustDash --> CustNotif["Notifikasi Tagihan H-7/H-1 & Status Verifikasi"]
    CustDash --> WA["Chat WhatsApp Admin"]
```

### Matriks Top Navbar per Role (`templates/base.html` + Ekspansi Notifikasi & Koordinator)

| Role | Menu Utama Top Navbar | Utilitas Kanan Navbar |
| :--- | :--- | :--- |
| **`ADMIN`** | `Dashboard` · `Rumah / Warga` · Dropdown `Pembayaran` (*Paket, Periode, Invoice, Verifikasi Pembayaran*) · Dropdown `Penjadwalan` (*Jadwal, Work Order, Petugas*) · Dropdown `Sistem` (*Log Reminder WA, Pengaturan Notifikasi, Audit Log*) | **Bell Notifikasi** (badge unread) · **User Pill** (Avatar, Nama, Badge `Admin`, `Keluar`) |
| **`COORDINATOR`** | `Dashboard` · `Jadwal Lapangan` · `Work Order` · `Petugas` · `Rumah / Warga` *(Read)* · `Log Reminder` | **Bell Notifikasi** (antrean verifikasi WO & jadwal jatuh tempo) · **User Pill** (Badge `Koordinator`, `Keluar`) |
| **`EMPLOYEE`** | `Dashboard` · `Jadwal Lapangan` · `Pekerjaan Saya` | **Bell Notifikasi** (penugasan WO baru / WO ditolak) · **User Pill** (Badge `Petugas`, `Keluar`) |
| **`CUSTOMER`** | `Dashboard` · `Notifikasi Saya` *(opsional link cepat selain widget dashboard)* | **Bell Notifikasi** (tagihan H-7/H-1 & status verifikasi) · **User Pill** (Badge `Warga`, `Keluar`) |

---

## 5. Master Component Library (`02 · Component Library`)

Semua komponen dibangun dengan **Auto Layout**, **Constraints**, dan **Component Properties / Variants**:

1. **`Navbar`** — `Role=Admin|Coordinator|Employee|Customer`, `Viewport=Desktop|MobileClosed|MobileOpen`, `OpenMenu=None|Pembayaran|Penjadwalan|Sistem|NotifBell|UserMenu`.
2. **`NotificationBellPopover`** — Header (*Notifikasi Terbaru* + *Tandai semua dibaca*), daftar item dengan ikon tipe (`PAYMENT`/`SERVICE`/`WO`), timestamp relatif, status dot (`unread/read`), footer *Lihat semua notifikasi →*.
3. **`PageHeader`** — Breadcrumb (opsional) + Title & Subtitle kiri + Slot Action Buttons kanan (`Horizontal Auto Layout, Space Between`).
4. **`StatCard`** — `Accent=Teal|Sky|Emerald|Amber|Rose|Violet`. Icon Box (`44×44`), KPI Value (`26px`), Label, Sub-link (`Lihat semua →`).
5. **`Badge`** — `Variant=Success|Warning|Danger|Info|Neutral|Primary|Violet|WhatsApp`, `Size=SM|MD`.
6. **`Button`** — `Type=Primary|Outline|Success|Danger|WhatsApp|Ghost`, `Size=MD|SM`, `State=Default|Hover|Disabled`, `Icon=Left|None`.
7. **`Card`** — Header (`card-title` + badge/action kanan) + Body slot + Footer/Pagination slot.
8. **`CardAlert / Toast`** — `Type=Warning|Danger|Info|Success`, mendukung judul tebal, deskripsi/alasan penolakan (`rejection_reason`), dan tombol aksi inline.
9. **`FormField`** — `Control=Text|Number|Select|Textarea|Date|FileDropzone|Checkbox`, `State=Default|Focus|Error|Disabled`. Khusus `FileDropzone` menyertakan pratinjau gambar & info batas `JPG/PNG maks 5MB`.
10. **`DataTable`** — `TableHeader` (`slate-100`, uppercase `11px`) + `TableRow` (`Default|Hover|HighlightPending`) + sel aksi compact `btn-sm`.
11. **`InfoGrid`** — Grid pasangan `info-label` + `info-value` (2–3 kolom) untuk halaman detail.
12. **`EvidenceGrid`** — 3 slot foto (*Sebelum*, *Saat Pekerjaan*, *Sesudah*) + `SignaturePad` (mode *Gambar di Kanvas* & *Upload File* / pratinjau tanda tangan) + `GPSLocationChip` (`latitude, longitude`, tombol *Ambil GPS*).
13. **`WhatsAppMessageCard`** — Bubble pratinjau template pesan WhatsApp untuk 7 trigger `ReminderLog` (`H7`, `H1`, `DUE`, `OVERDUE`, `6M`, `3M`, `1M`).
14. **`ModalDialog`** — `Type=ApproveConfirm|RejectWithReason|ImageLightbox|RetryNotif`. Menggantikan `confirm()` bawaan browser.
15. **`EmptyState`** — Ikon besar dalam lingkaran `slate-100`, judul, subteks, tombol CTA.
16. **`Pagination`** — `« ‹ Halaman X dari Y › »` + info jumlah total data.

---

## 6. Inventaris & Spesifikasi Lengkap Seluruh Halaman

### 6.1 Matriks Checklist Cakupan (30 Template Aktual + 4 Layar/Komponen Ekspansi = 34 Item)

| # | Sumber / Template File | URL Route | Role Akses | Frame yang Dibuat di FigCraft |
| :-: | :--- | :--- | :--- | :--- |
| 1 | `templates/base.html` | *(Global Shell)* | Semua | Shell Desktop (`1440px`) 4 Role + Mobile (`390px`) + Dropdown State + Notif Popover |
| 2 | `templates/auth/login.html` | `/auth/login/` | Publik | 1. Default · 2. Error Validation · 3. Mobile (`390px`) |
| 3 | `templates/dashboard/admin_dashboard.html` | `/dashboard/` | Admin | 1. Ada Antrean Verifikasi WO + 6 KPI · 2. Antrean Kosong |
| 4 | *(Ekspansi Role)* `coordinator_dashboard` | `/dashboard/` *(Coord)* | Koordinator | 1. Dashboard Koordinator (Antrean WO, Jadwal 7 Hari, Beban Petugas, Reminder 6M/3M/1M) |
| 5 | `templates/dashboard/staff_dashboard.html` | `/dashboard/` | Petugas | 1. Tugas Aktif Desktop · 2. Mobile (`390px`) · 3. Belum Ada Profil Petugas |
| 6 | `templates/dashboard/customer_dashboard.html` | `/dashboard/` | Warga | 1. Empty State · 2. Pending Banner · 3. Rejected Banner · 4. Verified Active · 5. Mobile (`390px`) |
| 7 | `templates/dashboard/index.html` | *(Legacy)* | — | 1. Frame Arsip Referensi bertanda `[LEGACY]` |
| 8 | `templates/core/house_list.html` | `/rumah/` | Admin, Coord | 1. Daftar Rumah + Filter Status Verifikasi · 2. Empty State |
| 9 | `templates/core/house_detail.html` | `/rumah/<pk>/` | Admin, Coord, Warga | 1. View Admin (`PENDING` bar Verifikasi) · 2. View Warga · 3. `REJECTED` State |
| 10 | `templates/core/house_form.html` | `/rumah/tambah/` & `/edit/` | Admin, Warga | 1. Mode Admin (3 section penuh) · 2. Mode Warga Mandiri (tanpa status/koordinat admin) |
| 11 | `templates/core/septictank_form.html` | `/rumah/<pk>/septic-tank/...` | Admin, Warga | 1. Form Tambah / Edit Tangki Septik |
| 12 | `templates/core/audit_log_list.html` | `/audit-log/` | Admin | 1. Tabel Audit Log + 4 Filter + Pagination |
| 13 | `templates/employees/employee_list.html` | `/petugas/` | Admin, Coord | 1. Daftar Petugas + Stat Badges (`V / M / D / T`) |
| 14 | `templates/employees/employee_form.html` | `/petugas/tambah/` & `/edit/` | Admin | 1. Mode Tambah (Akun + Profil) · 2. Mode Edit Profil |
| 15 | `templates/billing/plan_list.html` | `/paket/` | Admin | 1. Daftar Paket Layanan (cth. `REGULER-01` Rp360.000 / 36 bln) |
| 16 | `templates/billing/plan_form.html` | `/paket/tambah/` & `/edit/` | Admin | 1. Form Tambah / Edit Paket |
| 17 | `templates/billing/period_list.html` | `/periode/` | Admin | 1. Daftar Periode Layanan + Filter Status Bayar & Layanan |
| 18 | `templates/billing/period_detail.html` | `/periode/<pk>/` | Admin | 1. 4 KPI + Progress Bar + Info + Tabel 36 Invoice |
| 19 | `templates/billing/period_form.html` | `/periode/buat/` | Admin | 1. Form Buat Periode (auto-generate 36 invoice) |
| 20 | `templates/billing/invoice_list.html` | `/invoice/` | Admin | 1. Daftar Invoice + Filter Status & Bulan |
| 21 | `templates/billing/invoice_detail.html` | `/invoice/<pk>/` | Admin, Warga | 1. Detail Invoice (`UNPAID/PAID/OVERDUE`) + Riwayat Pembayaran |
| 22 | `templates/billing/payment_list.html` | `/pembayaran/` | Admin | 1. Antrean Verifikasi + Preview Bukti (Lightbox) + Modal Tolak |
| 23 | `templates/billing/payment_form.html` | `/invoice/<pk>/bayar/` | Admin | 1. Form Catat Pembayaran Admin per Invoice |
| 24 | `templates/billing/user_payment_form.html` | `/pembayaran/mandiri/` | Warga | 1. Desktop (Kalkulator Paket + Dropzone Bukti) · 2. Mobile (`390px`) |
| 25 | `templates/scheduling/schedule_list.html` | `/jadwal/` | Admin, Coord, Petugas | 1. Admin Split 2-Kolom (Jadwal 7 Hari + Form Periode Inline) · 2. Petugas Full Table |
| 26 | `templates/scheduling/schedule_detail.html` | `/jadwal/<pk>/` | Admin, Coord, Petugas | 1. Detail Jadwal + WO Terhubung / Empty WO CTA |
| 27 | `templates/scheduling/schedule_form.html` | `/jadwal/buat/` | Admin, Coord | 1. Form Buat Jadwal Sedot Tinja |
| 28 | `templates/scheduling/workorder_list.html` | `/work-order/` | Admin, Coord, Petugas | 1. View Admin/Koordinator · 2. View Petugas (`Pekerjaan Saya`) |
| 29 | `templates/scheduling/workorder_detail.html` | `/work-order/<pk>/` | Admin, Coord, Petugas | 1. `ASSIGNED` · 2. `IN_PROGRESS` (Desktop & Mobile) · 3. `REJECTED` · 4. Admin `SUBMITTED` · 5. `VERIFIED` |
| 30 | `templates/scheduling/workorder_form.html` | `/jadwal/<pk>/work-order/buat/` | Admin, Coord | 1. Form Assign Petugas ke Jadwal |
| 31 | `templates/scheduling/evidence_form.html` | `/work-order/<pk>/bukti/` | Petugas | 1. Form Upload Bukti Terpisah (3 Foto + Signature Pad + GPS) |
| 32 | *(Ekspansi Notif)* `notifications/reminder_list.html` | `/notifikasi/log/` | Admin, Coord | 1. Tabel `ReminderLog` + Filter (`PAYMENT/SERVICE`, 7 Trigger, `SENT/FAILED/PENDING`) + Preview WA + Tombol Kirim Ulang |
| 33 | *(Ekspansi Notif)* `notifications/reminder_settings.html` | `/notifikasi/pengaturan/` | Admin | 1. Pengaturan Trigger H-7/H-1/Due/Overdue & 6M/3M/1M + Editor & Preview Template Pesan WhatsApp |
| 34 | *(Ekspansi Notif)* `notifications/notification_center.html` | `/notifikasi/` | Warga, Petugas, Semua | 1. Pusat Notifikasi Desktop (`1440px`) · 2. Mobile (`390px`) |

---

### 6.2 Detail Spesifikasi Modul Ekspansi Notifikasi (`08 · Modul Notifications & Reminder`)

Desain ini mengimplementasikan antarmuka penuh untuk model `ReminderLog` yang sudah ada di [notifications/models.py](file:///C:/Project%20GIT/Senja%20PSU%20Kukar/notifications/models.py):

- **Model Data yang Terpeta ke UI:**
  - `reminder_type`: `PAYMENT` (*Pengingat Pembayaran*) · `SERVICE` (*Pengingat Layanan Sedot*)
  - `trigger_type`:
    - Pembayaran: `H7` (*H-7 Jatuh Tempo*), `H1` (*H-1 Jatuh Tempo*), `DUE` (*Hari Jatuh Tempo*), `OVERDUE` (*Terlambat Bayar*)
    - Layanan Berkala: `6M` (*6 Bulan Sebelum Jadwal*), `3M` (*3 Bulan Sebelum Jadwal*), `1M` (*1 Bulan Sebelum Jadwal*)
  - `status`: `SENT` (Emerald), `PENDING` (Amber), `FAILED` (Rose)
  - Field tampilan: `recipient_name`, `recipient_phone` (format WA `628...`), `message`, `target_model` & `target_id` (link ke Invoice / Periode / Jadwal), `sent_at`, `created_at`.

1. **Navbar Notification Bell Dropdown (`NotificationBellPopover`)**
   - Ikon lonceng (`bi-bell`) di sisi kanan Top Navbar sebelah User Pill dengan badge angka merah (`--rose-500`) saat ada notifikasi baru.
   - Popover lebar `360px` menampilkan 5 notifikasi terakhir sesuai role:
     - *Admin/Koordinator:* WO baru disubmit (`SUBMITTED`), rumah baru menunggu verifikasi (`PENDING`), bukti bayar masuk, atau log reminder `FAILED`.
     - *Petugas:* Work Order baru ditugaskan (`ASSIGNED`) atau laporan pekerjaan ditolak (`REJECTED` + alasan singkat).
     - *Warga:* Tagihan jatuh tempo (`H7`/`H1`/`OVERDUE`), status verifikasi rumah/pembayaran (`VERIFIED`/`REJECTED`), dan pengingat jadwal penyedotan (`6M`/`3M`/`1M`).

2. **Halaman Log Pengingat WhatsApp (`notifications/reminder_list.html`)**
   - **4 KPI Cards:** `Total Terkirim Hari Ini`, `Berhasil (SENT)` (`emerald`), `Menunggu Antrean (PENDING)` (`amber`), `Gagal Kirim (FAILED)` (`rose`).
   - **Filter Bar:** Search Nama/No. WA, Dropdown Tipe (`PAYMENT` / `SERVICE`), Dropdown Trigger (`H7`, `H1`, `DUE`, `OVERDUE`, `6M`, `3M`, `1M`), Dropdown Status (`SENT`, `PENDING`, `FAILED`), Rentang Tanggal.
   - **Tabel Log:** `Waktu`, `Penerima & No. WA`, `Tipe & Trigger` (badge), `Cuplikan Pesan` (klik buka Modal Preview Bubble WA), `Objek Target` (link ke Invoice/Periode), `Status`, `Aksi` (`Lihat Pesan` / `Kirim Ulang` jika `FAILED`).

3. **Halaman Pengaturan & Template Reminder (`notifications/reminder_settings.html`)**
   - Grid 2 Kolom:
     - **Kiri:** Toggle aktif/nonaktif 7 jadwal trigger (`H7`, `H1`, `DUE`, `OVERDUE`, `6M`, `3M`, `1M`), input nomor WhatsApp Pengirim/Admin (`ADMIN_WHATSAPP_NUMBER`), dan tombol *Jalankan Uji Kirim*.
     - **Kanan:** Editor Template Pesan dengan variabel dinamis (`{nama_kk}`, `{no_invoice}`, `{nominal}`, `{jatuh_tempo}`, `{alamat}`) + **Live Preview Bubble WhatsApp** di sisi bawah/kanan.

4. **Halaman Pusat Notifikasi Pengguna (`notifications/notification_center.html`)**
   - Disediakan untuk **Warga** dan **Petugas** (Desktop `1440px` & Mobile `390px`):
   - Tab Filter: `Semua`, `Belum Dibaca`, `Pembayaran`, `Jadwal & Tugas`.
   - Setiap kartu notifikasi memiliki aksen strip kiri sesuai urgensi (`rose` untuk terlambat/ditolak, `amber` untuk H-1/menunggu, `sky` untuk tugas baru, `emerald` untuk terverifikasi) dan tombol CTA langsung (*Bayar Sekarang*, *Lihat Work Order*, *Perbaiki Data Rumah*).

---

## 7. Detail Alur Interactive Prototype (`09 · Prototype Flows`)

Buat **4 Flow Prototype** di FigCraft agar bisa dipresentasikan live pada sidang/seminar PKL:

1. **Flow 1 — Perjalanan Warga Mandiri (Customer Journey)**
   `Login (Warga)` → `Customer Dashboard (Empty)` → klik *Daftarkan Rumah Mandiri* → `house_form (Warga)` → *Simpan* → `Customer Dashboard (Pending Banner)` → *(simulasi verifikasi)* → `Customer Dashboard (Verified)` → klik *Unggah Bukti Bayar* → `user_payment_form` → *Kirim* → `Customer Dashboard (Riwayat Pembayaran Pending)` + buka `Notifikasi Saya`.
2. **Flow 2 — Verifikasi & Operasional Admin (Admin Journey)**
   `Login (Admin)` → `Admin Dashboard` → klik *Notif Bell* / baris *Antrean Verifikasi WO* → `workorder_detail (SUBMITTED)` → klik *Setujui & Verifikasi* → `Modal Konfirmasi` → `workorder_detail (VERIFIED)`. Cabang menu: `Pembayaran` → `payment_list` → *Preview Bukti (Lightbox)* / *Tolak (Modal Alasan)*; `Penjadwalan > Jadwal` → `schedule_list (2-kolom)` → `workorder_form`; `Sistem > Log Reminder` → `reminder_list`.
3. **Flow 3 — Eksekusi Petugas Lapangan (`390×844` Mobile Journey)**
   `Login (Mobile)` → `Staff Dashboard (Mobile)` → klik *Notif Bell* / tugas `ASSIGNED` → `workorder_detail (ASSIGNED)` → klik *Mulai Pekerjaan* → `workorder_detail (IN_PROGRESS)` → unggah 3 foto + *Ambil GPS* + *Signature Pad* → klik *Kirim Laporan* → `workorder_detail (SUBMITTED)`.
4. **Flow 4 — Monitoring Koordinator & Sistem Notifikasi**
   `Login (Koordinator)` → `Coordinator Dashboard` → klik `Jadwal Lapangan` → `schedule_detail` → `workorder_form (Assign Petugas)` → `reminder_list` → klik *Preview Pesan WA* / *Kirim Ulang (FAILED)*.

---

## 8. Panduan Eksekusi Teknis di FigCraft

Karena FigCraft mendukung orkestrasi penuh via command engine (`figcraft --control 47800`, `figcraft-cli mcp --attach 47800`, dan `figcraft-cli run`), pengerjaan desain dilakukan dengan urutan berikut:

1. **Inisialisasi File & Pages:** Buat file `senja-psu-kukar.figcraft` dengan 10 page (`page.add`, `page.rename`, `page.setBackground`).
2. **Setup Variables & Styles:** Gunakan `variable.createCollection`, `variable.create`, dan `style.create` untuk seluruh token warna `Senja Teal`, tipografi `Inter`, dan bayangan (`shadow/xs`–`lg`).
3. **Komponen & Variants:** Rangkai seluruh layer dengan `Auto Layout` (`layout: vertical|horizontal|grid`, `sizingH`/`sizingV`), lalu konversi menjadi komponen (`component.create`, `component.combineVariants`, `component.addProperty`).
4. **Perakitan 34 Layar + State:** Instansiasi komponen ke dalam artboard `1440×900` dan `390×844`, ikat variabel warna (`variable.bind`), dan tandai frame final dengan `inspect.readyForDev`.
5. **Koneksi Prototype:** Tambahkan navigasi & overlay modal (`proto.interaction.add`, `proto.flow.add`) untuk 4 Flow utama.
6. **Ekspor Aset Laporan Seminar PKL:** Gunakan `figcraft-cli render` / `figcraft-cli export` (PNG `@2x` dan PDF) ke folder `docs/design/exports/` untuk dilampirkan pada dokumen seminar PKL:
   - Lampiran 1: *Color & Typography System Sheet* (`01 · Design System`)
   - Lampiran 2: *Component Library Overview* (`02 · Component Library`)
   - Lampiran 3: *Sitemap & Wireflow 4 Role* (`00 · Cover` & `09 · Prototype Flows`)
   - Lampiran 4: *Hi-Fi Mockup Desktop & Mobile per Modul* (`03` s.d. `08`)

---

## 9. Checklist Pelaksanaan

- [ ] **Tahap 1 — Setup File & Variables:** Membuat `senja-psu-kukar.figcraft`, 10 Page, Variable Collections, serta Paint/Text/Effect Styles.
- [ ] **Tahap 2 — Component Library:** Membangun 16 Master Component & Variants termasuk `NotificationBellPopover`, `SignaturePad`, dan `ModalDialog`.
- [ ] **Tahap 3 — Auth, Shell & Multi-Role Dashboards:** Menyelesaikan Page `03` (Login + 4 Role Shell) dan Page `04` (Admin, Koordinator, Petugas, Warga 4 state, Legacy).
- [ ] **Tahap 4 — Modul Core & Billing:** Menyelesaikan seluruh 5 halaman Core (Page `05`) dan 10 halaman Billing (Page `06`).
- [ ] **Tahap 5 — Modul Scheduling, Petugas & Notifications:** Menyelesaikan 9 halaman Scheduling/Employees (Page `07`) dan 4 halaman/komponen Notifications (Page `08`).
- [ ] **Tahap 6 — Mobile `390px` & Prototype Flows:** Melengkapi seluruh frame mobile prioritas dan menghubungkan 4 Prototype Flow di Page `09`.
- [ ] **Tahap 7 — Verifikasi Cakupan & Ekspor PKL:** Memastikan 30/30 template aktual + 4 cakupan ekspansi lengkap tanpa halaman tertinggal, lalu mengekspor PNG `@2x` / PDF untuk laporan seminar PKL.

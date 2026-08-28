# Gabungkan Masyarakat & Wilayah Menjadi Entitas Rumah Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Menggabungkan entitas terpisah `Customer` (Masyarakat) dan `Area` (Wilayah) ke dalam entitas tunggal `House` (Rumah) sebagai pusat data utama aplikasi Senja PSU Kukar.

**Architecture:** Model `House` diperkaya dengan field data keluarga/pemilik (`head_of_family`, `family_name`, `nik`, `phone`, `email`, `user`) dan field wilayah administratif (`rt`, `rw`, `kelurahan`, `kecamatan`, `kabupaten`, `provinsi`). Seluruh relasi turunan (`SepticTank`, `ServicePeriod`, `Invoice`, `Payment`, `ServiceSchedule`, `WorkOrder`) diselaraskan ke model `House`. Migrasi skema dan migrasi data dijalankan untuk mempertahankan data existing.

**Tech Stack:** Python 3.12 / 3.14, Django 4.2+, SQLite3, Crispy Forms Bootstrap 5, Vanilla CSS / Modern UI.

**Spec:** [docs/superpowers/specs/2026-08-28-gabungkan-masyarakat-wilayah-menjadi-rumah-design.md](file:///c:/Project%20GIT/Senja%20PSU%20Kukar/docs/superpowers/specs/2026-08-28-gabungkan-masyarakat-wilayah-menjadi-rumah-design.md)

## Global Constraints
- Bahasa antarmuka: Bahasa Indonesia.
- Pertahankan fungsionalitas billing (paket tarif, service period 36 bulan, invoice bulanan, payment tracking) dan scheduling (jadwal sedot, work order, bukti layanan).
- Pastikan tidak ada data existing yang hilang saat migrasi.
- Berikan backwards-compatibility untuk URL lama (`/masyarakat/`, `/wilayah/`).

---

### Task 1: Update Model House & Data Migration (Schema & Data Transformation)

**Files:**
- Modify: `core/models.py`
- Modify: `core/admin.py`
- Create: `core/migrations/0002_merge_customer_and_area_into_house.py` (via makemigrations / custom migration)
- Test: `core/tests.py`

**Interfaces:**
- Consumes: Existing database schema `core_customer`, `core_area`, `core_house`.
- Produces: `House` model dengan field `head_of_family`, `family_name`, `nik`, `phone`, `email`, `user`, `address`, `house_number`, `rt`, `rw`, `kelurahan`, `kecamatan`, `kabupaten`, `provinsi`, `latitude`, `longitude`, `status`, `created_at`, `updated_at`.

- [ ] **Step 1: Tulis unit test untuk verifikasi model House baru**
- [ ] **Step 2: Jalankan test untuk memverifikasi kegagalan awal (fail)**
- [ ] **Step 3: Update `core/models.py` dan `core/admin.py`**
- [ ] **Step 4: Generate dan terapkan database migration serta data transformation**
- [ ] **Step 5: Jalankan test dan verifikasi semua test lulus (pass)**

---

### Task 2: Refactor Backend Views & URLs di App `core`

**Files:**
- Modify: `core/views.py`
- Modify: `core/urls.py`
- Modify: `core/management/commands/seed_data.py`
- Test: `core/tests.py`

**Interfaces:**
- Consumes: `House` model baru dari Task 1.
- Produces: `HouseListView`, `HouseDetailView`, `HouseCreateView`, `HouseUpdateView`, serta endpoint compatibility redirect untuk `/masyarakat/` dan `/wilayah/`.

- [ ] **Step 1: Tulis unit test untuk CRUD View Rumah, Filter, dan Legacy URL Redirects**
- [ ] **Step 2: Jalankan test dan verifikasi kegagalan (fail)**
- [ ] **Step 3: Implementasikan views baru di `core/views.py` dan perbarui `core/urls.py`**
- [ ] **Step 4: Perbarui seed script di `core/management/commands/seed_data.py`**
- [ ] **Step 5: Jalankan test dan verifikasi semua test lulus (pass)**

---

### Task 3: Refactor Query & Model Relations di App `billing`, `scheduling`, `dashboard`, `notifications`

**Files:**
- Modify: `dashboard/views.py`
- Modify: `billing/views.py`
- Modify: `billing/services.py`
- Modify: `scheduling/views.py`
- Test: `billing/tests.py`
- Test: `scheduling/tests.py`

**Interfaces:**
- Consumes: `House` model baru dari `core`.
- Produces: Query `select_related('septic_tank__house')` dan pencarian berdasarkan `head_of_family`, `address`, `rt`, `rw`.

- [ ] **Step 1: Tulis test integrasi untuk billing dan scheduling yang mengakses relasi `house`**
- [ ] **Step 2: Jalankan test untuk melihat failure pada query lama**
- [ ] **Step 3: Perbarui query dan service logic di `billing`, `scheduling`, dan `dashboard`**
- [ ] **Step 4: Jalankan test dan pastikan semua lulus (pass)**

---

### Task 4: Refactor Frontend Templates & UI

**Files:**
- Modify: `templates/base.html`
- Modify: `templates/dashboard/index.html`
- Modify: `templates/core/house_list.html`
- Modify: `templates/core/house_form.html`
- Modify: `templates/core/house_detail.html`
- Modify: `templates/core/septictank_form.html`
- Modify: `templates/billing/period_list.html`
- Modify: `templates/billing/period_form.html`
- Modify: `templates/billing/period_detail.html`
- Modify: `templates/billing/invoice_list.html`
- Modify: `templates/billing/invoice_detail.html`
- Modify: `templates/billing/payment_list.html`
- Modify: `templates/billing/payment_form.html`
- Modify: `templates/scheduling/schedule_list.html`
- Modify: `templates/scheduling/schedule_form.html`
- Modify: `templates/scheduling/schedule_detail.html`
- Modify: `templates/scheduling/workorder_list.html`
- Modify: `templates/scheduling/workorder_form.html`
- Modify: `templates/scheduling/workorder_detail.html`

**Interfaces:**
- Consumes: Context data dari seluruh View terintegrasi.
- Produces: Antarmuka pengguna modern yang berpusat pada entitas Rumah.

- [ ] **Step 1: Perbarui navigasi utama di `templates/base.html`**
- [ ] **Step 2: Perbarui dashboard di `templates/dashboard/index.html`**
- [ ] **Step 3: Perbarui template modul `core` (`house_list.html`, `house_form.html`, `house_detail.html`)**
- [ ] **Step 4: Perbarui seluruh template di modul `billing` dan `scheduling`**
- [ ] **Step 5: Verifikasi tampilan UI dan jalankan sanity check pada browser / template engine**

---

### Task 5: Codebase Audit, Verification & Final Testing

**Files:**
- Audit: Seluruh codebase (grep search: `Customer`, `customer`, `Area`, `area`, `Masyarakat`, `Wilayah`)
- Run: `python manage.py test`
- Run: `python manage.py seed_data`
- Run: `python manage.py check`

**Interfaces:**
- Consumes: Seluruh implementasi.
- Produces: Verifikasi bebas error, tidak ada missing reference atau regressions.

- [ ] **Step 1: Jalankan pencarian audit menyeluruh untuk mendeteksi sisa reference lama yang tidak valid**
- [ ] **Step 2: Jalankan full test suite (`python manage.py test`)**
- [ ] **Step 3: Uji ulang seeder (`python manage.py seed_data`)**
- [ ] **Step 4: Verifikasi Django system check (`python manage.py check`)**

import csv
from io import StringIO
from django.http import HttpResponse
from django.utils import timezone


def create_csv_response(filename_prefix, headers, rows):
    """
    Utility helper to create a streaming or buffered CSV HttpResponse with UTF-8 BOM.
    UTF-8 BOM (\xef\xbb\xbf) ensures Microsoft Excel on Windows reads UTF-8 characters cleanly.
    """
    timestamp = timezone.now().strftime('%Y%m%d_%H%M%S')
    filename = f"{filename_prefix}_{timestamp}.csv"

    buffer = StringIO()
    # Write BOM
    buffer.write('\ufeff')
    writer = csv.writer(buffer, delimiter=';', quoting=csv.QUOTE_MINIMAL)
    writer.writerow(headers)

    for row in rows:
        formatted_row = []
        for cell in row:
            if cell is None:
                formatted_row.append('')
            elif isinstance(cell, bool):
                formatted_row.append('Ya' if cell else 'Tidak')
            else:
                formatted_row.append(str(cell))
        writer.writerow(formatted_row)

    response = HttpResponse(buffer.getvalue().encode('utf-8-sig'), content_type='text/csv; charset=utf-8-sig')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


def export_houses_csv(queryset):
    headers = [
        'No',
        'Nama Kepala Keluarga / Pemilik',
        'Nama Keluarga',
        'NIK',
        'No. Telepon / WA',
        'Email',
        'Alamat Lengkap',
        'No. Rumah',
        'RT',
        'RW',
        'Kelurahan',
        'Kecamatan',
        'Kabupaten',
        'Provinsi',
        'Latitude',
        'Longitude',
        'Ada Septic Tank',
        'Kapasitas Tangki (m³)',
        'Jenis Tangki',
        'Kondisi Tangki',
        'Tahun Pembangunan',
        'Penyedotan Terakhir',
        'Status Verifikasi',
        'Status Rumah',
        'Tanggal Pendaftaran',
    ]

    rows = []
    for idx, h in enumerate(queryset, start=1):
        st = getattr(h, 'septic_tank', None)
        rows.append([
            idx,
            h.head_of_family,
            h.family_name,
            f"'{h.nik}" if h.nik else '',
            f"'{h.phone}" if h.phone else '',
            h.email,
            h.address,
            h.house_number,
            h.rt,
            h.rw,
            h.kelurahan,
            h.kecamatan,
            h.kabupaten,
            h.provinsi,
            h.latitude or '',
            h.longitude or '',
            'Ya' if st else 'Tidak',
            st.capacity_m3 if st and st.capacity_m3 else '',
            st.get_tank_type_display() if st else '',
            st.get_condition_display() if st else '',
            st.construction_year if st and st.construction_year else '',
            st.last_service_date.strftime('%d/%m/%Y') if st and st.last_service_date else '',
            h.get_verification_status_display(),
            h.get_status_display(),
            h.created_at.strftime('%d/%m/%Y %H:%M') if h.created_at else '',
        ])

    return create_csv_response('Laporan_Data_Rumah_Warga', headers, rows)


def export_workorders_csv(queryset):
    headers = [
        'No. Work Order',
        'Tanggal Jadwal',
        'Waktu Jadwal',
        'Nama Kepala Keluarga / Warga',
        'NIK Warga',
        'No. Telepon Warga',
        'Alamat Lengkap',
        'RT',
        'RW',
        'Petugas Pelaksana',
        'ID Petugas',
        'Status Pekerjaan',
        'Waktu Mulai',
        'Waktu Selesai',
        'Volume Tinja (m³)',
        'Diverifikasi Oleh',
        'Waktu Verifikasi',
        'Alasan Penolakan',
        'Catatan / Keterangan',
        'Tanggal Dibuat',
    ]

    rows = []
    for wo in queryset:
        schedule = getattr(wo, 'schedule', None)
        period = getattr(schedule, 'service_period', None) if schedule else None
        st = getattr(period, 'septic_tank', None) if period else None
        house = getattr(st, 'house', None) if st else None
        emp = getattr(wo, 'employee', None)

        rows.append([
            wo.wo_number,
            schedule.scheduled_date.strftime('%d/%m/%Y') if schedule and schedule.scheduled_date else '',
            schedule.scheduled_time.strftime('%H:%M') if schedule and schedule.scheduled_time else '',
            house.head_of_family if house else '',
            f"'{house.nik}" if house and house.nik else '',
            f"'{house.phone}" if house and house.phone else '',
            house.address if house else '',
            house.rt if house else '',
            house.rw if house else '',
            emp.name if emp else '',
            emp.employee_code if emp and emp.employee_code else '',
            wo.get_status_display(),
            wo.start_time.strftime('%d/%m/%Y %H:%M') if wo.start_time else '',
            wo.end_time.strftime('%d/%m/%Y %H:%M') if wo.end_time else '',
            wo.volume_m3 if wo.volume_m3 else '',
            wo.verified_by.username if wo.verified_by else '',
            wo.verified_at.strftime('%d/%m/%Y %H:%M') if wo.verified_at else '',
            wo.rejection_reason or '',
            wo.notes or '',
            wo.created_at.strftime('%d/%m/%Y %H:%M') if wo.created_at else '',
        ])

    return create_csv_response('Laporan_Work_Order', headers, rows)


def export_schedules_csv(queryset):
    headers = [
        'No',
        'Tanggal Jadwal',
        'Waktu Jadwal',
        'Nama Kepala Keluarga / Warga',
        'No. Telepon Warga',
        'Alamat Lengkap',
        'RT',
        'RW',
        'Paket Layanan',
        'Status Jadwal',
        'No. Work Order',
        'Petugas Ditugaskan',
        'Catatan',
        'Tanggal Dibuat',
    ]

    rows = []
    for idx, s in enumerate(queryset, start=1):
        period = getattr(s, 'service_period', None)
        st = getattr(period, 'septic_tank', None) if period else None
        house = getattr(st, 'house', None) if st else None
        plan = getattr(period, 'service_plan', None) if period else None
        wo = getattr(s, 'work_order', None)
        emp = getattr(wo, 'employee', None) if wo else None

        rows.append([
            idx,
            s.scheduled_date.strftime('%d/%m/%Y') if s.scheduled_date else '',
            s.scheduled_time.strftime('%H:%M') if s.scheduled_time else '',
            house.head_of_family if house else '',
            f"'{house.phone}" if house and house.phone else '',
            house.address if house else '',
            house.rt if house else '',
            house.rw if house else '',
            plan.plan_name if plan else '',
            s.get_status_display(),
            wo.wo_number if wo else 'Belum Dibuat',
            emp.name if emp else 'Belum Ditugaskan',
            s.notes or '',
            s.created_at.strftime('%d/%m/%Y %H:%M') if s.created_at else '',
        ])

    return create_csv_response('Laporan_Jadwal_Penyedotan', headers, rows)


def export_invoices_csv(queryset):
    headers = [
        'No. Invoice',
        'Nama Kepala Keluarga / Warga',
        'NIK Warga',
        'No. Telepon Warga',
        'Alamat Lengkap',
        'RT',
        'RW',
        'Paket Layanan',
        'Periode Bulan',
        'Jumlah Tagihan (Rp)',
        'Jatuh Tempo',
        'Status Pembayaran',
        'Tanggal Diterbitkan',
    ]

    rows = []
    for inv in queryset:
        period = getattr(inv, 'service_period', None)
        st = getattr(period, 'septic_tank', None) if period else None
        house = getattr(st, 'house', None) if st else None
        plan = getattr(period, 'service_plan', None) if period else None

        rows.append([
            inv.invoice_number,
            house.head_of_family if house else '',
            f"'{house.nik}" if house and house.nik else '',
            f"'{house.phone}" if house and house.phone else '',
            house.address if house else '',
            house.rt if house else '',
            house.rw if house else '',
            plan.plan_name if plan else '',
            inv.period_start.strftime('%B %Y') if inv.period_start else '',
            int(inv.amount),
            inv.due_date.strftime('%d/%m/%Y') if inv.due_date else '',
            inv.get_status_display(),
            inv.created_at.strftime('%d/%m/%Y %H:%M') if inv.created_at else '',
        ])

    return create_csv_response('Laporan_Tagihan_Invoice', headers, rows)


def export_payments_csv(queryset):
    headers = [
        'ID Pembayaran',
        'Waktu Pembayaran',
        'No. Invoice Terkait',
        'Nama Warga / Pemilik',
        'Alamat Lengkap',
        'Paket Layanan',
        'Nominal Dibayar (Rp)',
        'Metode Pembayaran',
        'Nomor Referensi',
        'Status Pembayaran',
        'Diverifikasi Oleh',
        'Alasan Penolakan',
        'Catatan',
    ]

    rows = []
    for p in queryset:
        inv = getattr(p, 'invoice', None)
        period = getattr(inv, 'service_period', None) if inv else None
        st = getattr(period, 'septic_tank', None) if period else None
        house = getattr(st, 'house', None) if st else None
        plan = p.service_plan or (getattr(period, 'service_plan', None) if period else None)

        rows.append([
            str(p.pk),
            p.paid_at.strftime('%d/%m/%Y %H:%M') if p.paid_at else '',
            inv.invoice_number if inv else '',
            house.head_of_family if house else (p.user.username if p.user else ''),
            house.address if house else '',
            plan.plan_name if plan else '',
            int(p.amount),
            p.get_payment_method_display(),
            p.reference_number or '',
            p.get_status_display(),
            p.verified_by or '',
            p.rejection_reason or '',
            p.notes or '',
        ])

    return create_csv_response('Laporan_Riwayat_Pembayaran', headers, rows)


def export_employees_csv(queryset):
    headers = [
        'ID Petugas',
        'Nama Petugas',
        'Username Akun',
        'No. Telepon',
        'Jabatan',
        'Status Akun',
        'Total WO Ditugaskan',
        'WO Selesai Terverifikasi',
        'WO Menunggu Verifikasi',
        'WO Ditolak',
        'Tanggal Bergabung',
    ]

    rows = []
    for e in queryset:
        user = getattr(e, 'user', None)
        rows.append([
            e.employee_code or '',
            e.name,
            user.username if user else '',
            f"'{e.phone}" if e.phone else '',
            e.get_employee_role_display(),
            e.get_status_display(),
            getattr(e, 'total_wo', e.work_orders.count()),
            getattr(e, 'verified_wo', e.work_orders.filter(status='VERIFIED').count()),
            getattr(e, 'submitted_wo', e.work_orders.filter(status='SUBMITTED').count()),
            getattr(e, 'rejected_wo', e.work_orders.filter(status='REJECTED').count()),
            e.created_at.strftime('%d/%m/%Y') if e.created_at else '',
        ])

    return create_csv_response('Laporan_Data_Petugas', headers, rows)


def export_audit_logs_csv(queryset):
    headers = [
        'Waktu Kejadian',
        'Pengguna',
        'Role Pengguna',
        'Aksi Aktivitas',
        'Tipe Objek',
        'ID Objek',
        'IP Address',
        'Deskripsi Rincian',
    ]

    rows = []
    for log in queryset:
        u = log.user
        rows.append([
            log.created_at.strftime('%d/%m/%Y %H:%M:%S') if log.created_at else '',
            u.username if u else 'System / Anonim',
            u.get_role_display() if u else '',
            log.get_action_display(),
            log.object_type,
            log.object_id,
            log.ip_address or '',
            log.details or '',
        ])

    return create_csv_response('Laporan_Audit_Log', headers, rows)

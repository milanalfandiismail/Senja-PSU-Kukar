"""
Management command untuk seed data awal sistem Senja PSU Kukar dengan Role (RBAC) dan Verifikasi Bukti.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import date, time
from dateutil.relativedelta import relativedelta
from decimal import Decimal

User = get_user_model()

class Command(BaseCommand):
    help = 'Seed data awal untuk pilot project Senja PSU Kukar dengan RBAC'

    def handle(self, *args, **options):
        self.stdout.write('[*] Menghapus data lama...\n')
        
        # Import models
        from core.models import House, SepticTank, AuditLog
        from employees.models import Employee
        from billing.models import ServicePlan, ServicePeriod, Invoice, Payment
        from scheduling.models import ServiceSchedule, WorkOrder, ServiceEvidence

        # Truncate all tables for a clean seed
        Payment.objects.all().delete()
        Invoice.objects.all().delete()
        ServiceEvidence.objects.all().delete()
        WorkOrder.objects.all().delete()
        ServiceSchedule.objects.all().delete()
        ServicePeriod.objects.all().delete()
        SepticTank.objects.all().delete()
        House.objects.all().delete()
        Employee.objects.all().delete()
        AuditLog.objects.all().delete()
        User.objects.all().delete()
        ServicePlan.objects.all().delete()

        self.stdout.write('[*] Memulai seed data...\n')

        # 1. Service Plan
        plan = ServicePlan.objects.create(
            plan_code='REGULER-01',
            plan_name='Sedot Tinja Reguler',
            total_amount=Decimal('360000'),
            service_interval=3,
            service_interval_unit='YEAR',
            payment_period=36,
            payment_frequency='MONTHLY',
            status='ACTIVE',
        )
        self.stdout.write(f'  [OK] ServicePlan: {plan.plan_name}')

        # 2. Admin User
        admin_user = User.objects.create(
            username='admin',
            email='admin@senjapsu.go.id',
            first_name='Administrator',
            last_name='Sistem',
            role='ADMIN',
            is_staff=True,
            is_superuser=True,
        )
        admin_user.set_password('admin123')
        admin_user.save()
        self.stdout.write('  [OK] Admin User: admin / admin123')

        # 3. Staff Users & Employees
        petugas1_user = User.objects.create(
            username='petugas1',
            email='sutrisno@senjapsu.go.id',
            first_name='Sutrisno',
            last_name='Lapangan',
            role='EMPLOYEE',
            is_staff=True,
        )
        petugas1_user.set_password('petugas123')
        petugas1_user.save()

        emp_sutrisno = Employee.objects.create(
            employee_code='EMP-001',
            name='Sutrisno',
            phone='08111111111',
            employee_role='FIELD',
            status='ACTIVE',
            user=petugas1_user
        )
        self.stdout.write('  [OK] Staff/Employee 1: petugas1 / petugas123 (Sutrisno)')

        # Hendra (petugas2)
        petugas2_user = User.objects.create(
            username='petugas2',
            email='hendra@senjapsu.go.id',
            first_name='Hendra',
            last_name='Wijaya',
            role='EMPLOYEE',
            is_staff=True,
        )
        petugas2_user.set_password('petugas123')
        petugas2_user.save()

        emp_hendra = Employee.objects.create(
            employee_code='EMP-002',
            name='Hendra Wijaya',
            phone='08122222222',
            employee_role='FIELD',
            status='ACTIVE',
            user=petugas2_user
        )
        self.stdout.write('  [OK] Staff/Employee 2: petugas2 / petugas123 (Hendra Wijaya)')

        # 4. Warga User & Houses
        warga1_user = User.objects.create(
            username='warga1',
            email='budi@email.com',
            first_name='Budi',
            last_name='Santoso',
            role='CUSTOMER',
        )
        warga1_user.set_password('warga123')
        warga1_user.save()

        # Budi Santoso (VERIFIED WO)
        house_budi = House.objects.create(
            nik='6401012001010001',
            head_of_family='Budi Santoso',
            family_name='Keluarga Budi Santoso',
            phone='08123456789',
            email='budi@email.com',
            address='Jl. Melati No. 10',
            house_number='10',
            rt='01',
            rw='01',
            kelurahan='Kelurahan Panji',
            kecamatan='Tenggarong',
            kabupaten='Kutai Kartanegara',
            provinsi='Kalimantan Timur',
            status='ACTIVE',
            user=warga1_user
        )
        st_budi = SepticTank.objects.create(
            house=house_budi,
            capacity_m3=Decimal('3.00'),
            tank_type='CONVENTIONAL',
            condition='GOOD',
            construction_year=2020
        )
        period_budi = ServicePeriod.objects.create(
            septic_tank=st_budi, service_plan=plan,
            start_date=date.today() - relativedelta(months=6),
            end_date=date.today() + relativedelta(months=30) - relativedelta(days=1),
            service_due_date=date.today() + relativedelta(months=30),
            total_amount=plan.total_amount, paid_amount=Decimal('0'), remaining_amount=plan.total_amount,
            payment_status='UNPAID', service_status='COMPLETED'
        )
        # Generate invoices & simulate payment of 6 months
        from billing.services import generate_invoices, process_payment
        generate_invoices(period_budi)
        for inv in Invoice.objects.filter(service_period=period_budi).order_by('period_start')[:6]:
            process_payment(invoice=inv, amount=inv.amount, method='CASH', reference='SEED-DATA', verified_by='Sistem')

        # Create VERIFIED Work Order for Budi Santoso
        sched_budi = ServiceSchedule.objects.create(
            service_period=period_budi,
            scheduled_date=date.today() - relativedelta(months=1),
            scheduled_time=time(9, 0),
            status='COMPLETED',
            notes='Penyedotan rutin selesai.'
        )
        wo_budi = WorkOrder.objects.create(
            schedule=sched_budi, employee=emp_sutrisno, wo_number='WO-BUDI-01',
            start_time=timezone.now() - relativedelta(months=1),
            end_time=timezone.now() - relativedelta(months=1),
            submitted_at=timezone.now() - relativedelta(months=1),
            verified_at=timezone.now() - relativedelta(months=1),
            verified_by=admin_user,
            status='VERIFIED',
            volume_m3=Decimal('3.00'),
            notes='Pekerjaan disetujui oleh admin.'
        )
        st_budi.last_service_date = date.today() - relativedelta(months=1)
        st_budi.save(update_fields=['last_service_date'])
        
        # Create ServiceEvidence mock
        ServiceEvidence.objects.create(
            work_order=wo_budi,
            photo_before='evidence/before/sample_before.jpg',
            photo_during='evidence/during/sample_during.jpg',
            photo_after='evidence/after/sample_after.jpg',
            notes='Lancar jaya.'
        )
        self.stdout.write('  [OK] Warga/House 1: warga1 / warga123 (Budi Santoso - VERIFIED WO)')

        # Sari Dewi (SUBMITTED / Menunggu Verifikasi)
        warga2_user = User.objects.create(
            username='warga2',
            email='sari@email.com',
            first_name='Sari',
            last_name='Dewi',
            role='CUSTOMER',
        )
        warga2_user.set_password('warga123')
        warga2_user.save()

        house_sari = House.objects.create(
            nik='6401012001010002',
            head_of_family='Sari Dewi',
            family_name='Keluarga Sari Dewi',
            phone='08234567890',
            address='Jl. Mawar No. 5',
            house_number='5',
            rt='01',
            rw='01',
            kelurahan='Kelurahan Panji',
            kecamatan='Tenggarong',
            kabupaten='Kutai Kartanegara',
            provinsi='Kalimantan Timur',
            status='ACTIVE',
            user=warga2_user
        )
        st_sari = SepticTank.objects.create(
            house=house_sari, capacity_m3=Decimal('3.00'), tank_type='CONVENTIONAL', condition='GOOD', construction_year=2021
        )
        period_sari = ServicePeriod.objects.create(
            septic_tank=st_sari, service_plan=plan,
            start_date=date.today(),
            end_date=date.today() + relativedelta(months=36) - relativedelta(days=1),
            service_due_date=date.today() + relativedelta(months=36),
            total_amount=plan.total_amount, paid_amount=Decimal('0'), remaining_amount=plan.total_amount,
            payment_status='UNPAID', service_status='ASSIGNED'
        )
        generate_invoices(period_sari)
        sched_sari = ServiceSchedule.objects.create(
            service_period=period_sari, scheduled_date=date.today(), status='SCHEDULED'
        )
        wo_sari = WorkOrder.objects.create(
            schedule=sched_sari, employee=emp_sutrisno, wo_number='WO-SARI-02',
            start_time=timezone.now(),
            submitted_at=timezone.now(),
            status='SUBMITTED',
            volume_m3=Decimal('3.00'),
            notes='Penyedotan selesai. Menunggu verifikasi admin.'
        )
        ServiceEvidence.objects.create(
            work_order=wo_sari,
            photo_before='evidence/before/sample_before.jpg',
            photo_during='evidence/during/sample_during.jpg',
            photo_after='evidence/after/sample_after.jpg',
            notes='Selesai.'
        )
        self.stdout.write('  [OK] Warga/House 2: warga2 / warga123 (Sari Dewi - SUBMITTED WO)')

        # Ahmad Fauzi (IN_PROGRESS)
        warga3_user = User.objects.create(
            username='warga3',
            email='ahmad@email.com',
            first_name='Ahmad',
            last_name='Fauzi',
            role='CUSTOMER',
        )
        warga3_user.set_password('warga123')
        warga3_user.save()

        house_ahmad = House.objects.create(
            nik='6401012001010003',
            head_of_family='Ahmad Fauzi',
            family_name='Keluarga Ahmad Fauzi',
            phone='08345678901',
            address='Jl. Kenanga No. 22',
            house_number='22',
            rt='02',
            rw='01',
            kelurahan='Kelurahan Panji',
            kecamatan='Tenggarong',
            kabupaten='Kutai Kartanegara',
            provinsi='Kalimantan Timur',
            status='ACTIVE',
            user=warga3_user
        )
        st_ahmad = SepticTank.objects.create(
            house=house_ahmad, capacity_m3=Decimal('3.00'), tank_type='CONVENTIONAL', condition='GOOD', construction_year=2021
        )
        period_ahmad = ServicePeriod.objects.create(
            septic_tank=st_ahmad, service_plan=plan,
            start_date=date.today(),
            end_date=date.today() + relativedelta(months=36) - relativedelta(days=1),
            service_due_date=date.today() + relativedelta(months=36),
            total_amount=plan.total_amount, paid_amount=Decimal('0'), remaining_amount=plan.total_amount,
            payment_status='UNPAID', service_status='IN_PROGRESS'
        )
        generate_invoices(period_ahmad)
        sched_ahmad = ServiceSchedule.objects.create(
            service_period=period_ahmad, scheduled_date=date.today(), status='SCHEDULED'
        )
        WorkOrder.objects.create(
            schedule=sched_ahmad, employee=emp_sutrisno, wo_number='WO-AHMAD-03',
            start_time=timezone.now(),
            status='IN_PROGRESS'
        )
        self.stdout.write('  [OK] Warga/House 3: warga3 / warga123 (Ahmad Fauzi - IN_PROGRESS WO)')

        # Nurhalimah (ASSIGNED)
        warga4_user = User.objects.create(
            username='warga4',
            email='nur@email.com',
            first_name='Nur',
            last_name='Halimah',
            role='CUSTOMER',
        )
        warga4_user.set_password('warga123')
        warga4_user.save()

        house_nur = House.objects.create(
            nik='6401012001010004',
            head_of_family='Nurhalimah',
            family_name='Keluarga Nurhalimah',
            phone='08456789012',
            address='Jl. Dahlia No. 7',
            house_number='7',
            rt='03',
            rw='02',
            kelurahan='Kelurahan Panji',
            kecamatan='Tenggarong',
            kabupaten='Kutai Kartanegara',
            provinsi='Kalimantan Timur',
            status='ACTIVE',
            user=warga4_user
        )
        st_nur = SepticTank.objects.create(
            house=house_nur, capacity_m3=Decimal('3.00'), tank_type='CONVENTIONAL', condition='GOOD', construction_year=2022
        )
        period_nur = ServicePeriod.objects.create(
            septic_tank=st_nur, service_plan=plan,
            start_date=date.today(),
            end_date=date.today() + relativedelta(months=36) - relativedelta(days=1),
            service_due_date=date.today() + relativedelta(months=36),
            total_amount=plan.total_amount, paid_amount=Decimal('0'), remaining_amount=plan.total_amount,
            payment_status='UNPAID', service_status='UPCOMING'
        )
        generate_invoices(period_nur)
        sched_nur = ServiceSchedule.objects.create(
            service_period=period_nur, scheduled_date=date.today() + relativedelta(days=2), status='SCHEDULED'
        )
        WorkOrder.objects.create(
            schedule=sched_nur, employee=emp_sutrisno, wo_number='WO-NUR-04',
            status='ASSIGNED'
        )
        self.stdout.write('  [OK] Warga/House 4: warga4 / warga123 (Nurhalimah - ASSIGNED WO)')

        # Update service statuses & overdue invoices
        from billing.services import update_all_service_statuses, update_overdue_invoices
        update_overdue_invoices()
        update_all_service_statuses()

        self.stdout.write('\n Seed data selesai!')
        self.stdout.write(' Login Kredensial Demo:')
        self.stdout.write(' 1. Admin   : admin / admin123')
        self.stdout.write(' 2. Petugas : petugas1 / petugas123 (Sutrisno)')
        self.stdout.write(' 3. Warga   : warga1 / warga123 (Budi Santoso)')
        self.stdout.write(' Buka: http://127.0.0.1:8000/')

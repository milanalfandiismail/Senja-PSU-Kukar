"""
Management command untuk seed data awal sistem Senja PSU Kukar.
Membuat: ServicePlan default, Employees, House, SepticTank, dan ServicePeriod (termasuk status selesai disedot).
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import date
from dateutil.relativedelta import relativedelta
from decimal import Decimal

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed data awal untuk pilot project Senja PSU Kukar'

    def handle(self, *args, **options):
        self.stdout.write('[*] Memulai seed data...\n')

        #  1. Service Plan 
        from billing.models import ServicePlan
        plan, created = ServicePlan.objects.get_or_create(
            plan_code='REGULER-01',
            defaults={
                'plan_name': 'Sedot Tinja Reguler',
                'total_amount': Decimal('360000'),
                'service_interval': 3,
                'service_interval_unit': 'YEAR',
                'payment_period': 36,
                'payment_frequency': 'MONTHLY',
                'status': 'ACTIVE',
            }
        )
        if created:
            self.stdout.write(f'  [OK] ServicePlan: {plan.plan_name} -- Rp{plan.total_amount:,.0f} ({plan.monthly_amount:,.0f}/bln)')
        else:
            self.stdout.write(f'  [--] ServicePlan sudah ada: {plan.plan_name}')

        #  2. Admin User 
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@senjapsu.go.id',
                'first_name': 'Administrator',
                'last_name': 'Sistem',
                'role': 'ADMIN',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write('   Admin user: admin / admin123')
        else:
            self.stdout.write('    Admin user sudah ada')

        #  3. Employees (Seeded early so we can assign completed services)
        from employees.models import Employee
        employees_data = [
            {'name': 'Sutrisno', 'phone': '08111111111', 'role': 'FIELD'},
            {'name': 'Hendra Wijaya', 'phone': '08122222222', 'role': 'FIELD'},
            {'name': 'Rizky Koordinator', 'phone': '08133333333', 'role': 'COORDINATOR'},
        ]
        for e in employees_data:
            emp, created = Employee.objects.get_or_create(
                name=e['name'],
                defaults={'phone': e['phone'], 'employee_role': e['role'], 'status': 'ACTIVE'}
            )
            if created:
                self.stdout.write(f'   Employee: {emp.name} ({emp.get_employee_role_display()})')

        # Retrieve a field employee for completed tasks
        field_employee = Employee.objects.filter(employee_role='FIELD').first()

        #  4. Houses & SepticTanks 
        from core.models import House, SepticTank
        from billing.models import ServicePeriod
        from billing.services import generate_invoices

        sample_houses = [
            {
                'nik': '6401012001010001', 'head_of_family': 'Budi Santoso', 'phone': '08123456789', 'email': 'budi@email.com',
                'address': 'Jl. Melati No. 10', 'house_number': '10', 'rt': '01', 'rw': '01', 'kelurahan': 'Kelurahan Panji',
                'start_offset': -6, 'completed_service': True
            },  # Mulai 6 bulan lalu, SUDAH DISEDOT 1 bulan lalu
            {
                'nik': '6401012001010002', 'head_of_family': 'Sari Dewi', 'phone': '08234567890', 'email': '',
                'address': 'Jl. Mawar No. 5', 'house_number': '5', 'rt': '01', 'rw': '01', 'kelurahan': 'Kelurahan Panji',
                'start_offset': 0
            },
            {
                'nik': '6401012001010003', 'head_of_family': 'Ahmad Fauzi', 'phone': '08345678901', 'email': '',
                'address': 'Jl. Kenanga No. 22', 'house_number': '22', 'rt': '02', 'rw': '01', 'kelurahan': 'Kelurahan Panji',
                'start_offset': -24
            },  # mulai 24 bulan lalu  bayar 24/36
            {
                'nik': '6401012001010004', 'head_of_family': 'Nurhalimah', 'phone': '08456789012', 'email': '',
                'address': 'Jl. Dahlia No. 7', 'house_number': '7', 'rt': '03', 'rw': '02', 'kelurahan': 'Kelurahan Panji',
                'start_offset': 0
            },
            {
                'nik': '6401012001010005', 'head_of_family': 'Rudi Hermanto', 'phone': '08567890123', 'email': '',
                'address': 'Jl. Flamboyan No. 15', 'house_number': '15', 'rt': '01', 'rw': '02', 'kelurahan': 'Kelurahan Panji',
                'start_offset': 0
            },
        ]

        for data in sample_houses:
            house, created = House.objects.get_or_create(
                nik=data['nik'],
                defaults={
                    'head_of_family': data['head_of_family'],
                    'family_name': f"Keluarga {data['head_of_family']}",
                    'phone': data['phone'],
                    'email': data['email'],
                    'address': data['address'],
                    'house_number': data['house_number'],
                    'rt': data['rt'],
                    'rw': data['rw'],
                    'kelurahan': data['kelurahan'],
                    'kecamatan': 'Tenggarong',
                    'kabupaten': 'Kutai Kartanegara',
                    'provinsi': 'Kalimantan Timur',
                    'status': 'ACTIVE',
                }
            )
            if not created:
                self.stdout.write(f'    Rumah/Warga sudah ada: {house.head_of_family}')
                continue

            st, _ = SepticTank.objects.get_or_create(
                house=house,
                defaults={
                    'capacity_m3': Decimal('3.00'),
                    'tank_type': 'CONVENTIONAL',
                    'condition': 'GOOD',
                    'construction_year': 2020,
                }
            )

            # Buat ServicePeriod
            offset = data['start_offset']  # bulan
            start_date = date.today().replace(day=1) + relativedelta(months=offset)
            end_date = start_date + relativedelta(months=36) - relativedelta(days=1)
            service_due = end_date + relativedelta(months=1)

            period = ServicePeriod.objects.create(
                septic_tank=st,
                service_plan=plan,
                start_date=start_date,
                end_date=end_date,
                service_due_date=service_due,
                total_amount=plan.total_amount,
                paid_amount=Decimal('0'),
                remaining_amount=plan.total_amount,
                payment_status='UNPAID',
                service_status='UPCOMING',
            )
            invoices = generate_invoices(period)

            # Simulasi pembayaran sesuai bulan yang sudah lewat
            if offset < 0:
                paid_months = abs(offset)
                from billing.models import Invoice
                from billing.services import process_payment
                to_pay = Invoice.objects.filter(
                    service_period=period
                ).order_by('period_start')[:paid_months]
                for inv in to_pay:
                    process_payment(
                        invoice=inv,
                        amount=inv.amount,
                        method='CASH',
                        reference='SEED-DATA',
                        verified_by='Sistem',
                    )

            # Simulasi penyedotan selesai
            if data.get('completed_service'):
                from scheduling.models import ServiceSchedule, WorkOrder
                
                # Buat jadwal penyedotan 1 bulan lalu
                sched_date = date.today() - relativedelta(months=1)
                schedule = ServiceSchedule.objects.create(
                    service_period=period,
                    scheduled_date=sched_date,
                    scheduled_time=timezone.now().time(),
                    status='COMPLETED',
                    notes='Penyedotan rutin terjadwal.'
                )

                # Buat Work Order Selesai
                WorkOrder.objects.create(
                    schedule=schedule,
                    employee=field_employee,
                    wo_number='WO-' + data['nik'][-6:] + '-01',
                    start_time=timezone.now() - relativedelta(months=1),
                    end_time=timezone.now() - relativedelta(months=1),
                    status='COMPLETED',
                    volume_m3=Decimal('3.00'),
                    notes='Penyedotan selesai tanpa kendala lapangan.'
                )

                # Update septic tank
                st.last_service_date = sched_date
                st.save(update_fields=['last_service_date'])

                # Update status periode
                period.service_status = 'COMPLETED'
                period.save(update_fields=['service_status'])

            self.stdout.write(f'   Rumah: {house.head_of_family} | Periode: {start_date.strftime("%b %Y")}  {end_date.strftime("%b %Y")} | {len(invoices)} invoice dibuat' + (' [SUDAH DISEDOT]' if data.get('completed_service') else ''))

        # Update service statuses
        from billing.services import update_all_service_statuses, update_overdue_invoices
        update_overdue_invoices()
        update_all_service_statuses()

        self.stdout.write('\n Seed data selesai!')
        self.stdout.write(' Login: admin / admin123')
        self.stdout.write(' Buka: http://127.0.0.1:8000/')

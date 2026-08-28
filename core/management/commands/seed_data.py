"""
Management command untuk seed data awal sistem Senja PSU Kukar.
Membuat: ServicePlan default, Area, Customer dummy, House, SepticTank, dan ServicePeriod.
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

        #  2. Area 
        from core.models import Area
        areas_data = [
            {'kelurahan': 'Kelurahan Panji', 'rt': '01', 'rw': '01'},
            {'kelurahan': 'Kelurahan Panji', 'rt': '02', 'rw': '01'},
            {'kelurahan': 'Kelurahan Panji', 'rt': '03', 'rw': '02'},
            {'kelurahan': 'Kelurahan Panji', 'rt': '01', 'rw': '02'},
        ]
        areas = []
        for a in areas_data:
            obj, created = Area.objects.get_or_create(
                kelurahan=a['kelurahan'], rt=a['rt'], rw=a['rw'],
                defaults={'status': 'ACTIVE'}
            )
            areas.append(obj)
            if created:
                self.stdout.write(f'   Area: {obj}')

        #  3. Admin User 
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

        #  4. Customers & Houses & SepticTanks 
        from core.models import Customer, House, SepticTank
        from billing.models import ServicePeriod
        from billing.services import generate_invoices

        sample_customers = [
            {'nik': '6401012001010001', 'name': 'Budi Santoso', 'phone': '08123456789', 'email': 'budi@email.com',
             'address': 'Jl. Melati No. 10', 'house_number': '10', 'area': areas[0],
             'start_offset': -6},  # mulai 6 bulan lalu  DUE_SOON dalam waktu dekat
            {'nik': '6401012001010002', 'name': 'Sari Dewi', 'phone': '08234567890', 'email': '',
             'address': 'Jl. Mawar No. 5', 'house_number': '5', 'area': areas[0],
             'start_offset': 0},
            {'nik': '6401012001010003', 'name': 'Ahmad Fauzi', 'phone': '08345678901', 'email': '',
             'address': 'Jl. Kenanga No. 22', 'house_number': '22', 'area': areas[1],
             'start_offset': -24},  # mulai 24 bulan lalu  bayar 24/36
            {'nik': '6401012001010004', 'name': 'Nurhalimah', 'phone': '08456789012', 'email': '',
             'address': 'Jl. Dahlia No. 7', 'house_number': '7', 'area': areas[2],
             'start_offset': 0},
            {'nik': '6401012001010005', 'name': 'Rudi Hermanto', 'phone': '08567890123', 'email': '',
             'address': 'Jl. Flamboyan No. 15', 'house_number': '15', 'area': areas[3],
             'start_offset': 0},
        ]

        for data in sample_customers:
            customer, created = Customer.objects.get_or_create(
                nik=data['nik'],
                defaults={
                    'name': data['name'],
                    'phone': data['phone'],
                    'email': data['email'],
                    'status': 'ACTIVE',
                }
            )
            if not created:
                self.stdout.write(f'    Customer sudah ada: {customer.name}')
                continue

            house, _ = House.objects.get_or_create(
                customer=customer,
                area=data['area'],
                defaults={
                    'house_number': data['house_number'],
                    'address': data['address'],
                    'head_of_family': customer.name,
                    'family_name': f"Keluarga {customer.name}",
                    'nik': customer.nik,
                    'phone': customer.phone,
                    'email': customer.email,
                    'rt': data['area'].rt,
                    'rw': data['area'].rw,
                    'kelurahan': data['area'].kelurahan,
                    'status': 'ACTIVE',
                }
            )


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

            self.stdout.write(f'   Customer: {customer.name} | Periode: {start_date.strftime("%b %Y")}  {end_date.strftime("%b %Y")} | {len(invoices)} invoice dibuat')

        #  5. Employee 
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

        # Update service statuses
        from billing.services import update_all_service_statuses, update_overdue_invoices
        update_overdue_invoices()
        update_all_service_statuses()

        self.stdout.write('\n Seed data selesai!')
        self.stdout.write(' Login: admin / admin123')
        self.stdout.write(' Buka: http://127.0.0.1:8000/')


from django.test import TestCase, Client
from django.urls import reverse
from core.models import User, House, SepticTank, AuditLog
from scheduling.models import ServiceSchedule, WorkOrder
from billing.models import ServicePlan, ServicePeriod, Invoice, Payment
from employees.models import Employee
from decimal import Decimal
from django.utils import timezone
import datetime

# Patch Django's Context.__copy__ for Python 3.14 compatibility
from django.template.context import Context
def patched_copy(self):
    new_context = Context()
    new_context.dicts = self.dicts[:]
    return new_context
Context.__copy__ = patched_copy


class ReportsPermissionAndExportTests(TestCase):
    def setUp(self):
        self.client = Client()

        # Users
        self.admin = User.objects.create_user(username='admin_test', password='password123', role='ADMIN')
        self.staff_user = User.objects.create_user(username='petugas_test', password='password123', role='EMPLOYEE')
        self.employee = Employee.objects.create(
            user=self.staff_user,
            name='Petugas Lapangan Test',
            employee_code='PET-001',
            phone='08123456789',
            employee_role='FIELD',
            status='ACTIVE'
        )
        self.customer = User.objects.create_user(username='warga_test', password='password123', role='CUSTOMER')

        # Sample data
        self.house = House.objects.create(
            head_of_family='Pak Budi Test',
            nik='6401011111110001',
            phone='081299998888',
            address='Jl. Tenggarong No. 12',
            rt='01',
            rw='02',
            kelurahan='Kelurahan Panji',
            kecamatan='Tenggarong',
            kabupaten='Kutai Kartanegara',
            provinsi='Kalimantan Timur',
            verification_status='VERIFIED',
            status='ACTIVE'
        )

        self.septic_tank = SepticTank.objects.create(
            house=self.house,
            capacity_m3=Decimal('3.50'),
            tank_type='CONVENTIONAL',
            condition='GOOD',
            construction_year=2020
        )

        self.plan = ServicePlan.objects.create(
            plan_code='REG-01',
            plan_name='Paket Sedot Tinja Reguler',
            total_amount=Decimal('360000'),
            service_interval=3,
            payment_period=36,
            status='ACTIVE'
        )

        today = timezone.now().date()
        self.period = ServicePeriod.objects.create(
            septic_tank=self.septic_tank,
            service_plan=self.plan,
            start_date=today,
            end_date=today + datetime.timedelta(days=1095),
            service_due_date=today + datetime.timedelta(days=1125),
            total_amount=Decimal('360000'),
            paid_amount=Decimal('10000'),
            remaining_amount=Decimal('350000'),
            payment_status='PARTIAL',
            service_status='UPCOMING'
        )

        self.schedule = ServiceSchedule.objects.create(
            service_period=self.period,
            scheduled_date=today,
            status='SCHEDULED',
            notes='Jadwal penyedotan rutin'
        )

        self.workorder = WorkOrder.objects.create(
            schedule=self.schedule,
            employee=self.employee,
            wo_number='WO-99999',
            status='ASSIGNED'
        )

        self.invoice = Invoice.objects.create(
            service_period=self.period,
            invoice_number='INV-202608-0001',
            period_start=today,
            period_end=today + datetime.timedelta(days=30),
            amount=Decimal('10000'),
            due_date=today + datetime.timedelta(days=10),
            status='PAID'
        )

        self.payment = Payment.objects.create(
            invoice=self.invoice,
            amount=Decimal('10000'),
            payment_method='CASH',
            reference_number='REF-001',
            status='VERIFIED',
            verified_by='admin_test'
        )

        self.audit = AuditLog.objects.create(
            user=self.admin,
            action='LOGIN',
            object_type='User',
            object_id=str(self.admin.pk),
            details='Admin login ke sistem'
        )

    def test_unauthenticated_user_redirected(self):
        """Pengguna belum login diarahkan ke halaman login."""
        response = self.client.get(reverse('reports:index'))
        self.assertEqual(response.status_code, 302)

    def test_customer_forbidden_from_reports(self):
        """Role CUSTOMER (Warga) dilarang mengakses halaman/endpoint reports (403)."""
        self.client.force_login(self.customer)

        # Index
        res = self.client.get(reverse('reports:index'))
        self.assertEqual(res.status_code, 403)

        # Export endpoints
        for endpoint in ['export-houses', 'export-workorders', 'export-schedules', 'export-invoices', 'export-payments', 'export-employees', 'export-audit-logs']:
            res = self.client.get(reverse(f'reports:{endpoint}'))
            self.assertEqual(res.status_code, 403)

    def test_staff_employee_operational_access(self):
        """Role EMPLOYEE (Petugas) dapat mengakses index dan export operasional (Rumah, WO, Jadwal)."""
        self.client.force_login(self.staff_user)

        # Index
        res = self.client.get(reverse('reports:index'))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Pusat Laporan & Penarikan Data')

        # Operasional export allowed
        for endpoint in ['export-houses', 'export-workorders', 'export-schedules']:
            res = self.client.get(reverse(f'reports:{endpoint}'))
            self.assertEqual(res.status_code, 200)
            self.assertIn('text/csv', res['Content-Type'])

        # Financial & admin export forbidden for regular staff
        for endpoint in ['export-invoices', 'export-payments', 'export-employees', 'export-audit-logs']:
            res = self.client.get(reverse(f'reports:{endpoint}'))
            self.assertEqual(res.status_code, 403)

    def test_admin_full_access_and_csv_content(self):
        """Role ADMIN memiliki akses penuh ke seluruh endpoint ekspor dan konten CSV valid."""
        self.client.force_login(self.admin)

        res = self.client.get(reverse('reports:index'))
        self.assertEqual(res.status_code, 200)

        # Test Export Houses
        res = self.client.get(reverse('reports:export-houses'))
        self.assertEqual(res.status_code, 200)
        self.assertIn('text/csv', res['Content-Type'])
        content = res.content.decode('utf-8-sig')
        self.assertIn('Pak Budi Test', content)
        self.assertIn('6401011111110001', content)

        # Test Export Work Orders
        res = self.client.get(reverse('reports:export-workorders'))
        self.assertEqual(res.status_code, 200)
        content = res.content.decode('utf-8-sig')
        self.assertIn('WO-99999', content)
        self.assertIn('Petugas Lapangan Test', content)

        # Test Export Schedules
        res = self.client.get(reverse('reports:export-schedules'))
        self.assertEqual(res.status_code, 200)
        content = res.content.decode('utf-8-sig')
        self.assertIn('Paket Sedot Tinja Reguler', content)

        # Test Export Invoices
        res = self.client.get(reverse('reports:export-invoices'))
        self.assertEqual(res.status_code, 200)
        content = res.content.decode('utf-8-sig')
        self.assertIn('INV-202608-0001', content)

        # Test Export Payments
        res = self.client.get(reverse('reports:export-payments'))
        self.assertEqual(res.status_code, 200)
        content = res.content.decode('utf-8-sig')
        self.assertIn('REF-001', content)

        # Test Export Employees
        res = self.client.get(reverse('reports:export-employees'))
        self.assertEqual(res.status_code, 200)
        content = res.content.decode('utf-8-sig')
        self.assertIn('PET-001', content)
        self.assertIn('Petugas Lapangan Test', content)

        # Test Export Audit Logs
        res = self.client.get(reverse('reports:export-audit-logs'))
        self.assertEqual(res.status_code, 200)
        content = res.content.decode('utf-8-sig')
        self.assertIn('Admin login ke sistem', content)

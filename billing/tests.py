from django.test import TestCase
from django.contrib.auth import get_user_model
from django.template.context import Context
from core.models import House, SepticTank
from billing.models import ServicePlan, ServicePeriod, Invoice, Payment

# Patch Django's Context.__copy__ for Python 3.14 compatibility
def patched_copy(self):
    new_context = Context()
    new_context.dicts = self.dicts[:]
    return new_context
Context.__copy__ = patched_copy

User = get_user_model()


class BillingWorkflowTest(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_superuser(username='admin1', password='adminpassword', role='ADMIN')
        self.client.login(username='admin1', password='adminpassword')
        
        self.house = House.objects.create(
            head_of_family='Budi Santoso',
            nik='6401012001010001',
            phone='08123456789',
            address='Jl. Melati No. 10',
            status='ACTIVE'
        )
        self.st = SepticTank.objects.create(
            house=self.house,
            capacity_m3=3.0,
            tank_type='CONVENTIONAL',
            condition='GOOD'
        )
        self.plan = ServicePlan.objects.create(
            plan_code='REGULER-01',
            plan_name='Sedot Tinja Reguler',
            total_amount=360000.00,
            payment_period=36,
            status='ACTIVE'
        )

    def test_service_period_list(self):
        """Memastikan daftar periode layanan berfungsi dan mendukung pencarian kepala keluarga baru."""
        period = ServicePeriod.objects.create(
            septic_tank=self.st,
            service_plan=self.plan,
            start_date='2026-08-01',
            end_date='2029-07-31',
            service_due_date='2029-08-01',
            total_amount=self.plan.total_amount,
            paid_amount=0,
            remaining_amount=self.plan.total_amount,
            payment_status='UNPAID',
            service_status='UPCOMING'
        )
        response = self.client.get('/periode/')
        self.assertEqual(response.status_code, 200)

        # Cari berdasarkan head_of_family yang baru
        response_search = self.client.get('/periode/?q=Budi')
        self.assertEqual(response_search.status_code, 200)
        self.assertContains(response_search, 'Budi Santoso')


from django.core.files.uploadedfile import SimpleUploadedFile

from decimal import Decimal

import datetime

class PaymentWorkflowTest(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(username='admin_pay', password='password123', role='ADMIN')
        self.cust_user = User.objects.create_user(username='warga_pay', password='password123', role='CUSTOMER')
        
        self.house = House.objects.create(
            head_of_family='Budi Santoso',
            nik='6401012001010001',
            phone='08123456789',
            address='Jl. Melati No. 10',
            status='ACTIVE',
            verification_status='VERIFIED',
            user=self.cust_user
        )
        self.st = SepticTank.objects.create(
            house=self.house,
            capacity_m3=3.0,
            tank_type='CONVENTIONAL',
            condition='GOOD'
        )
        self.plan = ServicePlan.objects.create(
            plan_code='REGULER-01',
            plan_name='Sedot Tinja Regular',
            total_amount=Decimal('360000.00'),
            payment_period=36,
            status='ACTIVE'
        )
        
    def test_user_can_submit_payment(self):
        self.client.login(username='warga_pay', password='password123')
        valid_img = SimpleUploadedFile("proof.png", b'\x89PNG\r\n\x1a\n', content_type="image/png")
        data = {
            'house_id': self.house.pk,
            'plan_id': self.plan.pk,
            'payment_method': 'TRANSFER',
            'reference_number': 'TRF-12345',
            'amount': '10000.00',
            'notes': 'Cicilan pertama',
            'proof_image': valid_img
        }
        response = self.client.post('/pembayaran/mandiri/', data=data)
        self.assertEqual(response.status_code, 302)
        
        # Payment should be created in PENDING status
        payment = Payment.objects.get(reference_number='TRF-12345')
        self.assertEqual(payment.status, 'PENDING')
        self.assertEqual(payment.amount, 10000.00)
        self.assertEqual(payment.user, self.cust_user)
        self.assertEqual(payment.service_plan, self.plan)

    def test_admin_verify_payment(self):
        self.period = ServicePeriod.objects.create(
            septic_tank=self.st,
            service_plan=self.plan,
            start_date=datetime.date(2026, 8, 1),
            end_date=datetime.date(2029, 7, 31),
            service_due_date=datetime.date(2029, 8, 1),
            total_amount=self.plan.total_amount,
            paid_amount=0,
            remaining_amount=self.plan.total_amount,
            payment_status='UNPAID',
            service_status='UPCOMING'
        )
        from billing.services import generate_invoices
        generate_invoices(self.period)
        invoice = self.period.invoices.first()
        
        payment = Payment.objects.create(
            invoice=invoice,
            amount=Decimal('10000.00'),
            payment_method='TRANSFER',
            reference_number='TRF-54321',
            status='PENDING',
            user=self.cust_user,
            service_plan=self.plan
        )
        
        self.client.login(username='admin_pay', password='password123')
        response = self.client.get(f'/pembayaran/{payment.pk}/verifikasi/')
        self.assertEqual(response.status_code, 302)
        
        payment.refresh_from_db()
        self.assertEqual(payment.status, 'VERIFIED')
        self.assertEqual(payment.verified_by, 'admin_pay')
        
        invoice.refresh_from_db()
        self.assertEqual(invoice.status, 'PAID')
        
        self.period.refresh_from_db()
        self.assertEqual(self.period.paid_amount, Decimal('10000.00'))
        self.assertEqual(self.period.payment_status, 'PARTIAL')

    def test_admin_reject_payment(self):
        self.period = ServicePeriod.objects.create(
            septic_tank=self.st,
            service_plan=self.plan,
            start_date=datetime.date(2026, 8, 1),
            end_date=datetime.date(2029, 7, 31),
            service_due_date=datetime.date(2029, 8, 1),
            total_amount=self.plan.total_amount,
            paid_amount=0,
            remaining_amount=self.plan.total_amount,
            payment_status='UNPAID',
            service_status='UPCOMING'
        )
        from billing.services import generate_invoices
        generate_invoices(self.period)
        invoice = self.period.invoices.first()
        
        payment = Payment.objects.create(
            invoice=invoice,
            amount=10000.00,
            payment_method='TRANSFER',
            reference_number='TRF-99999',
            status='PENDING',
            user=self.cust_user,
            service_plan=self.plan
        )
        
        self.client.login(username='admin_pay', password='password123')
        response = self.client.post(f'/pembayaran/{payment.pk}/tolak/', {'rejection_reason': 'Bukti transfer blur'})
        self.assertEqual(response.status_code, 302)
        
        payment.refresh_from_db()
        self.assertEqual(payment.status, 'REJECTED')
        self.assertEqual(payment.rejection_reason, 'Bukti transfer blur')



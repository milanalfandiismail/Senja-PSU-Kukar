from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from core.models import House
from employees.models import Employee
from django.test.signals import template_rendered
User = get_user_model()

class RoleDashboardTest(TestCase):
    def setUp(self):
        template_rendered.send = lambda *args, **kwargs: []
        self.admin = User.objects.create_superuser(username='admin_dash', password='password123', role='ADMIN')
        self.staff_user = User.objects.create_user(username='staff_dash', password='password123', role='EMPLOYEE')
        self.emp = Employee.objects.create(name='Sutrisno Dash', user=self.staff_user, employee_role='FIELD', status='ACTIVE')
        self.cust_user = User.objects.create_user(username='cust_dash', password='password123', role='CUSTOMER')
        self.house = House.objects.create(head_of_family='Budi Dash', user=self.cust_user, address='Jl. Dash No. 1', status='ACTIVE')

    def test_admin_sees_admin_dashboard(self):
        self.client.login(username='admin_dash', password='password123')
        response = self.client.get(reverse('dashboard:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Selamat Datang, Admin')

    def test_staff_sees_staff_dashboard(self):
        self.client.login(username='staff_dash', password='password123')
        response = self.client.get(reverse('dashboard:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Pekerjaan Lapangan Anda Hari Ini')

    def test_customer_sees_customer_dashboard(self):
        self.client.login(username='cust_dash', password='password123')
        response = self.client.get(reverse('dashboard:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Sistem Layanan Sedot Tinja Terjadwal')

    def test_customer_dashboard_contains_whatsapp_and_payments(self):
        self.client.login(username='cust_dash', password='password123')
        response = self.client.get(reverse('dashboard:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '6281234567890')
        self.assertContains(response, 'Riwayat Pengajuan Pembayaran')

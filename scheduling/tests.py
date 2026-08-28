from django.test import TestCase
from django.contrib.auth import get_user_model
from django.template.context import Context
from core.models import House, SepticTank
from billing.models import ServicePlan, ServicePeriod
from scheduling.models import ServiceSchedule

# Patch Django's Context.__copy__ for Python 3.14 compatibility
def patched_copy(self):
    new_context = Context()
    new_context.dicts = self.dicts[:]
    return new_context
Context.__copy__ = patched_copy

User = get_user_model()


class SchedulingWorkflowTest(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_superuser(username='admin1', password='adminpassword', role='ADMIN')
        self.client.login(username='admin1', password='adminpassword')
        
        self.house = House.objects.create(
            head_of_family='Ahmad Fauzi',
            nik='6401012001010003',
            phone='08123456780',
            address='Jl. Kenanga No. 22',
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
        self.period = ServicePeriod.objects.create(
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

    def test_schedule_list(self):
        """Memastikan daftar jadwal berfungsi dan menampilkan nama kepala keluarga baru."""
        sched = ServiceSchedule.objects.create(
            service_period=self.period,
            scheduled_date='2026-09-01',
            status='SCHEDULED'
        )
        response = self.client.get('/jadwal/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Ahmad Fauzi')


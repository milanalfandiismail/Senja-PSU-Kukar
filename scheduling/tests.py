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


from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from employees.models import Employee
from scheduling.models import WorkOrder

class StaffWorkflowTest(TestCase):
    def setUp(self):
        self.staff_user = User.objects.create_user(username='staff1', password='password123', role='EMPLOYEE')
        self.other_staff = User.objects.create_user(username='staff2', password='password123', role='EMPLOYEE')
        
        self.emp = Employee.objects.create(name='Sutrisno', user=self.staff_user, employee_role='FIELD', status='ACTIVE')
        self.other_emp = Employee.objects.create(name='Hendra', user=self.other_staff, employee_role='FIELD', status='ACTIVE')
        
        self.admin = User.objects.create_superuser(username='admin1', password='password123', role='ADMIN')
        
        self.house = House.objects.create(
            head_of_family='Budi Santoso',
            address='Jl. Melati No. 10',
            status='ACTIVE'
        )
        self.st = SepticTank.objects.create(house=self.house, capacity_m3=3.0, tank_type='CONVENTIONAL', condition='GOOD')
        self.plan = ServicePlan.objects.create(plan_code='REG-01', plan_name='Sedot Reguler', total_amount=360000, payment_period=36, status='ACTIVE')
        self.period = ServicePeriod.objects.create(
            septic_tank=self.st, service_plan=self.plan, start_date='2026-08-01', end_date='2029-07-31',
            service_due_date='2029-08-01', total_amount=360000, paid_amount=0, remaining_amount=360000,
            payment_status='UNPAID', service_status='UPCOMING'
        )
        self.sched = ServiceSchedule.objects.create(service_period=self.period, scheduled_date='2026-09-01', status='SCHEDULED')
        self.wo = WorkOrder.objects.create(schedule=self.sched, employee=self.emp, wo_number='WO-99999', status='ASSIGNED')

    def test_staff_start_work_and_submit_evidence(self):
        # 1. Login as staff1
        self.client.login(username='staff1', password='password123')
        
        # 2. Start work order
        response = self.client.post(reverse('scheduling:workorder-start', kwargs={'pk': self.wo.pk}))
        self.assertEqual(response.status_code, 302) # Redirect to detail
        self.wo.refresh_from_db()
        self.assertEqual(self.wo.status, 'IN_PROGRESS')
        self.assertIsNotNone(self.wo.start_time)
        
        # 3. Upload from other staff (should succeed and update employee to other_emp)
        self.client.login(username='staff2', password='password123')
        img_data = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15c4\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
        photo_before = SimpleUploadedFile("before.png", img_data, content_type="image/png")
        photo_during = SimpleUploadedFile("during.png", img_data, content_type="image/png")
        photo_after = SimpleUploadedFile("after.png", img_data, content_type="image/png")
        
        response_upload = self.client.post(
            reverse('scheduling:evidence-create', kwargs={'wo_pk': self.wo.pk}),
            {
                'photo_before': photo_before,
                'photo_during': photo_during,
                'photo_after': photo_after,
                'notes': 'Selesai disedot',
                'volume_m3': '3.00',
                'condition': 'REPAIR_NEEDED'
            }
        )
        self.assertEqual(response_upload.status_code, 302)
        self.wo.refresh_from_db()
        self.assertEqual(self.wo.status, 'SUBMITTED')
        self.assertIsNotNone(self.wo.submitted_at)
        self.assertEqual(self.wo.employee, self.other_emp)
        
        # Check septic tank condition is updated
        self.st.refresh_from_db()
        self.assertEqual(self.st.condition, 'REPAIR_NEEDED')
        
        # Check evidence values
        self.assertTrue(bool(self.wo.service_evidence.photo_before))
        self.assertTrue(bool(self.wo.service_evidence.photo_during))
        self.assertTrue(bool(self.wo.service_evidence.photo_after))

    def test_staff_upload_invalid_file_type_fails(self):
        self.client.login(username='staff1', password='password123')
        
        # Start work order
        self.client.post(reverse('scheduling:workorder-start', kwargs={'pk': self.wo.pk}))
        
        # Upload non-image text file
        invalid_file = SimpleUploadedFile("danger.txt", b"some-malicious-content", content_type="text/plain")
        valid_img = SimpleUploadedFile("good.jpg", b'\x89PNG\r\n\x1a\n', content_type="image/jpeg")
        
        response = self.client.post(
            reverse('scheduling:evidence-create', kwargs={'wo_pk': self.wo.pk}),
            {
                'photo_before': invalid_file, # Invalid extension
                'photo_during': valid_img,
                'photo_after': valid_img,
                'notes': 'Failed upload',
                'volume_m3': '3.00'
            }
        )
        self.assertEqual(response.status_code, 200) # Form re-renders on error instead of 302 redirect
        self.wo.refresh_from_db()
        self.assertEqual(self.wo.status, 'IN_PROGRESS') # status should not change to SUBMITTED
        self.assertFalse(hasattr(self.wo, 'service_evidence'))

    def test_workorder_list_filtered_for_employee(self):
        # Create another work order assigned to other employee
        other_house = House.objects.create(head_of_family='Sari Dewi', address='Jl. Melati No. 11', status='ACTIVE')
        other_st = SepticTank.objects.create(house=other_house, capacity_m3=3.0, tank_type='CONVENTIONAL', condition='GOOD')
        other_period = ServicePeriod.objects.create(
            septic_tank=other_st, service_plan=self.plan, start_date='2026-08-01', end_date='2029-07-31',
            service_due_date='2029-08-01', total_amount=360000, paid_amount=0, remaining_amount=360000,
            payment_status='UNPAID', service_status='UPCOMING'
        )
        other_sched = ServiceSchedule.objects.create(service_period=other_period, scheduled_date='2026-09-02', status='SCHEDULED')
        other_wo = WorkOrder.objects.create(schedule=other_sched, employee=self.other_emp, wo_number='WO-88888', status='ASSIGNED')
        
        # Log in as staff1
        self.client.login(username='staff1', password='password123')
        response = self.client.get(reverse('scheduling:workorder-list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'WO-99999')
        self.assertNotContains(response, 'WO-88888')

    def test_workorder_list_shows_all_for_admin(self):
        # Create another work order assigned to other employee
        other_house = House.objects.create(head_of_family='Sari Dewi', address='Jl. Melati No. 11', status='ACTIVE')
        other_st = SepticTank.objects.create(house=other_house, capacity_m3=3.0, tank_type='CONVENTIONAL', condition='GOOD')
        other_period = ServicePeriod.objects.create(
            septic_tank=other_st, service_plan=self.plan, start_date='2026-08-01', end_date='2029-07-31',
            service_due_date='2029-08-01', total_amount=360000, paid_amount=0, remaining_amount=360000,
            payment_status='UNPAID', service_status='UPCOMING'
        )
        other_sched = ServiceSchedule.objects.create(service_period=other_period, scheduled_date='2026-09-02', status='SCHEDULED')
        other_wo = WorkOrder.objects.create(schedule=other_sched, employee=self.other_emp, wo_number='WO-88888', status='ASSIGNED')
        
        # Log in as admin
        self.client.login(username='admin1', password='password123')
        response = self.client.get(reverse('scheduling:workorder-list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'WO-99999')
        self.assertContains(response, 'WO-88888')


class AdminVerificationTest(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(username='admin_verify', password='password123', role='ADMIN')
        self.staff_user = User.objects.create_user(username='staff_verify', password='password123', role='EMPLOYEE')
        self.emp = Employee.objects.create(name='Sutrisno', user=self.staff_user, employee_role='FIELD', status='ACTIVE')
        
        self.house = House.objects.create(head_of_family='Ahmad Fauzi', address='Jl. Kenanga No. 22', status='ACTIVE')
        self.st = SepticTank.objects.create(house=self.house, capacity_m3=3.0, tank_type='CONVENTIONAL', condition='GOOD')
        self.plan = ServicePlan.objects.create(plan_code='REG-01', plan_name='Sedot Reguler', total_amount=360000, payment_period=36, status='ACTIVE')
        self.period = ServicePeriod.objects.create(
            septic_tank=self.st, service_plan=self.plan, start_date='2026-08-01', end_date='2029-07-31',
            service_due_date='2029-08-01', total_amount=360000, paid_amount=0, remaining_amount=360000,
            payment_status='UNPAID', service_status='UPCOMING'
        )
        self.sched = ServiceSchedule.objects.create(service_period=self.period, scheduled_date='2026-09-01', status='SCHEDULED')
        self.wo = WorkOrder.objects.create(schedule=self.sched, employee=self.emp, wo_number='WO-88888', status='SUBMITTED')

    def test_admin_verify_work_success(self):
        self.client.login(username='admin_verify', password='password123')
        response = self.client.post(reverse('scheduling:workorder-verify', kwargs={'pk': self.wo.pk}))
        self.assertEqual(response.status_code, 302)
        
        self.wo.refresh_from_db()
        self.assertEqual(self.wo.status, 'VERIFIED')
        self.assertEqual(self.wo.verified_by, self.admin)
        self.assertIsNotNone(self.wo.verified_at)
        
        # Verify schedule, period, and septic tank are updated
        self.assertEqual(self.wo.schedule.status, 'COMPLETED')
        self.assertEqual(self.wo.schedule.service_period.service_status, 'COMPLETED')
        self.st.refresh_from_db()
        self.assertIsNotNone(self.st.last_service_date)
        
        # Verify AuditLog created
        from core.models import AuditLog
        self.assertTrue(AuditLog.objects.filter(action='VERIFY_WORK', object_id=str(self.wo.pk)).exists())

    def test_admin_reject_work_requires_reason(self):
        self.client.login(username='admin_verify', password='password123')
        
        # Reject without reason -> Should fail or redirect with warning (we will validate in POST)
        response = self.client.post(reverse('scheduling:workorder-reject', kwargs={'pk': self.wo.pk}))
        self.assertEqual(response.status_code, 302) # redirects back
        self.wo.refresh_from_db()
        self.assertNotEqual(self.wo.status, 'REJECTED') # Status shouldn't change
        
        # Reject with reason
        response = self.client.post(
            reverse('scheduling:workorder-reject', kwargs={'pk': self.wo.pk}),
            {'rejection_reason': 'Foto sesudah tidak jelas.'}
        )
        self.assertEqual(response.status_code, 302)
        self.wo.refresh_from_db()
        self.assertEqual(self.wo.status, 'REJECTED')
        self.assertEqual(self.wo.rejection_reason, 'Foto sesudah tidak jelas.')
        
        # Verify AuditLog created
        from core.models import AuditLog
        self.assertTrue(AuditLog.objects.filter(action='REJECT_WORK', object_id=str(self.wo.pk)).exists())

    def test_staff_cannot_verify_work(self):
        self.client.login(username='staff_verify', password='password123')
        response = self.client.post(reverse('scheduling:workorder-verify', kwargs={'pk': self.wo.pk}))
        self.assertEqual(response.status_code, 403)




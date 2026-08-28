from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from employees.models import Employee

User = get_user_model()

class EmployeeAccountTest(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(username='admin_emp_test', password='password123', role='ADMIN')
        self.client.login(username='admin_emp_test', password='password123')

    def test_admin_create_employee_with_user_account(self):
        # Admin creates employee with employee_code, name, phone, role, status + username & password
        response = self.client.post(
            reverse('employees:employee-create'),
            {
                'employee_code': 'EMP-001',
                'name': 'Hasan Basri',
                'phone': '08123456789',
                'employee_role': 'FIELD',
                'status': 'ACTIVE',
                'username': 'hasan1',
                'password': 'hasanpassword123'
            }
        )
        self.assertEqual(response.status_code, 302)
        
        # Verify employee is created
        emp = Employee.objects.get(employee_code='EMP-001')
        self.assertEqual(emp.name, 'Hasan Basri')
        
        # Verify User is created and linked
        self.assertIsNotNone(emp.user)
        self.assertEqual(emp.user.username, 'hasan1')
        self.assertEqual(emp.user.role, 'EMPLOYEE')
        self.assertTrue(emp.user.check_password('hasanpassword123'))
        
        # Verify Audit Log
        from core.models import AuditLog
        self.assertTrue(AuditLog.objects.filter(action='CREATE_EMPLOYEE', object_id=str(emp.pk)).exists())

    def test_admin_update_employee_and_password(self):
        # Setup an employee first
        user = User.objects.create_user(username='hasan_edit', role='EMPLOYEE')
        emp = Employee.objects.create(
            employee_code='EMP-002',
            name='Hasan Edit',
            phone='08123',
            employee_role='FIELD',
            status='ACTIVE',
            user=user
        )
        
        # Admin updates employee's phone, resets password, and toggles status to INACTIVE
        response = self.client.post(
            reverse('employees:employee-update', kwargs={'pk': emp.pk}),
            {
                'employee_code': 'EMP-002',
                'name': 'Hasan Edit',
                'phone': '08999999999',
                'employee_role': 'FIELD',
                'status': 'INACTIVE',
                'new_password': 'newpassword123'
            }
        )
        self.assertEqual(response.status_code, 302)
        
        emp.refresh_from_db()
        user.refresh_from_db()
        self.assertEqual(emp.phone, '08999999999')
        self.assertEqual(emp.status, 'INACTIVE')
        self.assertFalse(user.is_active) # User should be deactivated if employee status is INACTIVE
        self.assertTrue(user.check_password('newpassword123'))
        
        # Verify Audit Log
        from core.models import AuditLog
        self.assertTrue(AuditLog.objects.filter(action='DISABLE_EMPLOYEE', object_id=str(emp.pk)).exists())

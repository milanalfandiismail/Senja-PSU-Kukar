from django.test import TestCase
from django.contrib.auth import get_user_model
from core.models import House, SepticTank, AuditLog


# Patch Django's Context.__copy__ for Python 3.14 compatibility
from django.template.context import Context
def patched_copy(self):
    new_context = Context()
    new_context.dicts = self.dicts[:]
    return new_context
Context.__copy__ = patched_copy

User = get_user_model()



class HouseModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='warga1', password='password123')
        # Buat instans House baru dengan data terintegrasi
        self.house = House.objects.create(
            head_of_family='Budi Santoso',
            family_name='Keluarga Budi Santoso',
            nik='6401012001010001',
            phone='08123456789',
            email='budi@email.com',
            user=self.user,
            address='Jl. Melati No. 10',
            house_number='10',
            rt='01',
            rw='01',
            kelurahan='Kelurahan Panji',
            kecamatan='Tenggarong',
            kabupaten='Kabupaten Kutai Kartanegara',
            provinsi='Kalimantan Timur',
            status='ACTIVE'
        )

    def test_house_fields(self):
        """Memastikan semua field baru tersimpan dengan benar."""
        self.assertEqual(self.house.head_of_family, 'Budi Santoso')
        self.assertEqual(self.house.family_name, 'Keluarga Budi Santoso')
        self.assertEqual(self.house.nik, '6401012001010001')
        self.assertEqual(self.house.phone, '08123456789')
        self.assertEqual(self.house.email, 'budi@email.com')
        self.assertEqual(self.house.user, self.user)
        self.assertEqual(self.house.address, 'Jl. Melati No. 10')
        self.assertEqual(self.house.house_number, '10')
        self.assertEqual(self.house.rt, '01')
        self.assertEqual(self.house.rw, '01')
        self.assertEqual(self.house.kelurahan, 'Kelurahan Panji')
        self.assertEqual(self.house.kecamatan, 'Tenggarong')
        self.assertEqual(self.house.kabupaten, 'Kabupaten Kutai Kartanegara')
        self.assertEqual(self.house.provinsi, 'Kalimantan Timur')

    def test_helper_properties(self):
        """Memastikan properti pembantu (helper properties) menghasilkan format yang benar."""
        self.assertEqual(self.house.area_display, 'RT 01/RW 01, Kelurahan Panji')
        self.assertEqual(
            self.house.full_address_display,
            'Jl. Melati No. 10, RT 01/RW 01, Kelurahan Panji, Tenggarong'
        )
        self.assertEqual(self.house.owner_display, 'Budi Santoso (6401012001010001)')

    def test_septic_tank_relation(self):
        """Memastikan septic tank terhubung dengan benar dan properti has_septic_tank valid."""
        self.assertFalse(self.house.has_septic_tank)
        st = SepticTank.objects.create(
            house=self.house,
            capacity_m3=3.0,
            tank_type='CONVENTIONAL',
            condition='GOOD'
        )
        self.assertTrue(self.house.has_septic_tank)
        self.assertEqual(st.house, self.house)


class HouseViewsTest(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_superuser(username='admin1', password='adminpassword', role='ADMIN')
        self.user = User.objects.create_user(username='warga2', password='password123')
        self.house = House.objects.create(
            head_of_family='Ahmad Fauzi',
            nik='6401012001010003',
            phone='08123456780',
            address='Jl. Kenanga No. 22',
            house_number='22',
            rt='02',
            rw='01',
            kelurahan='Kelurahan Panji',
            status='ACTIVE'
        )


    def test_house_list_view(self):
        """Memastikan HouseListView dapat diakses setelah login, menampilkan data, dan mendukung filter/search."""
        self.client.login(username='admin1', password='adminpassword')
        response = self.client.get('/rumah/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Ahmad Fauzi')
        self.assertContains(response, 'Jl. Kenanga No. 22')

        # Test search
        response_search = self.client.get('/rumah/?q=Ahmad')
        self.assertContains(response_search, 'Ahmad Fauzi')
        response_no_match = self.client.get('/rumah/?q=Budi')
        self.assertNotContains(response_no_match, 'Ahmad Fauzi')

    def test_house_detail_view(self):
        """Memastikan HouseDetailView menampilkan informasi lengkap Rumah."""
        self.client.login(username='admin1', password='adminpassword')
        response = self.client.get(f'/rumah/{self.house.pk}/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Ahmad Fauzi')
        self.assertContains(response, '6401012001010003')

    def test_house_create_view(self):
        """Memastikan HouseCreateView berhasil menyimpan data Rumah baru."""
        self.client.login(username='admin1', password='adminpassword')
        data = {
            'head_of_family': 'Nurhalimah',
            'family_name': 'Keluarga Nurhalimah',
            'nik': '6401012001010004',
            'phone': '08123456788',
            'email': 'nur@email.com',
            'address': 'Jl. Dahlia No. 7',
            'house_number': '7',
            'rt': '03',
            'rw': '02',
            'kelurahan': 'Kelurahan Panji',
            'kecamatan': 'Tenggarong',
            'kabupaten': 'Kabupaten Kutai Kartanegara',
            'provinsi': 'Kalimantan Timur',
            'status': 'ACTIVE'
        }
        response = self.client.post('/rumah/tambah/', data=data)
        # Seharusnya redirect ke house-list setelah sukses
        self.assertEqual(response.status_code, 302)
        self.assertTrue(House.objects.filter(head_of_family='Nurhalimah').exists())

    def test_house_update_view(self):
        """Memastikan HouseUpdateView berhasil memperbarui data Rumah."""
        self.client.login(username='admin1', password='adminpassword')
        data = {
            'head_of_family': 'Ahmad Fauzi Update',
            'family_name': 'Keluarga Ahmad',
            'nik': '6401012001010003',
            'phone': '08123456780',
            'email': 'ahmad@email.com',
            'address': 'Jl. Kenanga No. 22 Baru',
            'house_number': '22B',
            'rt': '02',
            'rw': '01',
            'kelurahan': 'Kelurahan Panji',
            'kecamatan': 'Tenggarong',
            'kabupaten': 'Kabupaten Kutai Kartanegara',
            'provinsi': 'Kalimantan Timur',
            'status': 'ACTIVE'
        }
        response = self.client.post(f'/rumah/{self.house.pk}/edit/', data=data)
        self.assertEqual(response.status_code, 302)
        self.house.refresh_from_db()
        self.assertEqual(self.house.head_of_family, 'Ahmad Fauzi Update')
        self.assertEqual(self.house.address, 'Jl. Kenanga No. 22 Baru')

    def test_legacy_redirects(self):
        """Memastikan URL lama (masyarakat & wilayah) diarahkan ke URL rumah."""
        self.client.login(username='admin1', password='adminpassword')
        
        # Test /masyarakat/ -> /rumah/
        response_masyarakat = self.client.get('/masyarakat/')
        self.assertRedirects(response_masyarakat, '/rumah/', status_code=302, target_status_code=200)

        # Test /wilayah/ -> /rumah/
        response_wilayah = self.client.get('/wilayah/')
        self.assertRedirects(response_wilayah, '/rumah/', status_code=302, target_status_code=200)


class RBACModelSchemaTest(TestCase):
    def test_user_role_properties(self):
        admin = User.objects.create_user(username='admin_test', role='ADMIN')
        staff = User.objects.create_user(username='staff_test', role='EMPLOYEE')
        cust = User.objects.create_user(username='cust_test', role='CUSTOMER')
        self.assertTrue(admin.is_admin)
        self.assertTrue(staff.is_field_employee)
        self.assertTrue(cust.is_customer_user)

    def test_audit_log_creation(self):
        admin = User.objects.create_user(username='admin_log', role='ADMIN')
        log = AuditLog.objects.create(
            user=admin,
            action='VERIFY_WORK',
            object_type='WorkOrder',
            object_id='WO-001',
            details='Pekerjaan diverifikasi'
        )
        self.assertEqual(str(log.action), 'VERIFY_WORK')


class RBACPermissionsTest(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(username='admin_perm', password='password123', role='ADMIN')
        self.staff_user = User.objects.create_user(username='staff_perm', password='password123', role='EMPLOYEE')
        self.cust_user = User.objects.create_user(username='cust_perm', password='password123', role='CUSTOMER')
        self.other_cust = User.objects.create_user(username='other_cust', password='password123', role='CUSTOMER')
        
        self.house1 = House.objects.create(
            head_of_family='Customer Own',
            user=self.cust_user,
            address='Jl. Own Address',
            status='ACTIVE'
        )
        self.house2 = House.objects.create(
            head_of_family='Customer Other',
            user=self.other_cust,
            address='Jl. Other Address',
            status='ACTIVE'
        )

    def test_customer_cannot_access_employee_list(self):
        self.client.login(username='cust_perm', password='password123')
        response = self.client.get('/petugas/')
        self.assertEqual(response.status_code, 403)

    def test_admin_can_access_employee_list(self):
        self.client.login(username='admin_perm', password='password123')
        response = self.client.get('/petugas/')
        self.assertEqual(response.status_code, 200)

    def test_customer_cannot_view_other_house_detail(self):
        self.client.login(username='cust_perm', password='password123')
        response = self.client.get(f'/rumah/{self.house2.pk}/')
        self.assertEqual(response.status_code, 403)

    def test_customer_can_view_own_house_detail(self):
        self.client.login(username='cust_perm', password='password123')
        response = self.client.get(f'/rumah/{self.house1.pk}/')
        self.assertEqual(response.status_code, 200)

    def test_staff_can_view_any_house_detail(self):
        self.client.login(username='staff_perm', password='password123')
        response = self.client.get(f'/rumah/{self.house1.pk}/')
        self.assertEqual(response.status_code, 200)
        response2 = self.client.get(f'/rumah/{self.house2.pk}/')
        self.assertEqual(response2.status_code, 200)

    def test_admin_can_view_any_house_detail(self):
        self.client.login(username='admin_perm', password='password123')
        response = self.client.get(f'/rumah/{self.house1.pk}/')
        self.assertEqual(response.status_code, 200)

    def test_customer_cannot_view_audit_log(self):
        self.client.login(username='cust_perm', password='password123')
        response = self.client.get('/audit-log/')
        self.assertEqual(response.status_code, 403)

    def test_staff_cannot_view_audit_log(self):
        self.client.login(username='staff_perm', password='password123')
        response = self.client.get('/audit-log/')
        self.assertEqual(response.status_code, 403)

    def test_admin_can_view_audit_log(self):
        self.client.login(username='admin_perm', password='password123')
        # Create a sample audit log to verify rendering
        AuditLog.objects.create(
            user=self.admin,
            action='TEST_ACTION',
            object_type='TestObj',
            object_id='123',
            details='Test details'
        )
        response = self.client.get('/audit-log/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'TEST_ACTION')
        self.assertContains(response, 'Test details')

    def test_customer_create_house_is_pending(self):
        new_cust = User.objects.create_user(username='new_cust', password='password123', role='CUSTOMER')
        self.client.login(username='new_cust', password='password123')
        data = {
            'head_of_family': 'Budi Santoso',
            'family_name': 'Keluarga Budi',
            'nik': '6401012001010001',
            'phone': '08123456789',
            'email': 'budi@email.com',
            'address': 'Jl. Melati No. 10',
            'house_number': '10',
            'rt': '01',
            'rw': '01',
            'kelurahan': 'Kelurahan Panji',
            'kecamatan': 'Tenggarong',
            'kabupaten': 'Kabupaten Kutai Kartanegara',
            'provinsi': 'Kalimantan Timur',
        }
        response = self.client.post('/rumah/tambah/', data=data)
        self.assertEqual(response.status_code, 302)
        house = House.objects.get(nik='6401012001010001')
        self.assertEqual(house.verification_status, 'PENDING')
        self.assertEqual(house.user, new_cust)

    def test_admin_verify_house(self):
        self.house1.verification_status = 'PENDING'
        self.house1.save()
        self.client.login(username='admin_perm', password='password123')
        response = self.client.get(f'/rumah/{self.house1.pk}/verifikasi/')
        self.assertEqual(response.status_code, 302)
        self.house1.refresh_from_db()
        self.assertEqual(self.house1.verification_status, 'VERIFIED')
        self.assertEqual(self.house1.verified_by, self.admin)

    def test_admin_reject_house(self):
        self.house1.verification_status = 'PENDING'
        self.house1.save()
        self.client.login(username='admin_perm', password='password123')
        response = self.client.post(f'/rumah/{self.house1.pk}/tolak/', {'rejection_reason': 'Data tidak valid'})
        self.assertEqual(response.status_code, 302)
        self.house1.refresh_from_db()
        self.assertEqual(self.house1.verification_status, 'REJECTED')
        self.assertEqual(self.house1.rejection_reason, 'Data tidak valid')

    def test_non_admin_cannot_verify_house(self):
        self.house1.verification_status = 'PENDING'
        self.house1.save()
        self.client.login(username='cust_perm', password='password123')
        response = self.client.get(f'/rumah/{self.house1.pk}/verifikasi/')
        self.assertEqual(response.status_code, 403)
        
        response_reject = self.client.post(f'/rumah/{self.house1.pk}/tolak/', {'rejection_reason': 'Data tidak valid'})
        self.assertEqual(response_reject.status_code, 403)

    def test_customer_update_house_resets_verification_status(self):
        self.client.login(username='cust_perm', password='password123')
        data = {
            'head_of_family': 'Ahmad Fauzi Update',
            'family_name': 'Keluarga Ahmad',
            'nik': '6401012001010002',
            'phone': '08123456789',
            'email': 'ahmad@email.com',
            'address': 'Jl. Kenanga No. 22 Baru',
            'house_number': '22B',
            'rt': '02',
            'rw': '01',
            'kelurahan': 'Kelurahan Panji',
            'kecamatan': 'Tenggarong',
            'kabupaten': 'Kabupaten Kutai Kartanegara',
            'provinsi': 'Kalimantan Timur',
        }
        response = self.client.post(f'/rumah/{self.house1.pk}/edit/', data=data)
        self.assertEqual(response.status_code, 302)
        self.house1.refresh_from_db()
        self.assertEqual(self.house1.head_of_family, 'Ahmad Fauzi Update')
        self.assertEqual(self.house1.verification_status, 'PENDING')

    def test_customer_cannot_update_other_house(self):
        # house2 belongs to other user
        self.client.login(username='cust_perm', password='password123')
        data = {
            'head_of_family': 'Hacker Update',
            'nik': '6401012001010003',
            'address': 'Jl. Hack No. 99',
            'rt': '02',
            'rw': '01',
            'kelurahan': 'Kelurahan Panji',
            'kecamatan': 'Tenggarong',
            'kabupaten': 'Kabupaten Kutai Kartanegara',
            'provinsi': 'Kalimantan Timur',
        }
        response = self.client.post(f'/rumah/{self.house2.pk}/edit/', data=data)
        self.assertEqual(response.status_code, 403)







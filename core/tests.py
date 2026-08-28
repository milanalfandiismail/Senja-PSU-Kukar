from django.test import TestCase
from django.contrib.auth import get_user_model
from core.models import House, Customer, Area, SepticTank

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

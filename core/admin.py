from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Area, Customer, House, SepticTank


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'role', 'is_active', 'date_joined']
    list_filter = ['role', 'is_active']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Role & Status', {'fields': ('role',)}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Role', {'fields': ('role',)}),
    )


@admin.register(Area)
class AreaAdmin(admin.ModelAdmin):
    list_display = ['kelurahan', 'rt', 'rw', 'status']
    list_filter = ['kelurahan', 'status']
    search_fields = ['kelurahan', 'rt', 'rw']


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['name', 'nik', 'phone', 'status']
    list_filter = ['status']
    search_fields = ['name', 'nik', 'phone']
    raw_id_fields = ['user']


class SepticTankInline(admin.StackedInline):
    model = SepticTank
    extra = 0
    can_delete = False


@admin.register(House)
class HouseAdmin(admin.ModelAdmin):
    list_display = ['address', 'head_of_family', 'nik', 'phone', 'rt', 'rw', 'kelurahan', 'status']
    list_filter = ['status', 'kelurahan', 'rt', 'rw']
    search_fields = ['address', 'head_of_family', 'nik', 'phone', 'rt', 'rw', 'kelurahan']
    raw_id_fields = ['user']
    inlines = [SepticTankInline]



@admin.register(SepticTank)
class SepticTankAdmin(admin.ModelAdmin):
    list_display = ['house', 'tank_type', 'condition', 'capacity_m3', 'last_service_date']
    list_filter = ['tank_type', 'condition']
    search_fields = ['house__address', 'house__customer__name']

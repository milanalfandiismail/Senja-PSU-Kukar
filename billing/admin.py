from django.contrib import admin
from .models import ServicePlan, ServicePeriod, Invoice, Payment


@admin.register(ServicePlan)
class ServicePlanAdmin(admin.ModelAdmin):
    list_display = ['plan_code', 'plan_name', 'total_amount', 'payment_period', 'monthly_amount', 'status']
    list_filter = ['status']
    search_fields = ['plan_code', 'plan_name']
    readonly_fields = ['monthly_amount']


class InvoiceInline(admin.TabularInline):
    model = Invoice
    extra = 0
    readonly_fields = ['invoice_number', 'period_start', 'period_end', 'amount', 'due_date', 'status']
    can_delete = False
    max_num = 0


@admin.register(ServicePeriod)
class ServicePeriodAdmin(admin.ModelAdmin):
    list_display = [
        'septic_tank', 'service_plan', 'start_date', 'end_date',
        'payment_status', 'service_status', 'paid_amount', 'total_amount'
    ]
    list_filter = ['payment_status', 'service_status', 'status']
    search_fields = ['septic_tank__house__address', 'septic_tank__house__head_of_family']
    readonly_fields = ['paid_amount', 'remaining_amount']
    inlines = [InvoiceInline]


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0
    readonly_fields = ['paid_at', 'status']


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'service_period', 'amount', 'due_date', 'status']
    list_filter = ['status']
    search_fields = ['invoice_number']
    inlines = [PaymentInline]


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['invoice', 'amount', 'payment_method', 'paid_at', 'status', 'verified_by']
    list_filter = ['status', 'payment_method']
    search_fields = ['invoice__invoice_number', 'reference_number']

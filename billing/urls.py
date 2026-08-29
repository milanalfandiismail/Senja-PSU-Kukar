from django.urls import path
from . import views

app_name = 'billing'

urlpatterns = [
    # ServicePlan
    path('paket/', views.ServicePlanListView.as_view(), name='plan-list'),
    path('paket/tambah/', views.ServicePlanCreateView.as_view(), name='plan-create'),
    path('paket/<uuid:pk>/edit/', views.ServicePlanUpdateView.as_view(), name='plan-update'),

    # ServicePeriod
    path('periode/', views.ServicePeriodListView.as_view(), name='period-list'),
    path('periode/buat/', views.service_period_create, name='period-create'),
    path('periode/<uuid:pk>/', views.ServicePeriodDetailView.as_view(), name='period-detail'),

    # Invoice
    path('invoice/', views.InvoiceListView.as_view(), name='invoice-list'),
    path('invoice/<uuid:pk>/', views.InvoiceDetailView.as_view(), name='invoice-detail'),

    # Payment
    path('pembayaran/', views.PaymentListView.as_view(), name='payment-list'),
    path('invoice/<uuid:invoice_pk>/bayar/', views.payment_create, name='payment-create'),
    path('pembayaran/mandiri/', views.user_payment_create, name='user-payment-create'),
    path('pembayaran/<uuid:pk>/verifikasi/', views.payment_verify, name='payment-verify'),
    path('pembayaran/<uuid:pk>/tolak/', views.payment_reject, name='payment-reject'),
]

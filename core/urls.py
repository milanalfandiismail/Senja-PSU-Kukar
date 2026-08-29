from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    # Auth
    path('auth/login/', views.login_view, name='login'),
    path('auth/logout/', views.logout_view, name='logout'),

    # Customer (Redirected to House)
    path('masyarakat/', views.legacy_masyarakat_redirect, name='customer-list'),
    path('masyarakat/tambah/', views.legacy_masyarakat_redirect, name='customer-create'),
    path('masyarakat/<uuid:pk>/', views.legacy_masyarakat_redirect, name='customer-detail'),
    path('masyarakat/<uuid:pk>/edit/', views.legacy_masyarakat_redirect, name='customer-update'),

    # Area (Redirected to House)
    path('wilayah/', views.legacy_wilayah_redirect, name='area-list'),
    path('wilayah/tambah/', views.legacy_wilayah_redirect, name='area-create'),
    path('wilayah/<uuid:pk>/edit/', views.legacy_wilayah_redirect, name='area-update'),


    # House
    path('rumah/', views.HouseListView.as_view(), name='house-list'),
    path('rumah/tambah/', views.HouseCreateView.as_view(), name='house-create'),
    path('rumah/<uuid:pk>/', views.HouseDetailView.as_view(), name='house-detail'),
    path('rumah/<uuid:pk>/edit/', views.HouseUpdateView.as_view(), name='house-update'),
    path('rumah/<uuid:pk>/verifikasi/', views.house_verify, name='house-verify'),
    path('rumah/<uuid:pk>/tolak/', views.house_reject, name='house-reject'),

    # SepticTank
    path('rumah/<uuid:house_pk>/septic-tank/tambah/', views.SepticTankCreateView.as_view(), name='septictank-create'),
    path('septic-tank/<uuid:pk>/edit/', views.SepticTankUpdateView.as_view(), name='septictank-update'),

    # Audit Log
    path('audit-log/', views.AuditLogListView.as_view(), name='audit-log'),
]

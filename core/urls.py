from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    # Auth
    path('auth/login/', views.login_view, name='login'),
    path('auth/logout/', views.logout_view, name='logout'),

    # Customer
    path('masyarakat/', views.CustomerListView.as_view(), name='customer-list'),
    path('masyarakat/tambah/', views.CustomerCreateView.as_view(), name='customer-create'),
    path('masyarakat/<uuid:pk>/', views.CustomerDetailView.as_view(), name='customer-detail'),
    path('masyarakat/<uuid:pk>/edit/', views.CustomerUpdateView.as_view(), name='customer-update'),

    # Area
    path('wilayah/', views.AreaListView.as_view(), name='area-list'),
    path('wilayah/tambah/', views.AreaCreateView.as_view(), name='area-create'),
    path('wilayah/<uuid:pk>/edit/', views.AreaUpdateView.as_view(), name='area-update'),

    # House
    path('rumah/', views.HouseListView.as_view(), name='house-list'),
    path('rumah/tambah/', views.HouseCreateView.as_view(), name='house-create'),
    path('rumah/<uuid:pk>/', views.HouseDetailView.as_view(), name='house-detail'),
    path('rumah/<uuid:pk>/edit/', views.HouseUpdateView.as_view(), name='house-update'),

    # SepticTank
    path('rumah/<uuid:house_pk>/septic-tank/tambah/', views.SepticTankCreateView.as_view(), name='septictank-create'),
    path('septic-tank/<uuid:pk>/edit/', views.SepticTankUpdateView.as_view(), name='septictank-update'),
]

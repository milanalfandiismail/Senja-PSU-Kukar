from django.urls import path
from . import views

app_name = 'employees'

urlpatterns = [
    path('petugas/', views.EmployeeListView.as_view(), name='employee-list'),
    path('petugas/tambah/', views.EmployeeCreateView.as_view(), name='employee-create'),
    path('petugas/<uuid:pk>/edit/', views.EmployeeUpdateView.as_view(), name='employee-update'),
]

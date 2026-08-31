"""
URL Configuration — Senja PSU Kukar
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', lambda req: redirect('dashboard:index')),
    path('dashboard/', include('dashboard.urls')),
    path('', include('core.urls')),
    path('', include('billing.urls')),
    path('', include('scheduling.urls')),
    path('', include('employees.urls')),
    path('reports/', include('reports.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Admin site customization
admin.site.site_header = 'Senja PSU Kukar — Admin'
admin.site.site_title = 'Sedot Tinja Kukar'
admin.site.index_title = 'Panel Administrasi'

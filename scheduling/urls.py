from django.urls import path
from . import views

app_name = 'scheduling'

urlpatterns = [
    path('jadwal/', views.ServiceScheduleListView.as_view(), name='schedule-list'),
    path('jadwal/buat/', views.schedule_create, name='schedule-create'),
    path('jadwal/<uuid:pk>/', views.ServiceScheduleDetailView.as_view(), name='schedule-detail'),

    path('work-order/', views.WorkOrderListView.as_view(), name='workorder-list'),
    path('jadwal/<uuid:schedule_pk>/work-order/buat/', views.workorder_create, name='workorder-create'),
    path('work-order/<uuid:pk>/', views.WorkOrderDetailView.as_view(), name='workorder-detail'),
    path('work-order/<uuid:pk>/status/', views.workorder_update_status, name='workorder-status'),
    path('work-order/<uuid:pk>/start/', views.workorder_start, name='workorder-start'),
    path('work-order/<uuid:pk>/verify/', views.workorder_verify, name='workorder-verify'),
    path('work-order/<uuid:pk>/reject/', views.workorder_reject, name='workorder-reject'),

    path('work-order/<uuid:wo_pk>/bukti/', views.evidence_create, name='evidence-create'),
]

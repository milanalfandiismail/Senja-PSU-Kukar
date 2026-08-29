from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from core.permissions import admin_required
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.urls import reverse_lazy
from django.utils import timezone

from .models import ServiceSchedule, WorkOrder, ServiceEvidence
from billing.models import ServicePeriod
from employees.models import Employee


# ── ServiceSchedule ───────────────────────────────────────────────────────────

class ServiceScheduleListView(LoginRequiredMixin, ListView):
    model = ServiceSchedule
    template_name = 'scheduling/schedule_list.html'
    context_object_name = 'schedules'
    paginate_by = 5

    def get_queryset(self):
        from django.utils import timezone
        import datetime
        today = timezone.now().date()
        return ServiceSchedule.objects.filter(
            scheduled_date__gte=today,
            scheduled_date__lte=today + datetime.timedelta(days=7)
        ).select_related(
            'service_period__septic_tank__house',
        ).order_by('scheduled_date')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        if self.request.user.role == 'ADMIN':
            from core.models import SepticTank
            from billing.models import ServicePlan
            ctx['tanks'] = SepticTank.objects.select_related('house').all()
            ctx['plans'] = ServicePlan.objects.filter(status='ACTIVE')
            ctx['today'] = timezone.now().date()
        return ctx


@login_required
def schedule_create(request):
    """Buat jadwal penyedotan dari service period yang jatuh tempo."""
    due_periods = ServicePeriod.objects.filter(
        status='ACTIVE',
        service_status__in=['DUE_SOON', 'DUE', 'OVERDUE'],
    ).exclude(
        service_schedule__isnull=False
    ).select_related(
        'septic_tank__house',
    )

    if request.method == 'POST':
        period_id = request.POST.get('service_period')
        scheduled_date = request.POST.get('scheduled_date')
        scheduled_time = request.POST.get('scheduled_time') or None
        notes = request.POST.get('notes', '')

        period = get_object_or_404(ServicePeriod, pk=period_id)
        schedule = ServiceSchedule.objects.create(
            service_period=period,
            scheduled_date=scheduled_date,
            scheduled_time=scheduled_time,
            status='SCHEDULED',
            notes=notes,
        )
        period.service_status = 'SCHEDULED'
        period.save(update_fields=['service_status', 'updated_at'])
        messages.success(request, 'Jadwal penyedotan berhasil dibuat.')
        return redirect('scheduling:schedule-detail', pk=schedule.pk)

    return render(request, 'scheduling/schedule_form.html', {
        'due_periods': due_periods,
        'title': 'Buat Jadwal Penyedotan',
        'today': timezone.now().date(),
    })


class ServiceScheduleDetailView(LoginRequiredMixin, DetailView):
    model = ServiceSchedule
    template_name = 'scheduling/schedule_detail.html'
    context_object_name = 'schedule'

    def get_queryset(self):
        return ServiceSchedule.objects.select_related(
            'service_period__septic_tank__house',
            'service_period__service_plan',
        )


# ── WorkOrder ─────────────────────────────────────────────────────────────────

class WorkOrderListView(LoginRequiredMixin, ListView):
    model = WorkOrder
    template_name = 'scheduling/workorder_list.html'
    context_object_name = 'workorders'
    paginate_by = 20

    def get_queryset(self):
        qs = WorkOrder.objects.select_related(
            'schedule__service_period__septic_tank__house',
            'employee',
        )
        if self.request.user.role == 'EMPLOYEE':
            if hasattr(self.request.user, 'employee'):
                qs = qs.filter(employee=self.request.user.employee)
            else:
                qs = qs.none()
        return qs.order_by('-created_at')


@login_required
def workorder_create(request, schedule_pk):
    """Buat work order dan assign petugas untuk sebuah jadwal."""
    schedule = get_object_or_404(
        ServiceSchedule.objects.select_related(
            'service_period__septic_tank__house'
        ),
        pk=schedule_pk
    )

    if hasattr(schedule, 'work_order'):
        messages.warning(request, 'Jadwal ini sudah memiliki Work Order.')
        return redirect('scheduling:workorder-detail', pk=schedule.work_order.pk)

    employees = Employee.objects.filter(status='ACTIVE')

    if request.method == 'POST':
        employee_id = request.POST.get('employee')
        notes = request.POST.get('notes', '')
        employee = get_object_or_404(Employee, pk=employee_id)

        # Generate WO number
        count = WorkOrder.objects.count() + 1
        wo_number = f"WO-{count:05d}"

        wo = WorkOrder.objects.create(
            schedule=schedule,
            employee=employee,
            wo_number=wo_number,
            status='ASSIGNED',
            notes=notes,
        )
        messages.success(request, f"Work Order {wo_number} berhasil dibuat.")
        return redirect('scheduling:workorder-detail', pk=wo.pk)

    return render(request, 'scheduling/workorder_form.html', {
        'schedule': schedule,
        'employees': employees,
        'title': f"Buat Work Order — {schedule}",
    })


class WorkOrderDetailView(LoginRequiredMixin, DetailView):
    model = WorkOrder
    template_name = 'scheduling/workorder_detail.html'
    context_object_name = 'wo'

    def get_queryset(self):
        return WorkOrder.objects.select_related(
            'schedule__service_period__septic_tank__house',
            'employee',
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from core.models import SepticTank
        ctx['conditions'] = SepticTank.CONDITION_CHOICES
        return ctx


@login_required
def workorder_update_status(request, pk):
    """Update status Work Order (IN_PROGRESS / COMPLETED)."""
    wo = get_object_or_404(WorkOrder, pk=pk)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        volume = request.POST.get('volume_m3') or None
        notes = request.POST.get('notes', '')

        wo.status = new_status
        if volume:
            wo.volume_m3 = volume
        wo.notes = notes
        if new_status == 'IN_PROGRESS' and not wo.start_time:
            wo.start_time = timezone.now()
        if new_status == 'COMPLETED':
            wo.end_time = timezone.now()
            # Update schedule & period status
            wo.schedule.status = 'COMPLETED'
            wo.schedule.save(update_fields=['status'])
            wo.schedule.service_period.service_status = 'COMPLETED'
            wo.schedule.service_period.save(update_fields=['service_status', 'updated_at'])
            # Update septic tank last service date
            st = wo.schedule.service_period.septic_tank
            st.last_service_date = timezone.now().date()
            st.save(update_fields=['last_service_date', 'updated_at'])
        wo.save()
        messages.success(request, f"Status Work Order diperbarui menjadi {wo.get_status_display()}.")
    return redirect('scheduling:workorder-detail', pk=pk)


@login_required
def workorder_start(request, pk):
    """Memulai pengerjaan Work Order oleh petugas."""
    wo = get_object_or_404(WorkOrder, pk=pk)
    
    # Check permission: Must have employee role
    if request.user.role == 'EMPLOYEE':
        if not hasattr(request.user, 'employee'):
            raise PermissionDenied
    elif request.user.role == 'CUSTOMER':
        raise PermissionDenied
        
    if wo.status == 'ASSIGNED':
        if request.user.role == 'EMPLOYEE':
            wo.employee = request.user.employee
        wo.status = 'IN_PROGRESS'
        wo.start_time = timezone.now()
        wo.save(update_fields=['status', 'start_time', 'employee', 'updated_at'])
        
        from core.models import log_audit
        log_audit(request.user, 'START_WORK', 'WorkOrder', wo.pk, f"Memulai pengerjaan Work Order {wo.wo_number}", request)
        
        messages.success(request, f"Work Order {wo.wo_number} telah dimulai.")
    return redirect('scheduling:workorder-detail', pk=wo.pk)


# ── ServiceEvidence ───────────────────────────────────────────────────────────

from django.core.exceptions import PermissionDenied

@login_required
def evidence_create(request, wo_pk):
    """Upload bukti layanan untuk satu work order."""
    wo = get_object_or_404(WorkOrder, pk=wo_pk)

    # Check permission: Must have employee role
    if request.user.role == 'EMPLOYEE':
        if not hasattr(request.user, 'employee'):
            raise PermissionDenied
    elif request.user.role == 'CUSTOMER':
        raise PermissionDenied

    if hasattr(wo, 'service_evidence'):
        if wo.status == 'REJECTED':
            wo.service_evidence.delete()
        else:
            messages.warning(request, 'Bukti layanan sudah ada.')
            return redirect('scheduling:workorder-detail', pk=wo.pk)

    if request.method == 'POST':
        # File validation
        photo_before = request.FILES.get('photo_before')
        photo_during = request.FILES.get('photo_during')
        photo_after = request.FILES.get('photo_after')
        signature = request.FILES.get('signature')
        
        # Max size validation: 5MB
        max_size = 5 * 1024 * 1024
        allowed_exts = ['.jpg', '.jpeg', '.png', '.webp']
        
        for img in [photo_before, photo_during, photo_after]:
            if img:
                if img.size > max_size:
                    messages.error(request, f"File {img.name} melebihi batas ukuran 5MB.")
                    return render(request, 'scheduling/evidence_form.html', {'wo': wo, 'title': f"Upload Bukti Layanan — {wo.wo_number}"})
                import os
                ext = os.path.splitext(img.name)[1].lower()
                if ext not in allowed_exts:
                    messages.error(request, f"Format file {img.name} tidak didukung. Gunakan JPG, JPEG, PNG, atau WEBP.")
                    return render(request, 'scheduling/evidence_form.html', {'wo': wo, 'title': f"Upload Bukti Layanan — {wo.wo_number}"})

        evidence = ServiceEvidence.objects.create(
            work_order=wo,
            photo_before=photo_before,
            photo_during=photo_during,
            photo_after=photo_after,
            signature=signature,
            latitude=request.POST.get('latitude') or None,
            longitude=request.POST.get('longitude') or None,
            notes=request.POST.get('notes', ''),
        )
        
        # Update septic tank condition
        condition = request.POST.get('condition')
        if condition and wo.schedule and wo.schedule.service_period and wo.schedule.service_period.septic_tank:
            st = wo.schedule.service_period.septic_tank
            st.condition = condition
            st.save(update_fields=['condition', 'updated_at'])
        
        # Update work order status
        if request.user.role == 'EMPLOYEE' and hasattr(request.user, 'employee'):
            wo.employee = request.user.employee
        wo.status = 'SUBMITTED'
        wo.submitted_at = timezone.now()
        wo.volume_m3 = request.POST.get('volume_m3') or None
        wo.notes = request.POST.get('notes', '')
        wo.save(update_fields=['status', 'submitted_at', 'volume_m3', 'notes', 'employee', 'updated_at'])
        
        from core.models import log_audit
        log_audit(request.user, 'UPLOAD_ATTACHMENT', 'ServiceEvidence', evidence.pk, f"Mengunggah bukti layanan untuk WO {wo.wo_number}", request)
        log_audit(request.user, 'SUBMIT_WORK', 'WorkOrder', wo.pk, f"Mengajukan verifikasi untuk WO {wo.wo_number}", request)

        messages.success(request, 'Bukti layanan berhasil dikirim untuk verifikasi.')
        return redirect('scheduling:workorder-detail', pk=wo.pk)

    from core.models import SepticTank
    return render(request, 'scheduling/evidence_form.html', {
        'wo': wo,
        'title': f"Upload Bukti Layanan — {wo.wo_number}",
        'conditions': SepticTank.CONDITION_CHOICES,
    })


from django.db import transaction

@admin_required
def workorder_verify(request, pk):
    """Verifikasi hasil pekerjaan penyedotan tinja oleh Admin."""
    wo = get_object_or_404(WorkOrder, pk=pk)
    
    if wo.status != 'SUBMITTED':
        messages.warning(request, f"Work Order {wo.wo_number} tidak sedang menunggu verifikasi.")
        return redirect('scheduling:workorder-detail', pk=wo.pk)
        
    with transaction.atomic():
        wo.status = 'VERIFIED'
        wo.verified_by = request.user
        wo.verified_at = timezone.now()
        wo.save(update_fields=['status', 'verified_by', 'verified_at', 'updated_at'])
        
        # Update schedule status
        schedule = wo.schedule
        schedule.status = 'COMPLETED'
        schedule.save(update_fields=['status', 'updated_at'])
        
        # Update service period status
        period = schedule.service_period
        period.service_status = 'COMPLETED'
        period.save(update_fields=['service_status', 'updated_at'])
        
        # Update septic tank last_service_date
        septic_tank = period.septic_tank
        septic_tank.last_service_date = timezone.now().date()
        septic_tank.save(update_fields=['last_service_date', 'updated_at'])
        
        # Audit logging
        from core.models import log_audit
        log_audit(request.user, 'VERIFY_WORK', 'WorkOrder', wo.pk, f"Verifikasi sukses untuk Work Order {wo.wo_number}", request)
        
    messages.success(request, f"Pekerjaan untuk Work Order {wo.wo_number} berhasil diverifikasi.")
    return redirect('scheduling:workorder-detail', pk=wo.pk)


@admin_required
def workorder_reject(request, pk):
    """Menolak hasil pekerjaan penyedotan tinja oleh Admin."""
    wo = get_object_or_404(WorkOrder, pk=pk)
    
    if wo.status != 'SUBMITTED':
        messages.warning(request, f"Work Order {wo.wo_number} tidak sedang menunggu verifikasi.")
        return redirect('scheduling:workorder-detail', pk=wo.pk)
        
    if request.method == 'POST':
        reason = request.POST.get('rejection_reason', '').strip()
        if not reason:
            messages.error(request, "Alasan penolakan wajib diisi.")
            return redirect('scheduling:workorder-detail', pk=wo.pk)
            
        wo.status = 'REJECTED'
        wo.rejection_reason = reason
        wo.save(update_fields=['status', 'rejection_reason', 'updated_at'])
        
        # Audit logging
        from core.models import log_audit
        log_audit(request.user, 'REJECT_WORK', 'WorkOrder', wo.pk, f"Penolakan Work Order {wo.wo_number}: {reason}", request)
        
        messages.success(request, f"Pekerjaan untuk Work Order {wo.wo_number} telah ditolak.")
        
    return redirect('scheduling:workorder-detail', pk=wo.pk)

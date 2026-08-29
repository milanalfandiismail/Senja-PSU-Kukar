from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, CreateView, UpdateView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from core.permissions import AdminRequiredMixin, StaffRequiredMixin
from django.core.exceptions import PermissionDenied
from django.urls import reverse_lazy
from django.db.models import Q

from .models import House, SepticTank


# ── Auth ──────────────────────────────────────────────────────────────────────

def login_view(request):
    from django.contrib.auth.forms import AuthenticationForm
    if request.user.is_authenticated:
        return redirect('dashboard:index')
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect(request.GET.get('next', 'dashboard:index'))
        else:
            messages.error(request, 'Username atau password salah.')
    return render(request, 'auth/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    messages.success(request, 'Anda telah keluar dari sistem.')
    return redirect('core:login')



# ── House ─────────────────────────────────────────────────────────────────────

class HouseListView(StaffRequiredMixin, ListView):
    model = House
    template_name = 'core/house_list.html'
    context_object_name = 'houses'
    paginate_by = 20

    def get_queryset(self):
        qs = House.objects.select_related('septic_tank').order_by('rt', 'rw', 'address')
        q = self.request.GET.get('q', '')
        if q:
            qs = qs.filter(
                Q(address__icontains=q) |
                Q(head_of_family__icontains=q) |
                Q(nik__icontains=q) |
                Q(phone__icontains=q)
            )
        rt_rw = self.request.GET.get('area', '')
        if rt_rw and '/' in rt_rw:
            try:
                rt_val, rw_val = rt_rw.split('/')
                qs = qs.filter(rt=rt_val, rw=rw_val)
            except ValueError:
                pass
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        # Fetch unique RT/RW from active houses to populate area filter
        unique_areas = House.objects.filter(status='ACTIVE').values('rt', 'rw').distinct().order_by('rt', 'rw')
        areas_list = []
        for ua in unique_areas:
            areas_list.append({
                'pk': f"{ua['rt']}/{ua['rw']}",
                'rt': ua['rt'],
                'rw': ua['rw'],
            })
        ctx['areas'] = areas_list
        ctx['q'] = self.request.GET.get('q', '')
        ctx['area_filter'] = self.request.GET.get('area', '')
        return ctx



class HouseDetailView(LoginRequiredMixin, DetailView):
    model = House
    template_name = 'core/house_detail.html'
    context_object_name = 'house'

    def get_queryset(self):
        return House.objects.select_related('septic_tank')

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        if self.request.user.role == 'CUSTOMER' and obj.user != self.request.user:
            raise PermissionDenied
        return obj

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        if hasattr(self.object, 'septic_tank'):
            ctx['service_periods'] = self.object.septic_tank.service_periods.select_related(
                'service_plan'
            ).order_by('-start_date')
        return ctx


from django.contrib.auth.mixins import LoginRequiredMixin

class HouseCreateView(LoginRequiredMixin, CreateView):
    model = House
    template_name = 'core/house_form.html'
    success_url = reverse_lazy('core:house-list')

    def get_form_class(self):
        from django.forms import modelform_factory
        if self.request.user.role == 'ADMIN':
            fields = [
                'head_of_family', 'family_name', 'nik', 'phone', 'email', 'user',
                'address', 'house_number', 'rt', 'rw', 'kelurahan', 'kecamatan',
                'kabupaten', 'provinsi', 'latitude', 'longitude', 'status'
            ]
        else:
            fields = [
                'head_of_family', 'family_name', 'nik', 'phone', 'email',
                'address', 'house_number', 'rt', 'rw', 'kelurahan', 'kecamatan',
                'kabupaten', 'provinsi'
            ]
        return modelform_factory(self.model, fields=fields)

    def form_valid(self, form):
        if self.request.user.role == 'CUSTOMER':
            form.instance.user = self.request.user
            form.instance.verification_status = 'PENDING'
        else:
            form.instance.verification_status = 'VERIFIED'

        response = super().form_valid(form)
        
        # Audit log
        from core.models import log_audit
        log_audit(
            user=self.request.user,
            action='CREATE_HOUSE',
            object_type='House',
            object_id=str(self.object.pk),
            details=f"Pendaftaran rumah mandiri oleh {self.request.user.username}" if self.request.user.role == 'CUSTOMER' else "Pendaftaran rumah oleh admin",
            request=self.request
        )
        messages.success(self.request, 'Data rumah berhasil ditambahkan.')
        return response

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['title'] = 'Tambah Rumah'
        return ctx


class HouseUpdateView(LoginRequiredMixin, UpdateView):
    model = House
    template_name = 'core/house_form.html'

    def dispatch(self, request, *args, **kwargs):
        obj = self.get_object()
        if request.user.role != 'ADMIN' and obj.user != request.user:
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)

    def get_form_class(self):
        from django.forms import modelform_factory
        if self.request.user.role == 'ADMIN':
            fields = [
                'head_of_family', 'family_name', 'nik', 'phone', 'email', 'user',
                'address', 'house_number', 'rt', 'rw', 'kelurahan', 'kecamatan',
                'kabupaten', 'provinsi', 'latitude', 'longitude', 'status'
            ]
        else:
            fields = [
                'head_of_family', 'family_name', 'nik', 'phone', 'email',
                'address', 'house_number', 'rt', 'rw', 'kelurahan', 'kecamatan',
                'kabupaten', 'provinsi'
            ]
        return modelform_factory(self.model, fields=fields)

    def get_success_url(self):
        return reverse_lazy('core:house-detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        if self.request.user.role == 'CUSTOMER':
            form.instance.verification_status = 'PENDING'
            
        response = super().form_valid(form)
        
        # Log Audit
        from core.models import log_audit
        log_audit(
            user=self.request.user,
            action='UPDATE_HOUSE',
            object_type='House',
            object_id=str(self.object.pk),
            details=f"Perbaruan data rumah oleh {self.request.user.username}",
            request=self.request
        )
        messages.success(self.request, 'Data rumah berhasil diperbarui.')
        return response

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['title'] = f"Edit Rumah: {self.object.address}"
        return ctx


# ── Legacy Redirects ──────────────────────────────────────────────────────────

def legacy_masyarakat_redirect(request, pk=None, action=None):
    messages.info(request, "Data Masyarakat sekarang dikelola langsung di dalam data Rumah.")
    if pk:
        house = House.objects.filter(customer_id=pk).first()
        if house:
            return redirect('core:house-detail', pk=house.pk)
    return redirect('core:house-list')


def legacy_wilayah_redirect(request, pk=None):
    messages.info(request, "Data Wilayah sekarang dikelola langsung di dalam data Rumah.")
    return redirect('core:house-list')



# ── SepticTank ────────────────────────────────────────────────────────────────

class SepticTankCreateView(AdminRequiredMixin, CreateView):
    model = SepticTank
    template_name = 'core/septictank_form.html'
    fields = ['capacity_m3', 'tank_type', 'condition', 'construction_year', 'last_service_date']

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['house'] = get_object_or_404(House, pk=self.kwargs['house_pk'])
        ctx['title'] = 'Tambah Data Septic Tank'
        return ctx

    def form_valid(self, form):
        house = get_object_or_404(House, pk=self.kwargs['house_pk'])
        form.instance.house = house
        messages.success(self.request, 'Data septic tank berhasil ditambahkan.')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('core:house-detail', kwargs={'pk': self.kwargs['house_pk']})


class SepticTankUpdateView(AdminRequiredMixin, UpdateView):
    model = SepticTank
    template_name = 'core/septictank_form.html'
    fields = ['capacity_m3', 'tank_type', 'condition', 'construction_year', 'last_service_date']

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['house'] = self.object.house
        ctx['title'] = 'Edit Data Septic Tank'
        return ctx

    def form_valid(self, form):
        messages.success(self.request, 'Data septic tank berhasil diperbarui.')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('core:house-detail', kwargs={'pk': self.object.house.pk})


from .models import AuditLog

class AuditLogListView(AdminRequiredMixin, ListView):
    model = AuditLog
    template_name = 'core/audit_log_list.html'
    context_object_name = 'audit_logs'
    paginate_by = 30

    def get_queryset(self):
        qs = AuditLog.objects.select_related('user').order_by('-created_at')
        
        # Filtering
        action = self.request.GET.get('action', '')
        if action:
            qs = qs.filter(action=action)
            
        username = self.request.GET.get('username', '')
        if username:
            qs = qs.filter(user__username__icontains=username)
            
        start_date = self.request.GET.get('start_date', '')
        if start_date:
            qs = qs.filter(created_at__date__gte=start_date)
            
        end_date = self.request.GET.get('end_date', '')
        if end_date:
            qs = qs.filter(created_at__date__lte=end_date)
            
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['action_filter'] = self.request.GET.get('action', '')
        ctx['username_filter'] = self.request.GET.get('username', '')
        ctx['start_date_filter'] = self.request.GET.get('start_date', '')
        ctx['end_date_filter'] = self.request.GET.get('end_date', '')
        
        # Action choices for filter dropdown
        ctx['action_choices'] = AuditLog.objects.values_list('action', flat=True).distinct().order_by('action')
        return ctx


from core.permissions import admin_required
from django.db import transaction

@admin_required
def house_verify(request, pk):
    """Verifikasi pendaftaran rumah oleh Admin."""
    from django.utils import timezone
    house = get_object_or_404(House, pk=pk)
    
    if house.verification_status != 'PENDING':
        messages.warning(request, f"Rumah {house.head_of_family} tidak sedang menunggu verifikasi.")
        return redirect('core:house-detail', pk=house.pk)
        
    with transaction.atomic():
        house.verification_status = 'VERIFIED'
        house.verified_by = request.user
        house.verified_at = timezone.now()
        house.save(update_fields=['verification_status', 'verified_by', 'verified_at', 'updated_at'])
        
        # Log Audit
        from core.models import log_audit
        log_audit(
            user=request.user,
            action='VERIFY_HOUSE',
            object_type='House',
            object_id=str(house.pk),
            details=f"Pendaftaran rumah {house.head_of_family} disetujui oleh admin.",
            request=request
        )
        
    messages.success(request, f"Rumah {house.head_of_family} berhasil diverifikasi.")
    return redirect('core:house-detail', pk=house.pk)


@admin_required
def house_reject(request, pk):
    """Menolak pendaftaran rumah oleh Admin dengan menyertakan alasan."""
    from django.utils import timezone
    house = get_object_or_404(House, pk=pk)
    
    if house.verification_status != 'PENDING':
        messages.warning(request, f"Rumah {house.head_of_family} tidak sedang menunggu verifikasi.")
        return redirect('core:house-detail', pk=house.pk)
        
    if request.method == 'POST':
        reason = request.POST.get('rejection_reason', '').strip()
        if not reason:
            messages.error(request, 'Anda wajib menyertakan alasan penolakan.')
            return redirect('core:house-detail', pk=house.pk)
            
        with transaction.atomic():
            house.verification_status = 'REJECTED'
            house.rejection_reason = reason
            house.verified_by = request.user
            house.verified_at = timezone.now()
            house.save(update_fields=['verification_status', 'rejection_reason', 'verified_by', 'verified_at', 'updated_at'])
            
            # Log Audit
            from core.models import log_audit
            log_audit(
                user=request.user,
                action='REJECT_HOUSE',
                object_type='House',
                object_id=str(house.pk),
                details=f"Pendaftaran rumah {house.head_of_family} ditolak oleh admin. Alasan: {reason}",
                request=request
            )
            
        messages.success(request, f"Pendaftaran rumah {house.head_of_family} ditolak.")
    return redirect('core:house-detail', pk=house.pk)

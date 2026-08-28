from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, CreateView, UpdateView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.db.models import Q

from .models import Customer, Area, House, SepticTank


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


# ── Customer ──────────────────────────────────────────────────────────────────

class CustomerListView(LoginRequiredMixin, ListView):
    model = Customer
    template_name = 'core/customer_list.html'
    context_object_name = 'customers'
    paginate_by = 20

    def get_queryset(self):
        qs = Customer.objects.all().order_by('name')
        q = self.request.GET.get('q', '')
        if q:
            qs = qs.filter(
                Q(name__icontains=q) | Q(nik__icontains=q) | Q(phone__icontains=q)
            )
        status = self.request.GET.get('status', '')
        if status:
            qs = qs.filter(status=status)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['q'] = self.request.GET.get('q', '')
        ctx['status_filter'] = self.request.GET.get('status', '')
        return ctx


class CustomerDetailView(LoginRequiredMixin, DetailView):
    model = Customer
    template_name = 'core/customer_detail.html'
    context_object_name = 'customer'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['houses'] = self.object.houses.select_related('area', 'septic_tank').all()
        return ctx


class CustomerCreateView(LoginRequiredMixin, CreateView):
    model = Customer
    template_name = 'core/customer_form.html'
    fields = ['nik', 'name', 'phone', 'email', 'status']
    success_url = reverse_lazy('core:customer-list')

    def form_valid(self, form):
        messages.success(self.request, f"Masyarakat '{form.instance.name}' berhasil ditambahkan.")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['title'] = 'Tambah Masyarakat'
        return ctx


class CustomerUpdateView(LoginRequiredMixin, UpdateView):
    model = Customer
    template_name = 'core/customer_form.html'
    fields = ['nik', 'name', 'phone', 'email', 'status']

    def get_success_url(self):
        return reverse_lazy('core:customer-detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Data masyarakat berhasil diperbarui.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['title'] = f"Edit: {self.object.name}"
        return ctx


# ── Area ──────────────────────────────────────────────────────────────────────

class AreaListView(LoginRequiredMixin, ListView):
    model = Area
    template_name = 'core/area_list.html'
    context_object_name = 'areas'
    paginate_by = 30

    def get_queryset(self):
        qs = Area.objects.all()
        q = self.request.GET.get('q', '')
        if q:
            qs = qs.filter(Q(kelurahan__icontains=q) | Q(rt__icontains=q) | Q(rw__icontains=q))
        return qs


class AreaCreateView(LoginRequiredMixin, CreateView):
    model = Area
    template_name = 'core/area_form.html'
    fields = ['kelurahan', 'rt', 'rw', 'status']
    success_url = reverse_lazy('core:area-list')

    def form_valid(self, form):
        messages.success(self.request, 'Wilayah berhasil ditambahkan.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['title'] = 'Tambah Wilayah RT/RW'
        return ctx


class AreaUpdateView(LoginRequiredMixin, UpdateView):
    model = Area
    template_name = 'core/area_form.html'
    fields = ['kelurahan', 'rt', 'rw', 'status']
    success_url = reverse_lazy('core:area-list')

    def form_valid(self, form):
        messages.success(self.request, 'Wilayah berhasil diperbarui.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['title'] = f"Edit: {self.object}"
        return ctx


# ── House ─────────────────────────────────────────────────────────────────────

class HouseListView(LoginRequiredMixin, ListView):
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
        area_id = self.request.GET.get('area', '')
        if area_id:
            try:
                area_obj = Area.objects.get(pk=area_id)
                qs = qs.filter(rt=area_obj.rt, rw=area_obj.rw, kelurahan=area_obj.kelurahan)
            except (Area.DoesNotExist, ValueError):
                pass
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['areas'] = Area.objects.filter(status='ACTIVE').order_by('rt', 'rw')
        ctx['q'] = self.request.GET.get('q', '')
        ctx['area_filter'] = self.request.GET.get('area', '')
        return ctx


class HouseDetailView(LoginRequiredMixin, DetailView):
    model = House
    template_name = 'core/house_detail.html'
    context_object_name = 'house'

    def get_queryset(self):
        return House.objects.select_related('septic_tank')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        if hasattr(self.object, 'septic_tank'):
            ctx['service_periods'] = self.object.septic_tank.service_periods.select_related(
                'service_plan'
            ).order_by('-start_date')
        return ctx


class HouseCreateView(LoginRequiredMixin, CreateView):
    model = House
    template_name = 'core/house_form.html'
    fields = [
        'head_of_family', 'family_name', 'nik', 'phone', 'email', 'user',
        'address', 'house_number', 'rt', 'rw', 'kelurahan', 'kecamatan',
        'kabupaten', 'provinsi', 'latitude', 'longitude', 'status'
    ]
    success_url = reverse_lazy('core:house-list')

    def form_valid(self, form):
        messages.success(self.request, 'Data rumah berhasil ditambahkan.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['title'] = 'Tambah Rumah'
        return ctx


class HouseUpdateView(LoginRequiredMixin, UpdateView):
    model = House
    template_name = 'core/house_form.html'
    fields = [
        'head_of_family', 'family_name', 'nik', 'phone', 'email', 'user',
        'address', 'house_number', 'rt', 'rw', 'kelurahan', 'kecamatan',
        'kabupaten', 'provinsi', 'latitude', 'longitude', 'status'
    ]

    def get_success_url(self):
        return reverse_lazy('core:house-detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Data rumah berhasil diperbarui.')
        return super().form_valid(form)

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

class SepticTankCreateView(LoginRequiredMixin, CreateView):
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


class SepticTankUpdateView(LoginRequiredMixin, UpdateView):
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

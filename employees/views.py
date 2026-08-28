from django import forms
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Count, Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView, UpdateView

from core.permissions import AdminRequiredMixin
from .models import Employee

User = get_user_model()
app_name = 'employees'


# ── Forms ─────────────────────────────────────────────────────────────────────

class EmployeeCreateForm(forms.ModelForm):
    username = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        help_text="Username untuk login petugas"
    )
    password = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        help_text="Password untuk login petugas"
    )

    class Meta:
        model = Employee
        fields = ['employee_code', 'name', 'phone', 'employee_role', 'status', 'username', 'password']
        widgets = {
            'employee_code': forms.TextInput(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'employee_role': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Username sudah digunakan.")
        return username


class EmployeeUpdateForm(forms.ModelForm):
    new_password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        help_text="Kosongkan jika tidak ingin mengubah password"
    )

    class Meta:
        model = Employee
        fields = ['employee_code', 'name', 'phone', 'employee_role', 'status', 'new_password']
        widgets = {
            'employee_code': forms.TextInput(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'employee_role': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }


# ── Views ─────────────────────────────────────────────────────────────────────

class EmployeeListView(AdminRequiredMixin, ListView):
    model = Employee
    template_name = 'employees/employee_list.html'
    context_object_name = 'employees'
    paginate_by = 20

    def get_queryset(self):
        return Employee.objects.annotate(
            total_wo=Count('work_orders'),
            verified_wo=Count('work_orders', filter=Q(work_orders__status='VERIFIED')),
            submitted_wo=Count('work_orders', filter=Q(work_orders__status='SUBMITTED')),
            rejected_wo=Count('work_orders', filter=Q(work_orders__status='REJECTED')),
        ).order_by('employee_code')


class EmployeeCreateView(AdminRequiredMixin, CreateView):
    model = Employee
    form_class = EmployeeCreateForm
    template_name = 'employees/employee_form.html'
    success_url = reverse_lazy('employees:employee-list')

    def form_valid(self, form):
        username = form.cleaned_data['username']
        password = form.cleaned_data['password']
        
        with transaction.atomic():
            user = User.objects.create_user(username=username, password=password, role='EMPLOYEE')
            form.instance.user = user
            response = super().form_valid(form)
            
            # Audit logging
            from core.models import log_audit
            log_audit(self.request.user, 'CREATE_EMPLOYEE', 'Employee', self.object.pk, f"Membuat petugas {self.object.name} (Kode: {self.object.employee_code}) dengan username {username}", self.request)
            
        messages.success(self.request, 'Petugas dan akun login berhasil ditambahkan.')
        return response

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['title'] = 'Tambah Petugas'
        return ctx


class EmployeeUpdateView(AdminRequiredMixin, UpdateView):
    model = Employee
    form_class = EmployeeUpdateForm
    template_name = 'employees/employee_form.html'
    success_url = reverse_lazy('employees:employee-list')

    def form_valid(self, form):
        status = form.cleaned_data['status']
        new_password = form.cleaned_data.get('new_password')
        employee = form.instance
        user = employee.user
        
        action_type = 'UPDATE_EMPLOYEE'
        details = f"Memperbarui data petugas {employee.name}"
        
        with transaction.atomic():
            if user:
                if status == 'INACTIVE' and user.is_active:
                    user.is_active = False
                    user.save(update_fields=['is_active'])
                    action_type = 'DISABLE_EMPLOYEE'
                    details = f"Menonaktifkan akun petugas {employee.name}"
                elif status == 'ACTIVE' and not user.is_active:
                    user.is_active = True
                    user.save(update_fields=['is_active'])
                    action_type = 'ENABLE_EMPLOYEE'
                    details = f"Mengaktifkan kembali akun petugas {employee.name}"
                    
                if new_password:
                    user.set_password(new_password)
                    user.save()
                    details += " (Reset Password)"
            
            response = super().form_valid(form)
            
            # Audit logging
            from core.models import log_audit
            log_audit(self.request.user, action_type, 'Employee', employee.pk, details, self.request)
            
        messages.success(self.request, 'Data petugas berhasil diperbarui.')
        return response

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['title'] = f"Edit: {self.object.name}"
        return ctx

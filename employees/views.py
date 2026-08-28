from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, CreateView, UpdateView
from django.contrib import messages
from django.urls import reverse_lazy
from .models import Employee

app_name = 'employees'


class EmployeeListView(LoginRequiredMixin, ListView):
    model = Employee
    template_name = 'employees/employee_list.html'
    context_object_name = 'employees'
    paginate_by = 20


class EmployeeCreateView(LoginRequiredMixin, CreateView):
    model = Employee
    template_name = 'employees/employee_form.html'
    fields = ['name', 'phone', 'employee_role', 'status']
    success_url = reverse_lazy('employees:employee-list')

    def form_valid(self, form):
        messages.success(self.request, 'Petugas berhasil ditambahkan.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['title'] = 'Tambah Petugas'
        return ctx


class EmployeeUpdateView(LoginRequiredMixin, UpdateView):
    model = Employee
    template_name = 'employees/employee_form.html'
    fields = ['name', 'phone', 'employee_role', 'status']
    success_url = reverse_lazy('employees:employee-list')

    def form_valid(self, form):
        messages.success(self.request, 'Data petugas berhasil diperbarui.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['title'] = f"Edit: {self.object.name}"
        return ctx

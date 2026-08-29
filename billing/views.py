from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from core.permissions import AdminRequiredMixin, admin_required
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.urls import reverse_lazy
from django.db.models import Q, Sum
from django.utils import timezone
from dateutil.relativedelta import relativedelta

from .models import ServicePlan, ServicePeriod, Invoice, Payment
from .services import generate_invoices, process_payment
from core.models import SepticTank


# ── ServicePlan ───────────────────────────────────────────────────────────────

class ServicePlanListView(LoginRequiredMixin, ListView):
    model = ServicePlan
    template_name = 'billing/plan_list.html'
    context_object_name = 'plans'


class ServicePlanCreateView(AdminRequiredMixin, CreateView):
    model = ServicePlan
    template_name = 'billing/plan_form.html'
    fields = ['plan_code', 'plan_name', 'total_amount', 'service_interval',
              'service_interval_unit', 'payment_period', 'payment_frequency', 'status']
    success_url = reverse_lazy('billing:plan-list')

    def form_valid(self, form):
        messages.success(self.request, 'Paket layanan berhasil ditambahkan.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['title'] = 'Tambah Paket Layanan'
        return ctx


class ServicePlanUpdateView(AdminRequiredMixin, UpdateView):
    model = ServicePlan
    template_name = 'billing/plan_form.html'
    fields = ['plan_code', 'plan_name', 'total_amount', 'service_interval',
              'service_interval_unit', 'payment_period', 'payment_frequency', 'status']
    success_url = reverse_lazy('billing:plan-list')

    def form_valid(self, form):
        messages.success(self.request, 'Paket layanan berhasil diperbarui.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['title'] = f"Edit: {self.object.plan_name}"
        return ctx


# ── ServicePeriod ─────────────────────────────────────────────────────────────

class ServicePeriodListView(LoginRequiredMixin, ListView):
    model = ServicePeriod
    template_name = 'billing/period_list.html'
    context_object_name = 'periods'
    paginate_by = 20

    def get_queryset(self):
        qs = ServicePeriod.objects.select_related(
            'septic_tank__house',
            'service_plan',
        ).order_by('-created_at')

        q = self.request.GET.get('q', '')
        if q:
            qs = qs.filter(
                Q(septic_tank__house__head_of_family__icontains=q) |
                Q(septic_tank__house__nik__icontains=q) |
                Q(septic_tank__house__phone__icontains=q) |
                Q(septic_tank__house__address__icontains=q)
            )
        ps = self.request.GET.get('payment_status', '')
        if ps:
            qs = qs.filter(payment_status=ps)
        ss = self.request.GET.get('service_status', '')
        if ss:
            qs = qs.filter(service_status=ss)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['q'] = self.request.GET.get('q', '')
        ctx['payment_status_filter'] = self.request.GET.get('payment_status', '')
        ctx['service_status_filter'] = self.request.GET.get('service_status', '')
        return ctx


class ServicePeriodDetailView(LoginRequiredMixin, DetailView):
    model = ServicePeriod
    template_name = 'billing/period_detail.html'
    context_object_name = 'period'

    def get_queryset(self):
        return ServicePeriod.objects.select_related(
            'septic_tank__house',
            'service_plan',
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['invoices'] = self.object.invoices.order_by('period_start')
        ctx['paid_count'] = self.object.invoices.filter(status='PAID').count()
        ctx['total_count'] = self.object.invoices.count()
        if ctx['total_count'] > 0:
            ctx['progress_pct'] = int(ctx['paid_count'] / ctx['total_count'] * 100)
        else:
            ctx['progress_pct'] = 0
        return ctx


@admin_required
def service_period_create(request):
    """Create ServicePeriod + auto-generate 36 invoices."""
    if request.method == 'POST':
        septic_tank_id = request.POST.get('septic_tank')
        plan_id = request.POST.get('service_plan')
        start_date_str = request.POST.get('start_date')

        from datetime import date
        try:
            start_date = date.fromisoformat(start_date_str)
        except (TypeError, ValueError):
            messages.error(request, 'Tanggal mulai tidak valid.')
            return redirect('billing:period-create')

        septic_tank = get_object_or_404(SepticTank, pk=septic_tank_id)
        plan = get_object_or_404(ServicePlan, pk=plan_id)

        end_date = start_date + relativedelta(months=plan.payment_period) - relativedelta(days=1)
        service_due_date = end_date + relativedelta(months=1)

        period = ServicePeriod.objects.create(
            septic_tank=septic_tank,
            service_plan=plan,
            start_date=start_date,
            end_date=end_date,
            service_due_date=service_due_date,
            total_amount=plan.total_amount,
            paid_amount=0,
            remaining_amount=plan.total_amount,
            payment_status='UNPAID',
            service_status='UPCOMING',
        )
        generate_invoices(period)
        messages.success(
            request,
            f"Periode layanan berhasil dibuat dengan {plan.payment_period} tagihan bulanan."
        )
        return redirect('billing:period-detail', pk=period.pk)

    tanks = SepticTank.objects.select_related('house').all()
    plans = ServicePlan.objects.filter(status='ACTIVE')
    return render(request, 'billing/period_form.html', {
        'tanks': tanks,
        'plans': plans,
        'title': 'Buat Periode Layanan',
        'today': timezone.now().date(),
    })


# ── Invoice ───────────────────────────────────────────────────────────────────

class InvoiceListView(LoginRequiredMixin, ListView):
    model = Invoice
    template_name = 'billing/invoice_list.html'
    context_object_name = 'invoices'
    paginate_by = 30

    def get_queryset(self):
        qs = Invoice.objects.select_related(
            'service_period__septic_tank__house',
        ).order_by('-period_start')

        q = self.request.GET.get('q', '')
        if q:
            qs = qs.filter(
                Q(invoice_number__icontains=q) |
                Q(service_period__septic_tank__house__head_of_family__icontains=q) |
                Q(service_period__septic_tank__house__nik__icontains=q) |
                Q(service_period__septic_tank__house__phone__icontains=q)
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


class InvoiceDetailView(LoginRequiredMixin, DetailView):
    model = Invoice
    template_name = 'billing/invoice_detail.html'
    context_object_name = 'invoice'

    def get_queryset(self):
        return Invoice.objects.select_related(
            'service_period__septic_tank__house',
            'service_period__service_plan',
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['payments'] = self.object.payments.all()
        return ctx


# ── Payment ───────────────────────────────────────────────────────────────────

class PaymentListView(LoginRequiredMixin, ListView):
    model = Payment
    template_name = 'billing/payment_list.html'
    context_object_name = 'payments'
    paginate_by = 30

    def get_queryset(self):
        return Payment.objects.select_related(
            'invoice__service_period__septic_tank__house'
        ).order_by('-paid_at')


@admin_required
def payment_create(request, invoice_pk):
    """Catat pembayaran untuk satu invoice."""
    invoice = get_object_or_404(
        Invoice.objects.select_related(
            'service_period__septic_tank__house',
            'service_period__service_plan',
        ),
        pk=invoice_pk
    )

    if invoice.status == 'PAID':
        messages.warning(request, f"Invoice {invoice.invoice_number} sudah lunas.")
        return redirect('billing:invoice-detail', pk=invoice.pk)

    if request.method == 'POST':
        method = request.POST.get('payment_method', 'CASH')
        reference = request.POST.get('reference_number', '')
        notes = request.POST.get('notes', '')
        verified_by = request.user.get_full_name() or request.user.username

        try:
            process_payment(
                invoice=invoice,
                amount=invoice.amount,
                method=method,
                reference=reference,
                notes=notes,
                verified_by=verified_by,
            )
            messages.success(
                request,
                f"Pembayaran invoice {invoice.invoice_number} berhasil dicatat."
            )
        except ValueError as e:
            messages.error(request, str(e))

        return redirect('billing:invoice-detail', pk=invoice.pk)

    return render(request, 'billing/payment_form.html', {
        'invoice': invoice,
        'title': f"Catat Pembayaran — {invoice.invoice_number}",
    })


from core.permissions import customer_required, admin_required
from core.models import House
from django.db import transaction

@customer_required
def user_payment_create(request):
    """Pengajuan pembayaran mandiri oleh Warga."""
    from decimal import Decimal
    user_houses = House.objects.filter(user=request.user, verification_status='VERIFIED')
    active_plans = ServicePlan.objects.filter(status='ACTIVE')
    
    if request.method == 'POST':
        house_id = request.POST.get('house_id')
        plan_id = request.POST.get('plan_id')
        payment_method = request.POST.get('payment_method')
        reference_number = request.POST.get('reference_number', '')
        notes = request.POST.get('notes', '')
        proof_image = request.FILES.get('proof_image')
        amount_str = request.POST.get('amount')
        
        # Validations
        if not house_id or not plan_id or not proof_image or not amount_str:
            messages.error(request, 'Semua field wajib diisi dan bukti pembayaran wajib diunggah.')
            return redirect('billing:user-payment-create')
            
        # File validations
        # Max size 5MB
        if proof_image.size > 5 * 1024 * 1024:
            messages.error(request, 'Ukuran file bukti pembayaran tidak boleh melebihi 5MB.')
            return redirect('billing:user-payment-create')
            
        # File type whitelist
        ext = proof_image.name.split('.')[-1].lower()
        if ext not in ['jpg', 'jpeg', 'png']:
            messages.error(request, 'Format file harus berupa gambar (JPG, JPEG, PNG).')
            return redirect('billing:user-payment-create')
            
        house = get_object_or_404(House, pk=house_id, user=request.user, verification_status='VERIFIED')
        plan = get_object_or_404(ServicePlan, pk=plan_id, status='ACTIVE')
        amount = Decimal(amount_str)
        
        with transaction.atomic():
            # Get or create septic tank
            st, _ = SepticTank.objects.get_or_create(
                house=house,
                defaults={
                    'capacity_m3': Decimal('3.00'),
                    'tank_type': 'CONVENTIONAL',
                    'condition': 'GOOD',
                }
            )
            
            # Get or create ServicePeriod
            period = ServicePeriod.objects.filter(septic_tank=st, service_plan=plan, status='ACTIVE').first()
            if not period:
                start_date = timezone.now().date().replace(day=1)
                end_date = start_date + relativedelta(months=plan.payment_period) - relativedelta(days=1)
                service_due = end_date + relativedelta(months=1)
                
                period = ServicePeriod.objects.create(
                    septic_tank=st,
                    service_plan=plan,
                    start_date=start_date,
                    end_date=end_date,
                    service_due_date=service_due,
                    total_amount=plan.total_amount,
                    paid_amount=Decimal('0'),
                    remaining_amount=plan.total_amount,
                    payment_status='UNPAID',
                    service_status='UPCOMING',
                )
                generate_invoices(period)
                
            # Find first unpaid invoice
            invoice = Invoice.objects.filter(service_period=period, status='UNPAID').order_by('period_start').first()
            if not invoice:
                messages.error(request, 'Semua tagihan untuk periode layanan ini sudah lunas.')
                return redirect('billing:user-payment-create')
                
            # Create Payment record in PENDING state
            payment = Payment.objects.create(
                invoice=invoice,
                amount=amount,
                payment_method=payment_method,
                reference_number=reference_number,
                proof_image=proof_image,
                user=request.user,
                service_plan=plan,
                status='PENDING',
                notes=notes
            )
            
            # Log Audit
            from core.models import log_audit
            log_audit(
                user=request.user,
                action='CREATE_PAYMENT',
                object_type='Payment',
                object_id=str(payment.pk),
                details=f"Pengajuan pembayaran Rp{amount:,.0f} oleh {request.user.username} untuk rumah {house.head_of_family}",
                request=request
            )
            
        messages.success(request, 'Pengajuan pembayaran Anda berhasil dikirim dan sedang menunggu verifikasi admin.')
        return redirect('dashboard:index')
        
    return render(request, 'billing/user_payment_form.html', {
        'houses': user_houses,
        'plans': active_plans,
        'title': 'Formulir Pembayaran Mandiri Warga'
    })


@admin_required
def payment_verify(request, pk):
    """Verifikasi pembayaran mandiri warga oleh Admin."""
    payment = get_object_or_404(Payment, pk=pk)
    
    if payment.status != 'PENDING':
        messages.warning(request, f"Pembayaran ini tidak sedang menunggu verifikasi.")
        return redirect('billing:payment-list')
        
    with transaction.atomic():
        payment.status = 'VERIFIED'
        payment.verified_by = request.user.username
        payment.save(update_fields=['status', 'verified_by', 'updated_at'])
        
        # Process the payment into the Invoice & ServicePeriod
        invoice = payment.invoice
        invoice.status = 'PAID'
        invoice.save(update_fields=['status', 'updated_at'])
        
        period = invoice.service_period
        period.paid_amount += payment.amount
        period.save() # Triggers the save override which calculates remaining_amount
        period.update_payment_status()
        
        # Log Audit
        from core.models import log_audit
        log_audit(
            user=request.user,
            action='VERIFY_PAYMENT',
            object_type='Payment',
            object_id=str(payment.pk),
            details=f"Pembayaran warga {payment.user.username} sebesar Rp{payment.amount:,.0f} disetujui.",
            request=request
        )
        
    messages.success(request, f"Pembayaran berhasil diverifikasi.")
    return redirect('billing:payment-list')


@admin_required
def payment_reject(request, pk):
    """Menolak pembayaran mandiri warga oleh Admin."""
    payment = get_object_or_404(Payment, pk=pk)
    
    if payment.status != 'PENDING':
        messages.warning(request, f"Pembayaran ini tidak sedang menunggu verifikasi.")
        return redirect('billing:payment-list')
        
    if request.method == 'POST':
        reason = request.POST.get('rejection_reason', '').strip()
        if not reason:
            messages.error(request, 'Anda wajib menyertakan alasan penolakan.')
            return redirect('billing:payment-list')
            
        with transaction.atomic():
            payment.status = 'REJECTED'
            payment.rejection_reason = reason
            payment.verified_by = request.user.username
            payment.save(update_fields=['status', 'rejection_reason', 'verified_by', 'updated_at'])
            
            # Log Audit
            from core.models import log_audit
            log_audit(
                user=request.user,
                action='REJECT_PAYMENT',
                object_type='Payment',
                object_id=str(payment.pk),
                details=f"Pembayaran warga {payment.user.username} sebesar Rp{payment.amount:,.0f} ditolak. Alasan: {reason}",
                request=request
            )
            
        messages.success(request, f"Pembayaran ditolak.")
    return redirect('billing:payment-list')

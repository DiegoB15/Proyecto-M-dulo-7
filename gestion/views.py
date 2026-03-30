
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
)
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.db import connection
from django.db.models import Sum, Count, Avg, Q
from django.contrib import messages
from decimal import Decimal

from .models import Cliente, Cuenta, Transaccion, Categoria
from .forms  import ClienteForm, CuentaForm, TransaccionForm, CategoriaForm


# ── Dashboard ─────────────────────────────────────────────────────────────────
class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'gestion/dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['total_clientes']      = Cliente.objects.filter(activo=True).count()  # pylint: disable=no-member
        ctx['total_cuentas']       = Cuenta.objects.filter(activa=True).count()   # pylint: disable=no-member
        ctx['total_transacciones'] = Transaccion.objects.count()                  # pylint: disable=no-member
        ctx['saldo_global']        = Cuenta.objects.filter(activa=True).aggregate(     # pylint: disable=no-member
                                        total=Sum('saldo'))['total'] or Decimal('0.00')
        ctx['ultimas_transacciones'] = (
            Transaccion.objects      # pylint: disable=no-member
            .select_related('cuenta', 'cuenta__cliente')
            .order_by('-fecha')[:5]
        )
        # Consulta SQL personalizada con cursor directo
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT tipo, COUNT(*) AS cantidad, SUM(monto) AS total
                FROM gestion_transaccion
                GROUP BY tipo
                ORDER BY total DESC
            """)
            ctx['resumen_por_tipo'] = cursor.fetchall()
        return ctx


# ── CRUD Clientes ─────────────────────────────────────────────────────────────
class ClienteListView(LoginRequiredMixin, ListView):
    model               = Cliente
    template_name       = 'gestion/cliente_list.html'
    context_object_name = 'clientes'
    paginate_by         = 10

    def get_queryset(self):
        qs = Cliente.objects.annotate(num_cuentas=Count('cuentas'))
        q  = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(Q(nombre__icontains=q) | Q(email__icontains=q))
        return qs

    def get_context_data(self, **kwargs):
        ctx    = super().get_context_data(**kwargs)
        ctx['q'] = self.request.GET.get('q', '')
        return ctx


class ClienteDetailView(LoginRequiredMixin, DetailView):
    model               = Cliente
    template_name       = 'gestion/cliente_detail.html'
    context_object_name = 'cliente'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        # Consulta personalizada con raw()
        ctx['cuentas_raw'] = Cliente.objects.raw(
            "SELECT * FROM gestion_cuenta WHERE cliente_id = %s AND activa = 1",
            [self.object.pk]
        )
        return ctx


class ClienteCreateView(LoginRequiredMixin, CreateView):
    model         = Cliente
    form_class    = ClienteForm
    template_name = 'gestion/cliente_form.html'
    success_url   = reverse_lazy('cliente_list')

    def form_valid(self, form):
        messages.success(self.request, (f'Cliente "{form.instance.nombre}" creado exitosamente.'))
        return super().form_valid(form)


class ClienteUpdateView(LoginRequiredMixin, UpdateView):
    model         = Cliente
    form_class    = ClienteForm
    template_name = 'gestion/cliente_form.html'
    success_url   = reverse_lazy('cliente_list')

    def form_valid(self, form):
        messages.success(self.request, (f'Cliente "{form.instance.nombre}" actualizado.'))
        return super().form_valid(form)


class ClienteDeleteView(LoginRequiredMixin, DeleteView):
    model               = Cliente
    template_name       = 'gestion/cliente_confirm_delete.html'
    success_url         = reverse_lazy('cliente_list')
    context_object_name = 'cliente'

    def form_valid(self, form):
        messages.warning(self.request, 'Cliente eliminado del sistema.')
        return super().form_valid(form)


# ── CRUD Cuentas ──────────────────────────────────────────────────────────────
class CuentaListView(LoginRequiredMixin, ListView):
    model               = Cuenta
    template_name       = 'gestion/cuenta_list.html'
    context_object_name = 'cuentas'
    paginate_by         = 10

    def get_queryset(self):
        return Cuenta.objects.select_related('cliente').order_by('-creada_en')   


class CuentaCreateView(LoginRequiredMixin, CreateView):
    model         = Cuenta
    form_class    = CuentaForm
    template_name = 'gestion/cuenta_form.html'
    success_url   = reverse_lazy('cuenta_list')

    def form_valid(self, form):
        messages.success(self.request, 'Cuenta creada exitosamente.')
        return super().form_valid(form)


class CuentaUpdateView(LoginRequiredMixin, UpdateView):
    model         = Cuenta
    form_class    = CuentaForm
    template_name = 'gestion/cuenta_form.html'
    success_url   = reverse_lazy('cuenta_list')

    def form_valid(self, form):
        messages.success(self.request, 'Cuenta actualizada.')
        return super().form_valid(form)


class CuentaDeleteView(LoginRequiredMixin, DeleteView):
    model               = Cuenta
    template_name       = 'gestion/cuenta_confirm_delete.html'
    success_url         = reverse_lazy('cuenta_list')
    context_object_name = 'cuenta'


# ── CRUD Transacciones ────────────────────────────────────────────────────────
class TransaccionListView(LoginRequiredMixin, ListView):
    model               = Transaccion
    template_name       = 'gestion/transaccion_list.html'
    context_object_name = 'transacciones'
    paginate_by         = 15

    def get_queryset(self):
        qs   = Transaccion.objects.select_related(
                'cuenta', 'cuenta__cliente').prefetch_related('categorias')
        tipo = self.request.GET.get('tipo')
        if tipo:
            qs = qs.filter(tipo=tipo)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['estadisticas'] = (
            Transaccion.objects.values('tipo')
            .annotate(cantidad=Count('id'), total=Sum('monto'), promedio=Avg('monto'))
            .order_by('-total')
        )
        ctx['tipo_seleccionado'] = self.request.GET.get('tipo', '')
        return ctx


class TransaccionCreateView(LoginRequiredMixin, CreateView):
    model         = Transaccion
    form_class    = TransaccionForm
    template_name = 'gestion/transaccion_form.html'
    success_url   = reverse_lazy('transaccion_list')

    def form_valid(self, form):
        messages.success(self.request, 'Transacción registrada exitosamente.')
        return super().form_valid(form)


class TransaccionUpdateView(LoginRequiredMixin, UpdateView):
    model         = Transaccion
    form_class    = TransaccionForm
    template_name = 'gestion/transaccion_form.html'
    success_url   = reverse_lazy('transaccion_list')


class TransaccionDeleteView(LoginRequiredMixin, DeleteView):
    model               = Transaccion
    template_name       = 'gestion/transaccion_confirm_delete.html'
    success_url         = reverse_lazy('transaccion_list')
    context_object_name = 'transaccion'


# ── CRUD Categorías ───────────────────────────────────────────────────────────
class CategoriaListView(LoginRequiredMixin, ListView):
    model               = Categoria
    template_name       = 'gestion/categoria_list.html'
    context_object_name = 'categorias'


class CategoriaCreateView(LoginRequiredMixin, CreateView):
    model         = Categoria
    form_class    = CategoriaForm
    template_name = 'gestion/categoria_form.html'
    success_url   = reverse_lazy('categoria_list')

    def form_valid(self, form):
        messages.success(self.request, (f'Categoría "{form.instance.nombre}" creada.'))
        return super().form_valid(form)


class CategoriaUpdateView(LoginRequiredMixin, UpdateView):
    model         = Categoria
    form_class    = CategoriaForm
    template_name = 'gestion/categoria_form.html'
    success_url   = reverse_lazy('categoria_list')


class CategoriaDeleteView(LoginRequiredMixin, DeleteView):
    model               = Categoria
    template_name       = 'gestion/categoria_confirm_delete.html'
    success_url         = reverse_lazy('categoria_list')
    context_object_name = 'categoria'

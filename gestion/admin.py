"""Registro de modelos en el panel de administración de Django (/admin/)."""
from django.contrib import admin
from .models import Cliente, Cuenta, Transaccion, Categoria, Perfil


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display  = ('nombre', 'email', 'telefono', 'activo', 'creado_en')
    list_filter   = ('activo',)
    search_fields = ('nombre', 'email')
    ordering      = ('nombre',)


@admin.register(Cuenta)
class CuentaAdmin(admin.ModelAdmin):
    list_display  = ('numero_cuenta', 'cliente', 'tipo', 'saldo', 'activa', 'creada_en')
    list_filter   = ('tipo', 'activa')
    search_fields = ('numero_cuenta', 'cliente__nombre')
    raw_id_fields = ('cliente',)


@admin.register(Transaccion)
class TransaccionAdmin(admin.ModelAdmin):
    list_display      = ('id', 'tipo', 'monto', 'estado', 'cuenta', 'fecha')
    list_filter       = ('tipo', 'estado')
    date_hierarchy    = 'fecha'
    filter_horizontal = ('categorias',)


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display  = ('nombre', 'color', 'descripcion')
    search_fields = ('nombre',)


@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    list_display  = ('usuario', 'telefono', 'direccion')
    search_fields = ('usuario__username',)

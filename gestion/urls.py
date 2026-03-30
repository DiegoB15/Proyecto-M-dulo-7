from django.urls import path
from . import views

urlpatterns = [
    # Dashboard
    path('', views.DashboardView.as_view(), name='dashboard'),

    # Clientes
    path('clientes/',                        views.ClienteListView.as_view(),   name='cliente_list'),
    path('clientes/nuevo/',                  views.ClienteCreateView.as_view(), name='cliente_create'),
    path('clientes/<int:pk>/',               views.ClienteDetailView.as_view(), name='cliente_detail'),
    path('clientes/<int:pk>/editar/',        views.ClienteUpdateView.as_view(), name='cliente_update'),
    path('clientes/<int:pk>/eliminar/',      views.ClienteDeleteView.as_view(), name='cliente_delete'),

    # Cuentas
    path('cuentas/',                         views.CuentaListView.as_view(),    name='cuenta_list'),
    path('cuentas/nueva/',                   views.CuentaCreateView.as_view(),  name='cuenta_create'),
    path('cuentas/<int:pk>/editar/',         views.CuentaUpdateView.as_view(),  name='cuenta_update'),
    path('cuentas/<int:pk>/eliminar/',       views.CuentaDeleteView.as_view(),  name='cuenta_delete'),

    # Transacciones
    path('transacciones/',                   views.TransaccionListView.as_view(),   name='transaccion_list'),
    path('transacciones/nueva/',             views.TransaccionCreateView.as_view(), name='transaccion_create'),
    path('transacciones/<int:pk>/editar/',   views.TransaccionUpdateView.as_view(), name='transaccion_update'),
    path('transacciones/<int:pk>/eliminar/', views.TransaccionDeleteView.as_view(), name='transaccion_delete'),

    # Categorías
    path('categorias/',                      views.CategoriaListView.as_view(),   name='categoria_list'),
    path('categorias/nueva/',                views.CategoriaCreateView.as_view(), name='categoria_create'),
    path('categorias/<int:pk>/editar/',      views.CategoriaUpdateView.as_view(), name='categoria_update'),
    path('categorias/<int:pk>/eliminar/',    views.CategoriaDeleteView.as_view(), name='categoria_delete'),
]

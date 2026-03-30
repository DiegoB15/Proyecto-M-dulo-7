"""URLs principales del proyecto Alke Wallet."""
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views

urlpatterns = [
    # Panel de administración — django.contrib.admin
    path('admin/', admin.site.urls),

    # Autenticación — django.contrib.auth
    path('login/',  auth_views.LoginView.as_view(template_name='gestion/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    # App de gestión
    path('', include('gestion.urls')),
]

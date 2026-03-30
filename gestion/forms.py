"""Formularios con protección CSRF para las operaciones CRUD de Alke Wallet."""
from django import forms
from .models import Cliente, Cuenta, Transaccion, Categoria
import random, string


class ClienteForm(forms.ModelForm):
    class Meta:
        model  = Cliente
        fields = ['nombre', 'email', 'telefono', 'activo']
        widgets = {
            'nombre':   forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre completo'}),
            'email':    forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'correo@ejemplo.com'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+56 9 XXXX XXXX'}),
            'activo':   forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class CuentaForm(forms.ModelForm):
    class Meta:
        model  = Cuenta
        fields = ['cliente', 'tipo', 'saldo', 'activa']
        widgets = {
            'cliente': forms.Select(attrs={'class': 'form-select'}),
            'tipo':    forms.Select(attrs={'class': 'form-select'}),
            'saldo':   forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'activa':  forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def save(self, commit=True):
        cuenta = super().save(commit=False)
        if not cuenta.numero_cuenta:
            cuenta.numero_cuenta = 'AW-' + ''.join(random.choices(string.digits, k=10))
        if commit:
            cuenta.save()
        return cuenta


class TransaccionForm(forms.ModelForm):
    class Meta:
        model  = Transaccion
        fields = ['cuenta', 'cuenta_destino', 'tipo', 'monto', 'descripcion', 'estado', 'categorias']
        widgets = {
            'cuenta':         forms.Select(attrs={'class': 'form-select'}),
            'cuenta_destino': forms.Select(attrs={'class': 'form-select'}),
            'tipo':           forms.Select(attrs={'class': 'form-select'}),
            'monto':          forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'descripcion':    forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'estado':         forms.Select(attrs={'class': 'form-select'}),
            'categorias':     forms.CheckboxSelectMultiple(),
        }

    def clean(self):
        cleaned = super().clean()
        tipo    = cleaned.get('tipo')
        origen  = cleaned.get('cuenta')
        destino = cleaned.get('cuenta_destino')
        if tipo == 'transferencia' and not destino:
            raise forms.ValidationError('Las transferencias requieren una cuenta destino.')
        if origen and destino and origen == destino:
            raise forms.ValidationError('La cuenta origen y destino no pueden ser la misma.')
        return cleaned


class CategoriaForm(forms.ModelForm):
    class Meta:
        model  = Categoria
        fields = ['nombre', 'descripcion', 'color']
        widgets = {
            'nombre':      forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'color':       forms.TextInput(attrs={'class': 'form-control', 'type': 'color'}),
        }

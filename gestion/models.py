"""
Modelos de Alke Wallet
======================
Relaciones implementadas:
    Perfil      → User      (OneToOneField)
    Cuenta      → Cliente   (ForeignKey — ManyToOne)
    Transaccion → Cuenta    (ForeignKey — ManyToOne)
    Transaccion ↔ Categoria (ManyToManyField)
"""
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from decimal import Decimal


# ── OneToOne ─────────────────────────────────────────────────────────────────
class Perfil(models.Model):
    usuario          = models.OneToOneField(
                        User, on_delete=models.CASCADE, related_name='perfil')
    telefono         = models.CharField(max_length=20, blank=True, null=True)
    direccion        = models.CharField(max_length=200, blank=True, null=True)
    fecha_nacimiento = models.DateField(blank=True, null=True)

    class Meta:
        verbose_name        = 'Perfil'
        verbose_name_plural = 'Perfiles'

    def __str__(self):
        return (f'Perfil de {self.usuario.username}')  # pylint: disable=no-member


# ── Entidad base ──────────────────────────────────────────────────────────────
class Cliente(models.Model):
    nombre    = models.CharField(max_length=100, verbose_name='Nombre completo')
    email     = models.EmailField(unique=True,   verbose_name='Correo electrónico')
    telefono  = models.CharField(max_length=20, blank=True, null=True, verbose_name='Teléfono')
    activo    = models.BooleanField(default=True, verbose_name='¿Activo?')
    creado_en = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de registro')

    class Meta:
        verbose_name        = 'Cliente'
        verbose_name_plural = 'Clientes'
        ordering            = ['nombre']

    def __str__(self):
        return str(self.nombre)

    def saldo_total(self):
        """Suma los saldos de todas las cuentas activas del cliente."""
        return self.cuentas.filter(activa=True).aggregate(
            total=models.Sum('saldo'))['total'] or Decimal('0.00')


# ── ForeignKey (ManyToOne): Cuenta → Cliente ─────────────────────────────────
class Cuenta(models.Model):
    TIPO_CHOICES = [
        ('ahorro',    'Cuenta de Ahorro'),
        ('corriente', 'Cuenta Corriente'),
        ('digital',   'Billetera Digital'),
    ]
    cliente        = models.ForeignKey(
                        Cliente, on_delete=models.CASCADE,
                        related_name='cuentas', verbose_name='Cliente')
    numero_cuenta  = models.CharField(max_length=20, unique=True,
                                    verbose_name='Número de cuenta')
    tipo           = models.CharField(max_length=20, choices=TIPO_CHOICES,
                                    default='digital', verbose_name='Tipo')
    saldo          = models.DecimalField(
                        max_digits=12, decimal_places=2, default=Decimal('0.00'),
                        validators=[MinValueValidator(Decimal('0.00'))],
                        verbose_name='Saldo')
    activa         = models.BooleanField(default=True, verbose_name='¿Activa?')
    creada_en      = models.DateTimeField(auto_now_add=True)
    actualizada_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name        = 'Cuenta'
        verbose_name_plural = 'Cuentas'
        ordering            = ['-creada_en']

    def __str__(self):
        return (f'{self.get_tipo_display()} #{self.numero_cuenta} — {self.cliente.nombre}')  # pylint: disable=no-member


# ── ManyToMany: Transaccion ↔ Categoria ──────────────────────────────────────
class Categoria(models.Model):
    nombre      = models.CharField(max_length=50, unique=True)
    descripcion = models.TextField(blank=True)
    color       = models.CharField(max_length=7, default='#3498db')

    class Meta:
        verbose_name        = 'Categoría'
        verbose_name_plural = 'Categorías'

    def __str__(self):
        return str(self.nombre)


# ── ForeignKey (ManyToOne): Transaccion → Cuenta ─────────────────────────────
class Transaccion(models.Model):
    TIPO_CHOICES = [
        ('deposito',      'Depósito'),
        ('retiro',        'Retiro'),
        ('transferencia', 'Transferencia'),
        ('pago',          'Pago'),
    ]
    ESTADO_CHOICES = [
        ('pendiente',  'Pendiente'),
        ('completada', 'Completada'),
        ('fallida',    'Fallida'),
        ('cancelada',  'Cancelada'),
    ]
    cuenta         = models.ForeignKey(
                        Cuenta, on_delete=models.PROTECT,
                        related_name='transacciones', verbose_name='Cuenta origen')
    cuenta_destino = models.ForeignKey(
                        Cuenta, on_delete=models.PROTECT,
                        related_name='transacciones_recibidas',
                        verbose_name='Cuenta destino', blank=True, null=True)
    tipo           = models.CharField(max_length=20, choices=TIPO_CHOICES)
    monto          = models.DecimalField(
                        max_digits=12, decimal_places=2,
                        validators=[MinValueValidator(Decimal('0.01'))])
    descripcion    = models.TextField(blank=True)
    estado         = models.CharField(max_length=20, choices=ESTADO_CHOICES,
                                    default='pendiente')
    fecha          = models.DateTimeField(auto_now_add=True)
    # Relación ManyToMany — una transacción puede tener varias categorías
    categorias     = models.ManyToManyField(Categoria, blank=True,
                                            verbose_name='Categorías')

    class Meta:
        verbose_name        = 'Transacción'
        verbose_name_plural = 'Transacciones'
        ordering            = ['-fecha']

    def __str__(self):
        return (f'{self.get_tipo_display()} ${self.monto} — {self.get_estado_display()}') # pylint: disable=no-member

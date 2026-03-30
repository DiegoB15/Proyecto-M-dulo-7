
# Paso 3: Se agrega Transaccion.
#   · ForeignKey → Cuenta origen        (ManyToOne)
#   · ForeignKey → Cuenta destino       (ManyToOne, nullable)
#   · ManyToManyField → Categoria       (ManyToMany — tabla intermedia automática)
# Comando: python manage.py makemigrations gestion

import django.core.validators
import django.db.models.deletion
from decimal import Decimal
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('gestion', '0002_categoria_cuenta'),
    ]

    operations = [
        migrations.CreateModel(
            name='Transaccion',
            fields=[
                ('id',          models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('tipo',        models.CharField(
                                    choices=[
                                        ('deposito',      'Depósito'),
                                        ('retiro',        'Retiro'),
                                        ('transferencia', 'Transferencia'),
                                        ('pago',          'Pago'),
                                    ],
                                    max_length=20)),
                ('monto',       models.DecimalField(
                                    decimal_places=2, max_digits=12,
                                    validators=[django.core.validators.MinValueValidator(Decimal('0.01'))])),
                ('descripcion', models.TextField(blank=True)),
                ('estado',      models.CharField(
                                    choices=[
                                        ('pendiente',  'Pendiente'),
                                        ('completada', 'Completada'),
                                        ('fallida',    'Fallida'),
                                        ('cancelada',  'Cancelada'),
                                    ],
                                    default='pendiente', max_length=20)),
                ('fecha',       models.DateTimeField(auto_now_add=True)),

                # ManyToOne: cuenta de origen
                ('cuenta',          models.ForeignKey(
                                        on_delete=django.db.models.deletion.PROTECT,
                                        related_name='transacciones',
                                        to='gestion.cuenta',
                                        verbose_name='Cuenta origen')),
                # ManyToOne: cuenta destino (solo para transferencias)
                ('cuenta_destino',  models.ForeignKey(
                                        blank=True, null=True,
                                        on_delete=django.db.models.deletion.PROTECT,
                                        related_name='transacciones_recibidas',
                                        to='gestion.cuenta',
                                        verbose_name='Cuenta destino')),
                # ManyToMany → Categoria (Django crea gestion_transaccion_categorias)
                ('categorias',      models.ManyToManyField(
                                        blank=True,
                                        to='gestion.categoria',
                                        verbose_name='Categorías')),
            ],
            options={
                'verbose_name':        'Transacción',
                'verbose_name_plural': 'Transacciones',
                'ordering':            ['-fecha'],
            },
        ),
    ]

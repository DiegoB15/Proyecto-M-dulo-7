
# Paso 2: Se agregan Categoria y Cuenta.
# Cuenta implementa ForeignKey → Cliente (relación ManyToOne).
# Comando: python manage.py makemigrations gestion

import django.core.validators
import django.db.models.deletion
from decimal import Decimal
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('gestion', '0001_initial'),
    ]

    operations = [
        # ── Modelo Categoria ────────────────────────────────────────────────
        migrations.CreateModel(
            name='Categoria',
            fields=[
                ('id',          models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('nombre',      models.CharField(max_length=50, unique=True)),
                ('descripcion', models.TextField(blank=True)),
                ('color',       models.CharField(default='#3498db', max_length=7)),
            ],
            options={
                'verbose_name':        'Categoría',
                'verbose_name_plural': 'Categorías',
            },
        ),
        # ── Modelo Cuenta con ForeignKey → Cliente (Muchos a Uno) ────────────
        migrations.CreateModel(
            name='Cuenta',
            fields=[
                ('id',             models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('numero_cuenta',  models.CharField(max_length=20, unique=True, verbose_name='Número de cuenta')),
                ('tipo',           models.CharField(
                                    choices=[
                                        ('ahorro',    'Cuenta de Ahorro'),
                                        ('corriente', 'Cuenta Corriente'),
                                        ('digital',   'Billetera Digital'),
                                    ],
                                    default='digital', max_length=20, verbose_name='Tipo')),
                ('saldo',          models.DecimalField(
                                    decimal_places=2, default=Decimal('0.00'), max_digits=12,
                                    validators=[django.core.validators.MinValueValidator(Decimal('0.00'))],
                                    verbose_name='Saldo')),
                ('activa',         models.BooleanField(default=True, verbose_name='¿Activa?')),
                ('creada_en',      models.DateTimeField(auto_now_add=True)),
                ('actualizada_en', models.DateTimeField(auto_now=True)),
                # Relación ManyToOne: una cuenta pertenece a un solo cliente
                ('cliente',        models.ForeignKey(
                                    on_delete=django.db.models.deletion.CASCADE,
                                    related_name='cuentas',
                                    to='gestion.cliente',
                                    verbose_name='Cliente')),
            ],
            options={
                'verbose_name':        'Cuenta',
                'verbose_name_plural': 'Cuentas',
                'ordering':            ['-creada_en'],
            },
        ),
    ]

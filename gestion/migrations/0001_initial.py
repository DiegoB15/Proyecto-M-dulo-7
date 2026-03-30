
# Paso 1: Se crea únicamente el modelo Cliente.
# Comando: python manage.py makemigrations gestion

from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True
    dependencies = []

    operations = [
        migrations.CreateModel(
            name='Cliente',
            fields=[
                ('id',        models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('nombre',    models.CharField(max_length=100, verbose_name='Nombre completo')),
                ('email',     models.EmailField(unique=True, verbose_name='Correo electrónico')),
                ('telefono',  models.CharField(blank=True, max_length=20, null=True, verbose_name='Teléfono')),
                ('activo',    models.BooleanField(default=True, verbose_name='¿Activo?')),
                ('creado_en', models.DateTimeField(auto_now_add=True, verbose_name='Fecha de registro')),
            ],
            options={
                'verbose_name':        'Cliente',
                'verbose_name_plural': 'Clientes',
                'ordering':            ['nombre'],
            },
        ),
    ]


# Lección 6 — Apps preinstaladas: integración con django.contrib.auth.
# Se agrega el modelo Perfil que extiende el User de Django (OneToOneField).
# Comando: python manage.py makemigrations gestion

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        # Depende del modelo User de django.contrib.auth
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('gestion', '0003_transaccion'),
    ]

    operations = [
        migrations.CreateModel(
            name='Perfil',
            fields=[
                ('id',               models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('telefono',         models.CharField(blank=True, max_length=20, null=True)),
                ('direccion',        models.CharField(blank=True, max_length=200, null=True)),
                ('fecha_nacimiento', models.DateField(blank=True, null=True)),
                # OneToOne → User de Django (un perfil por usuario)
                ('usuario',          models.OneToOneField(
                                        on_delete=django.db.models.deletion.CASCADE,
                                        related_name='perfil',
                                        to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name':        'Perfil',
                'verbose_name_plural': 'Perfiles',
            },
        ),
    ]

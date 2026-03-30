"""
Pruebas unitarias e integración — Alke Wallet
Ejecutar: python manage.py test gestion --verbosity=2
"""
from django.test import TestCase, Client as TestClient
from django.contrib.auth.models import User
from django.urls import reverse
from decimal import Decimal
from .models import Cliente, Cuenta, Transaccion, Categoria, Perfil


class ClienteModelTest(TestCase):
    def setUp(self):
        self.c = Cliente.objects.create(nombre='Ana García', email='ana@test.com')

    def test_creacion_correcta(self):
        self.assertEqual(self.c.nombre, 'Ana García')
        self.assertTrue(self.c.activo)

    def test_str(self):
        self.assertEqual(str(self.c), 'Ana García')

    def test_email_unico(self):
        from django.db import IntegrityError
        with self.assertRaises(IntegrityError):
            Cliente.objects.create(nombre='Otro', email='ana@test.com')

    def test_saldo_sin_cuentas(self):
        self.assertEqual(self.c.saldo_total(), Decimal('0.00'))


class CuentaFKTest(TestCase):
    def setUp(self):
        self.cliente = Cliente.objects.create(nombre='Luis Pérez', email='luis@test.com')
        self.cuenta  = Cuenta.objects.create(
            cliente=self.cliente, numero_cuenta='AW-0000000001',
            tipo='digital', saldo=Decimal('100000'))

    def test_fk_cliente(self):
        self.assertEqual(self.cuenta.cliente, self.cliente)

    def test_saldo_total_cliente(self):
        self.assertEqual(self.cliente.saldo_total(), Decimal('100000'))


class TransaccionM2MTest(TestCase):
    def setUp(self):
        self.cliente = Cliente.objects.create(nombre='María López', email='maria@test.com')
        self.cuenta  = Cuenta.objects.create(
            cliente=self.cliente, numero_cuenta='AW-0000000002',
            tipo='ahorro', saldo=Decimal('50000'))
        self.cat1 = Categoria.objects.create(nombre='Alimentación', color='#e74c3c')
        self.cat2 = Categoria.objects.create(nombre='Transporte',   color='#3498db')
        self.t    = Transaccion.objects.create(
            cuenta=self.cuenta, tipo='deposito',
            monto=Decimal('20000'), estado='completada')
        self.t.categorias.add(self.cat1, self.cat2)

    def test_dos_categorias(self):
        self.assertEqual(self.t.categorias.count(), 2)

    def test_categoria_en_varias_transacciones(self):
        t2 = Transaccion.objects.create(
            cuenta=self.cuenta, tipo='retiro',
            monto=Decimal('5000'), estado='pendiente')
        t2.categorias.add(self.cat1)
        self.assertEqual(self.cat1.transaccion_set.count(), 2)


class PerfilOneToOneTest(TestCase):
    def setUp(self):
        self.user   = User.objects.create_user(username='testuser', password='pass1234')
        self.perfil = Perfil.objects.create(usuario=self.user, telefono='+56999999999')

    def test_relacion_uno_a_uno(self):
        self.assertEqual(self.perfil.usuario, self.user)

    def test_unicidad(self):
        from django.db import IntegrityError
        with self.assertRaises(IntegrityError):
            Perfil.objects.create(usuario=self.user)


class VistaAuthTest(TestCase):
    def setUp(self):
        self.client = TestClient()
        self.user   = User.objects.create_user(username='admin', password='admin1234')

    def test_redireccion_sin_login(self):
        r = self.client.get(reverse('dashboard'))
        self.assertEqual(r.status_code, 302)
        self.assertIn('/login/', r['Location'])

    def test_acceso_con_login(self):
        self.client.login(username='admin', password='admin1234')
        r = self.client.get(reverse('dashboard'))
        self.assertEqual(r.status_code, 200)


class CRUDClienteTest(TestCase):
    def setUp(self):
        self.client = TestClient()
        self.user   = User.objects.create_user(username='tester', password='test1234')
        self.client.login(username='tester', password='test1234')

    def test_crear_valido(self):
        r = self.client.post(reverse('cliente_create'), {
            'nombre': 'Carlos Rojas', 'email': 'carlos@test.com', 'activo': True})
        self.assertEqual(r.status_code, 302)
        self.assertTrue(Cliente.objects.filter(email='carlos@test.com').exists())

    def test_listar(self):
        Cliente.objects.create(nombre='Test', email='test@test.com')
        r = self.client.get(reverse('cliente_list'))
        self.assertContains(r, 'Test')

    def test_actualizar(self):
        c = Cliente.objects.create(nombre='Antes', email='upd@test.com')
        self.client.post(reverse('cliente_update', args=[c.pk]), {
            'nombre': 'Después', 'email': 'upd@test.com', 'activo': True})
        c.refresh_from_db()
        self.assertEqual(c.nombre, 'Después')

    def test_eliminar(self):
        c = Cliente.objects.create(nombre='Borrar', email='del@test.com')
        self.client.post(reverse('cliente_delete', args=[c.pk]))
        self.assertFalse(Cliente.objects.filter(pk=c.pk).exists())

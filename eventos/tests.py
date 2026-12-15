from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .models import Deporte, Equipo
from .services import EquipoService


class EquipoServiceTests(TestCase):
    def setUp(self):
        self.deporte = Deporte.objects.create(nombre="Fútbol")

    def test_crea_equipo_con_datos_validos(self):
        equipo = EquipoService.crear("  Barcelona SC ", self.deporte.id, " Guayaquil ")
        self.assertEqual((equipo.nombre, equipo.ciudad), ("Barcelona SC", "Guayaquil"))

    def test_rechaza_nombre_duplicado(self):
        EquipoService.crear("LDU", self.deporte.id, "Quito")
        with self.assertRaises(ValidationError):
            EquipoService.crear("LDU", self.deporte.id, "Quito")

    def test_rechaza_deporte_inexistente(self):
        with self.assertRaises(ValidationError):
            EquipoService.crear("LDU", 999, "Quito")

    def test_actualizar_permite_conservar_su_propio_nombre(self):
        equipo = EquipoService.crear("LDU", self.deporte.id, "Quito")
        EquipoService.actualizar(equipo.id, nombre="LDU", ciudad="Loja")
        self.assertEqual(Equipo.objects.get(pk=equipo.pk).ciudad, "Loja")

    def test_eliminar_inexistente_falla(self):
        with self.assertRaises(ValidationError):
            EquipoService.eliminar(999)


class EquipoViewsTests(TestCase):
    def setUp(self):
        self.deporte = Deporte.objects.create(nombre="Fútbol")

    def test_crud_basico(self):
        r = self.client.post(reverse('eventos:crear_equipo'),
                             {'nombre': 'LDU', 'deporte': self.deporte.id, 'ciudad': 'Quito'})
        self.assertRedirects(r, reverse('eventos:lista_equipos'))
        equipo = Equipo.objects.get()
        self.assertContains(self.client.get(reverse('eventos:lista_equipos')), 'LDU')
        self.assertEqual(self.client.get(reverse('eventos:detalle_equipo', args=[equipo.pk])).status_code, 200)
        self.client.post(reverse('eventos:editar_equipo', args=[equipo.pk]),
                         {'nombre': 'LDU', 'deporte': self.deporte.id, 'ciudad': 'Loja'})
        self.assertEqual(Equipo.objects.get().ciudad, 'Loja')
        self.client.post(reverse('eventos:eliminar_equipo', args=[equipo.pk]))
        self.assertFalse(Equipo.objects.exists())


class DeporteDeleteViewTests(TestCase):
    def test_borrado_pasa_por_el_servicio(self):
        deporte = Deporte.objects.create(nombre="Tenis")
        self.client.post(reverse('eventos:eliminar_deporte', args=[deporte.pk]))
        self.assertFalse(Deporte.objects.exists())

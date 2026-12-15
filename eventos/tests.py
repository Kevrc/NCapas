from datetime import timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Arbitro, Categoria, Deporte, Equipo, Evento, EventoParticipante, Participante, Sede
from .services import (
    ArbitroService, CategoriaService, EquipoService, EventoService, SedeService,
)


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


def crear_evento(deporte, dias=7, **extra):
    return Evento.objects.create(
        nombre="Copa", deporte=deporte, fecha=timezone.now() + timedelta(days=dias), lugar="Loja", **extra
    )


class SedeTests(TestCase):
    def test_crud_y_regla_de_borrado(self):
        r = self.client.post(reverse('eventos:crear_sede'), {
            'nombre': 'Estadio Reina del Cisne', 'direccion': 'Av. Pío Jaramillo', 'ciudad': 'Loja', 'capacidad': 14000})
        self.assertRedirects(r, reverse('eventos:lista_sedes'))
        sede = Sede.objects.get()
        self.assertContains(self.client.get(reverse('eventos:lista_sedes')), 'Reina del Cisne')
        deporte = Deporte.objects.create(nombre="Fútbol")
        evento = crear_evento(deporte, sede=sede)
        with self.assertRaises(ValidationError):
            SedeService.eliminar(sede.id)   # tiene eventos asignados
        evento.delete()
        SedeService.eliminar(sede.id)
        self.assertFalse(Sede.objects.exists())

    def test_rechaza_capacidad_cero_y_nombre_duplicado(self):
        SedeService.crear(nombre="A", direccion="x", ciudad="y", capacidad=10)
        with self.assertRaises(ValidationError):
            SedeService.crear(nombre="A", direccion="x", ciudad="y", capacidad=10)
        with self.assertRaises(ValidationError):
            SedeService.crear(nombre="B", direccion="x", ciudad="y", capacidad=0)

    def test_editar_evento_conserva_y_cambia_la_sede(self):
        deporte = Deporte.objects.create(nombre="Fútbol")
        sede = SedeService.crear(nombre="A", direccion="x", ciudad="y", capacidad=10)
        evento = crear_evento(deporte, sede=sede)
        EventoService.actualizar(evento.id, nombre="Copa 2")
        self.assertEqual(Evento.objects.get().sede, sede)
        EventoService.actualizar(evento.id, sede_id=None)
        self.assertIsNone(Evento.objects.get().sede)


class CategoriaTests(TestCase):
    def setUp(self):
        self.evento = crear_evento(Deporte.objects.create(nombre="Fútbol"))

    def test_crea_y_evita_duplicado_en_el_mismo_evento(self):
        CategoriaService.crear(evento_id=self.evento.id, nombre="Sub-18", descripcion=None, cupo_maximo=None)
        with self.assertRaises(ValidationError):
            CategoriaService.crear(evento_id=self.evento.id, nombre="Sub-18", descripcion=None, cupo_maximo=None)

    def test_evento_inexistente(self):
        with self.assertRaises(ValidationError):
            CategoriaService.crear(evento_id=999, nombre="Libre", descripcion=None, cupo_maximo=None)

    def test_vistas(self):
        r = self.client.post(reverse('eventos:crear_categoria'),
                             {'evento': self.evento.id, 'nombre': 'Libre', 'cupo_maximo': 5})
        self.assertRedirects(r, reverse('eventos:lista_categorias'))
        self.assertContains(self.client.get(reverse('eventos:detalle_evento', args=[self.evento.pk])), 'Libre')


class ArbitroTests(TestCase):
    def test_licencia_unica(self):
        ArbitroService.crear(nombre="Ana", apellido="Paz", licencia="L-1", telefono=None)
        with self.assertRaises(ValidationError):
            ArbitroService.crear(nombre="Luis", apellido="Paz", licencia="L-1", telefono=None)

    def test_email_se_normaliza_y_no_se_repite(self):
        r = self.client.post(reverse('eventos:crear_arbitro'), {
            'nombre': 'Ana', 'apellido': 'Paz', 'licencia': 'L-1', 'email': ' ANA@X.com '})
        self.assertRedirects(r, reverse('eventos:lista_arbitros'))
        arbitro = Arbitro.objects.get()
        self.assertEqual(arbitro.email, 'ana@x.com')
        self.assertContains(self.client.get(reverse('eventos:lista_arbitros')), 'ana@x.com')
        with self.assertRaises(ValidationError):
            ArbitroService.crear(nombre="Luis", apellido="Paz", licencia="L-2", telefono=None, email="ana@x.com")

    def test_asignacion_a_evento_por_formulario(self):
        deporte = Deporte.objects.create(nombre="Fútbol")
        arbitro = ArbitroService.crear(nombre="Ana", apellido="Paz", licencia="L-1", telefono=None)
        fecha = (timezone.now() + timedelta(days=3)).strftime('%Y-%m-%dT%H:%M')
        r = self.client.post(reverse('eventos:crear_evento'), {
            'nombre': 'Final', 'deporte': deporte.id, 'fecha': fecha, 'lugar': 'Loja', 'arbitros': [arbitro.id]})
        self.assertRedirects(r, reverse('eventos:lista_eventos'))
        self.assertEqual(list(Evento.objects.get().arbitros.all()), [arbitro])
        self.assertContains(self.client.get(reverse('eventos:detalle_evento', args=[Evento.objects.get().pk])), 'Ana Paz')

    def test_arbitro_inexistente_en_evento(self):
        deporte = Deporte.objects.create(nombre="Fútbol")
        with self.assertRaises(ValidationError):
            EventoService.crear("Final", deporte.id, timezone.now() + timedelta(days=1), "Loja", arbitro_ids=[999])


class InscripcionTests(TestCase):
    def setUp(self):
        self.futbol = Deporte.objects.create(nombre="Fútbol")
        self.tenis = Deporte.objects.create(nombre="Tenis")
        self.evento = crear_evento(self.futbol)
        self.persona = Participante.objects.create(nombre="Ana", apellido="Paz", email="a@x.com")
        self.persona2 = Participante.objects.create(nombre="Luis", apellido="Paz", email="l@x.com")

    def test_inscripcion_con_equipo_y_categoria(self):
        equipo = Equipo.objects.create(nombre="LDU", deporte=self.futbol, ciudad="Quito")
        cat = Categoria.objects.create(evento=self.evento, nombre="Libre")
        r = self.client.post(reverse('eventos:crear_inscripcion'), {
            'evento': self.evento.id, 'participante': self.persona.id, 'equipo': equipo.id, 'categoria': cat.id})
        self.assertRedirects(r, reverse('eventos:lista_inscripciones'))
        ins = EventoParticipante.objects.get()
        self.assertTrue(ins.numero_inscripcion.startswith('INS-'))
        self.assertContains(self.client.get(reverse('eventos:lista_inscripciones')), 'LDU')

    def test_equipo_de_otro_deporte_es_rechazado(self):
        equipo = Equipo.objects.create(nombre="Club Tenis", deporte=self.tenis, ciudad="Loja")
        with self.assertRaises(ValidationError):
            EventoService.inscribir_participante(self.evento.id, self.persona.id, equipo_id=equipo.id)

    def test_categoria_de_otro_evento_es_rechazada(self):
        otra = Categoria.objects.create(evento=crear_evento(self.futbol, 9), nombre="Libre")
        with self.assertRaises(ValidationError):
            EventoService.inscribir_participante(self.evento.id, self.persona.id, categoria_id=otra.id)

    def test_cupo_de_categoria(self):
        cat = Categoria.objects.create(evento=self.evento, nombre="Libre", cupo_maximo=1)
        EventoService.inscribir_participante(self.evento.id, self.persona.id, categoria_id=cat.id)
        with self.assertRaises(ValidationError):
            EventoService.inscribir_participante(self.evento.id, self.persona2.id, categoria_id=cat.id)

    def test_no_permite_duplicados_ni_eventos_pasados(self):
        EventoService.inscribir_participante(self.evento.id, self.persona.id)
        with self.assertRaises(ValidationError):
            EventoService.inscribir_participante(self.evento.id, self.persona.id)
        pasado = crear_evento(self.futbol, dias=-2)
        with self.assertRaises(ValidationError):
            EventoService.inscribir_participante(pasado.id, self.persona.id)

    def test_cancelar_inscripcion(self):
        EventoService.inscribir_participante(self.evento.id, self.persona.id)
        ins = EventoParticipante.objects.get()
        self.client.post(reverse('eventos:eliminar_inscripcion', args=[ins.pk]))
        self.assertFalse(EventoParticipante.objects.exists())


# ==================== PRUEBAS DE LA ARQUITECTURA DISTRIBUIDA (3 PCs) ====================

import json

from django.test import override_settings

from .repositories import SIN_CAMBIO
from .serializacion import codificar, decodificar, ListaRemota


class SerializacionTests(TestCase):
    """La PC 2 serializa y la PC 1 reconstruye los modelos sin consultar la base de datos"""

    def setUp(self):
        self.deporte = Deporte.objects.create(nombre='Tenis')
        self.arbitro = Arbitro.objects.create(nombre='Ana', apellido='Paz', licencia='L1')
        self.evento = Evento.objects.create(
            nombre='Copa', deporte=self.deporte, fecha=timezone.now() + timedelta(days=5), lugar='Quito')
        self.evento.arbitros.add(self.arbitro)
        participante = Participante.objects.create(nombre='Luis', apellido='Mora', email='l@x.com')
        EventoParticipante.objects.create(evento=self.evento, participante=participante)

    def _viaje(self, valor):
        return decodificar(json.loads(json.dumps(codificar(valor))))

    def test_modelo_conserva_relaciones_sin_consultar_la_bd(self):
        evento = self._viaje(Evento.objects.get(pk=self.evento.pk))
        with self.assertNumQueries(0):
            self.assertEqual(evento.deporte.nombre, 'Tenis')
            self.assertIsNone(evento.sede)
            self.assertEqual([a.nombre for a in evento.arbitros.all()], ['Ana'])
            self.assertEqual(evento.participantes.count(), 1)
            self.assertEqual(str(evento), 'Copa - Tenis')

    def test_queryset_se_convierte_en_lista_remota(self):
        lista = self._viaje(Evento.objects.all())
        self.assertIsInstance(lista, ListaRemota)
        with self.assertNumQueries(0):
            self.assertEqual(lista.count(), 1)
            self.assertEqual(lista.get(pk=str(self.evento.pk)).nombre, 'Copa')
            self.assertEqual(lista.filter(pk__in=[str(self.evento.pk)]).count(), 1)
            self.assertEqual(len(lista[:5]), 1)
        with self.assertRaises(Evento.DoesNotExist):
            lista.get(pk=999)

    def test_fechas_y_sentinela(self):
        ahora = timezone.now()
        self.assertEqual(self._viaje(ahora), ahora)
        self.assertEqual(self._viaje(ahora.date()), ahora.date())
        self.assertIs(self._viaje(SIN_CAMBIO), SIN_CAMBIO)
        self.assertEqual(self._viaje({'a': [1, None, True]}), {'a': [1, None, True]})


@override_settings(ROOT_URLCONF='eventos_deportivos.urls_negocio', API_KEY='clave-test')
class ApiNegocioTests(TestCase):
    """API de la capa de negocio (PC 2)"""

    def rpc(self, servicio, metodo, kwargs=None, clave='clave-test'):
        return self.client.post(
            f'/api/rpc/{servicio}/{metodo}/',
            data=json.dumps({'args': [], 'kwargs': codificar(kwargs or {})}),
            content_type='application/json',
            HTTP_X_API_KEY=clave,
        )

    def test_exige_api_key(self):
        self.assertEqual(self.rpc('DeporteService', 'obtener_todos', clave='otra').status_code, 401)
        self.assertEqual(self.client.post('/api/rpc/DeporteService/obtener_todos/').status_code, 401)

    def test_crea_y_lista_deportes(self):
        r = self.rpc('DeporteService', 'crear', {'nombre': 'Judo'})
        self.assertEqual(r.status_code, 200)
        self.assertTrue(Deporte.objects.filter(nombre='Judo').exists())
        lista = decodificar(self.rpc('DeporteService', 'obtener_todos').json()['resultado'])
        self.assertEqual([d.nombre for d in lista], ['Judo'])

    def test_regla_de_negocio_se_devuelve_como_422(self):
        self.rpc('DeporteService', 'crear', {'nombre': 'Judo'})
        r = self.rpc('DeporteService', 'crear', {'nombre': 'Judo'})
        self.assertEqual(r.status_code, 422)
        self.assertEqual(r.json()['error'], 'validacion')
        self.assertIn('Ya existe', r.json()['mensajes'][0])

    def test_no_expone_metodos_privados_ni_servicios_desconocidos(self):
        self.assertEqual(self.rpc('EventoService', '_validar_sede').status_code, 404)
        self.assertEqual(self.rpc('Inexistente', 'obtener_todos').status_code, 404)
        self.assertEqual(self.rpc('DeporteService', 'no_existe').status_code, 404)

    def test_salud(self):
        r = self.client.get('/api/salud/')
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()['base_datos']['ok'])

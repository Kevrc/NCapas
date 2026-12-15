from typing import Optional, List
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import Deporte, Evento, Participante
from .repositories import (
    SIN_CAMBIO, DeporteRepository, EventoRepository, ParticipanteRepository,
    EquipoRepository, SedeRepository, CategoriaRepository, ArbitroRepository,
)


class DeporteService:
    """Servicio con lógica de negocio para Deporte"""

    @staticmethod
    def obtener_todos():
        """Obtener todos los deportes"""
        return DeporteRepository.get_all()

    @staticmethod
    def obtener_por_id(deporte_id: int) -> Optional[Deporte]:
        """Obtener un deporte por su ID"""
        return DeporteRepository.get_by_id(deporte_id)

    @staticmethod
    def crear(nombre: str, descripcion: str = None) -> Deporte:
        """Crear un nuevo deporte con validaciones de negocio"""
        # Validar que el nombre no esté vacío
        if not nombre or not nombre.strip():
            raise ValidationError("El nombre del deporte es obligatorio")

        # Validar que no exista un deporte con el mismo nombre
        nombre_limpio = nombre.strip()
        deporte_existente = DeporteRepository.get_by_nombre(nombre_limpio)
        if deporte_existente:
            raise ValidationError(f"Ya existe un deporte con el nombre '{nombre_limpio}'")

        return DeporteRepository.create(nombre=nombre_limpio, descripcion=descripcion)

    @staticmethod
    def actualizar(deporte_id: int, nombre: str = None, descripcion: str = None) -> Deporte:
        """Actualizar un deporte existente con validaciones"""
        deporte = DeporteRepository.get_by_id(deporte_id)
        if not deporte:
            raise ValidationError(f"No se encontró el deporte con ID {deporte_id}")

        # Validar nombre si se proporciona
        if nombre:
            nombre_limpio = nombre.strip()
            if not nombre_limpio:
                raise ValidationError("El nombre del deporte no puede estar vacío")

            # Validar que no exista otro deporte con el mismo nombre
            deporte_existente = DeporteRepository.get_by_nombre(nombre_limpio)
            if deporte_existente and deporte_existente.id != deporte_id:
                raise ValidationError(f"Ya existe otro deporte con el nombre '{nombre_limpio}'")
            nombre = nombre_limpio

        return DeporteRepository.update(deporte, nombre=nombre, descripcion=descripcion)

    @staticmethod
    def eliminar(deporte_id: int) -> bool:
        """Eliminar un deporte con validaciones de negocio"""
        deporte = DeporteRepository.get_by_id(deporte_id)
        if not deporte:
            raise ValidationError(f"No se encontró el deporte con ID {deporte_id}")

        # Validar que no tenga eventos asociados
        eventos = EventoRepository.get_by_deporte(deporte_id)
        if eventos.exists():
            raise ValidationError(
                f"No se puede eliminar el deporte '{deporte.nombre}' porque tiene eventos asociados"
            )

        return DeporteRepository.delete(deporte_id)


class ParticipanteService:
    """Servicio con lógica de negocio para Participante"""

    @staticmethod
    def obtener_todos():
        """Obtener todos los participantes"""
        return ParticipanteRepository.get_all()

    @staticmethod
    def obtener_por_id(participante_id: int) -> Optional[Participante]:
        """Obtener un participante por su ID"""
        return ParticipanteRepository.get_by_id(participante_id)

    @staticmethod
    def crear(nombre: str, apellido: str, email: str, telefono: str = None) -> Participante:
        """Crear un nuevo participante con validaciones de negocio"""
        # Validar campos obligatorios
        if not nombre or not nombre.strip():
            raise ValidationError("El nombre es obligatorio")
        if not apellido or not apellido.strip():
            raise ValidationError("El apellido es obligatorio")
        if not email or not email.strip():
            raise ValidationError("El email es obligatorio")

        # Validar formato de email
        email_limpio = email.strip().lower()
        if '@' not in email_limpio:
            raise ValidationError("El email no tiene un formato válido")

        # Validar que el email sea único
        participante_existente = ParticipanteRepository.get_by_email(email_limpio)
        if participante_existente:
            raise ValidationError(f"Ya existe un participante con el email '{email_limpio}'")

        return ParticipanteRepository.create(
            nombre=nombre.strip(),
            apellido=apellido.strip(),
            email=email_limpio,
            telefono=telefono.strip() if telefono else None
        )

    @staticmethod
    def actualizar(participante_id: int, nombre: str = None, apellido: str = None,
                   email: str = None, telefono: str = None) -> Participante:
        """Actualizar un participante existente con validaciones"""
        participante = ParticipanteRepository.get_by_id(participante_id)
        if not participante:
            raise ValidationError(f"No se encontró el participante con ID {participante_id}")

        # Validar nombre si se proporciona
        if nombre:
            nombre_limpio = nombre.strip()
            if not nombre_limpio:
                raise ValidationError("El nombre no puede estar vacío")
            nombre = nombre_limpio

        # Validar apellido si se proporciona
        if apellido:
            apellido_limpio = apellido.strip()
            if not apellido_limpio:
                raise ValidationError("El apellido no puede estar vacío")
            apellido = apellido_limpio

        # Validar email si se proporciona
        if email:
            email_limpio = email.strip().lower()
            if not email_limpio:
                raise ValidationError("El email no puede estar vacío")
            if '@' not in email_limpio:
                raise ValidationError("El email no tiene un formato válido")

            # Validar que el email sea único
            participante_existente = ParticipanteRepository.get_by_email(email_limpio)
            if participante_existente and participante_existente.id != participante_id:
                raise ValidationError(f"Ya existe otro participante con el email '{email_limpio}'")
            email = email_limpio

        return ParticipanteRepository.update(
            participante,
            nombre=nombre,
            apellido=apellido,
            email=email,
            telefono=telefono.strip() if telefono else None
        )

    @staticmethod
    def eliminar(participante_id: int) -> bool:
        """Eliminar un participante con validaciones de negocio"""
        participante = ParticipanteRepository.get_by_id(participante_id)
        if not participante:
            raise ValidationError(f"No se encontró el participante con ID {participante_id}")

        return ParticipanteRepository.delete(participante_id)


class EventoService:
    """Servicio con lógica de negocio para Evento"""

    @staticmethod
    def obtener_todos():
        """Obtener todos los eventos"""
        return EventoRepository.get_all()

    @staticmethod
    def obtener_por_id(evento_id: int) -> Optional[Evento]:
        """Obtener un evento por su ID"""
        return EventoRepository.get_by_id(evento_id)

    @staticmethod
    def obtener_futuros():
        """Obtener eventos futuros"""
        return EventoRepository.get_futuros()

    @staticmethod
    def obtener_pasados():
        """Obtener eventos pasados"""
        return EventoRepository.get_pasados()

    @staticmethod
    def obtener_por_deporte(deporte_id: int):
        """Obtener eventos filtrados por deporte"""
        return EventoRepository.get_by_deporte(deporte_id)

    @staticmethod
    def crear(nombre: str, deporte_id: int, fecha, lugar: str, descripcion: str = None,
              sede_id: int = None, arbitro_ids=None) -> Evento:
        """Crear un nuevo evento con validaciones de negocio"""
        EventoService._validar_sede(sede_id)
        EventoService._validar_arbitros(arbitro_ids)
        # Validar campos obligatorios
        if not nombre or not nombre.strip():
            raise ValidationError("El nombre del evento es obligatorio")
        if not lugar or not lugar.strip():
            raise ValidationError("El lugar del evento es obligatorio")

        # Validar que el deporte exista
        deporte = DeporteRepository.get_by_id(deporte_id)
        if not deporte:
            raise ValidationError(f"No se encontró el deporte con ID {deporte_id}")

        # Validar que la fecha no sea en el pasado (regla de negocio)
        if fecha and fecha < timezone.now():
            raise ValidationError("No se pueden crear eventos en el pasado")

        return EventoRepository.create(
            nombre=nombre.strip(),
            deporte_id=deporte_id,
            fecha=fecha,
            lugar=lugar.strip(),
            descripcion=descripcion,
            sede_id=sede_id,
            arbitro_ids=arbitro_ids
        )

    @staticmethod
    def _validar_arbitros(arbitro_ids):
        """Los árbitros son opcionales, pero todos los indicados deben existir"""
        for arbitro_id in arbitro_ids or []:
            if not ArbitroRepository.get_by_id(arbitro_id):
                raise ValidationError(f"No se encontró el árbitro con ID {arbitro_id}")

    @staticmethod
    def _validar_sede(sede_id):
        """La sede es opcional, pero si se indica debe existir"""
        if sede_id is not None and not SedeRepository.get_by_id(sede_id):
            raise ValidationError(f"No se encontró la sede con ID {sede_id}")

    @staticmethod
    def actualizar(evento_id: int, nombre: str = None, deporte_id: int = None,
                   fecha=None, lugar: str = None, descripcion: str = None,
                   sede_id=SIN_CAMBIO, arbitro_ids=SIN_CAMBIO) -> Evento:
        """Actualizar un evento existente con validaciones"""
        evento = EventoRepository.get_by_id(evento_id)
        if not evento:
            raise ValidationError(f"No se encontró el evento con ID {evento_id}")

        # Validar nombre si se proporciona
        if nombre:
            nombre_limpio = nombre.strip()
            if not nombre_limpio:
                raise ValidationError("El nombre del evento no puede estar vacío")
            nombre = nombre_limpio

        # Validar lugar si se proporciona
        if lugar:
            lugar_limpio = lugar.strip()
            if not lugar_limpio:
                raise ValidationError("El lugar del evento no puede estar vacío")
            lugar = lugar_limpio

        # Validar deporte si se proporciona
        if deporte_id:
            deporte = DeporteRepository.get_by_id(deporte_id)
            if not deporte:
                raise ValidationError(f"No se encontró el deporte con ID {deporte_id}")

        # Validar fecha si se proporciona
        if fecha and fecha < timezone.now():
            raise ValidationError("No se puede cambiar la fecha del evento al pasado")

        if sede_id is not SIN_CAMBIO:
            EventoService._validar_sede(sede_id)
        if arbitro_ids is not SIN_CAMBIO:
            EventoService._validar_arbitros(arbitro_ids)

        return EventoRepository.update(
            evento,
            nombre=nombre,
            deporte_id=deporte_id,
            fecha=fecha,
            lugar=lugar,
            descripcion=descripcion,
            sede_id=sede_id,
            arbitro_ids=arbitro_ids
        )

    @staticmethod
    def eliminar(evento_id: int) -> bool:
        """Eliminar un evento con validaciones de negocio"""
        evento = EventoRepository.get_by_id(evento_id)
        if not evento:
            raise ValidationError(f"No se encontró el evento con ID {evento_id}")

        return EventoRepository.delete(evento_id)

    @staticmethod
    def inscribir_participante(evento_id: int, participante_id: int, numero_inscripcion: str = None,
                               equipo_id: int = None, categoria_id: int = None) -> bool:
        """Inscribir un participante a un evento con validaciones"""
        evento = EventoRepository.get_by_id(evento_id)
        if not evento:
            raise ValidationError(f"No se encontró el evento con ID {evento_id}")

        participante = ParticipanteRepository.get_by_id(participante_id)
        if not participante:
            raise ValidationError(f"No se encontró el participante con ID {participante_id}")

        # Validar que el participante no esté ya inscrito
        if evento.participantes.filter(pk=participante_id).exists():
            raise ValidationError(
                f"El participante '{participante.nombre_completo}' ya está inscrito en este evento"
            )

        # Validar que el evento no haya pasado
        if evento.fecha < timezone.now():
            raise ValidationError("No se pueden inscribir participantes a eventos pasados")

        if equipo_id is not None:
            equipo = EquipoRepository.get_by_id(equipo_id)
            if not equipo:
                raise ValidationError(f"No se encontró el equipo con ID {equipo_id}")
            if equipo.deporte_id != evento.deporte_id:
                raise ValidationError(
                    f"El equipo '{equipo.nombre}' es de {equipo.deporte.nombre}, "
                    f"pero el evento es de {evento.deporte.nombre}"
                )

        if categoria_id is not None:
            categoria = CategoriaRepository.get_by_id(categoria_id)
            if not categoria:
                raise ValidationError(f"No se encontró la categoría con ID {categoria_id}")
            if categoria.evento_id != evento.id:
                raise ValidationError(f"La categoría '{categoria.nombre}' no pertenece a este evento")
            if (categoria.cupo_maximo is not None
                    and EventoRepository.contar_inscritos_categoria(categoria_id) >= categoria.cupo_maximo):
                raise ValidationError(f"La categoría '{categoria.nombre}' ya no tiene cupos disponibles")

        numero_inscripcion = (numero_inscripcion or '').strip() or f"INS-{evento_id:04d}-{participante_id:04d}"
        EventoRepository.agregar_participante(
            evento_id, participante_id, numero_inscripcion, equipo_id, categoria_id
        )
        return True

    @staticmethod
    def obtener_inscripciones():
        """Obtener todas las inscripciones"""
        return EventoRepository.get_inscripciones()

    @staticmethod
    def obtener_inscripcion(inscripcion_id: int):
        """Obtener una inscripción por su ID"""
        return EventoRepository.get_inscripcion(inscripcion_id)

    @staticmethod
    def cancelar_inscripcion(inscripcion_id: int) -> bool:
        """Cancelar una inscripción (solo si el evento aún no ha pasado)"""
        inscripcion = EventoRepository.get_inscripcion(inscripcion_id)
        if not inscripcion:
            raise ValidationError(f"No se encontró la inscripción con ID {inscripcion_id}")
        if inscripcion.evento.fecha < timezone.now():
            raise ValidationError("No se pueden cancelar inscripciones de eventos pasados")
        return EventoRepository.eliminar_inscripcion(inscripcion_id)

    @staticmethod
    def desinscribir_participante(evento_id: int, participante_id: int) -> bool:
        """Desinscribir un participante de un evento"""
        evento = EventoRepository.get_by_id(evento_id)
        if not evento:
            raise ValidationError(f"No se encontró el evento con ID {evento_id}")

        participante = ParticipanteRepository.get_by_id(participante_id)
        if not participante:
            raise ValidationError(f"No se encontró el participante con ID {participante_id}")

        return EventoRepository.remover_participante(evento_id, participante_id)


class EquipoService:
    """Servicio con lógica de negocio para Equipo"""

    @staticmethod
    def obtener_todos():
        """Obtener todos los equipos"""
        return EquipoRepository.get_all()

    @staticmethod
    def obtener_por_id(equipo_id: int):
        """Obtener un equipo por su ID"""
        return EquipoRepository.get_by_id(equipo_id)

    @staticmethod
    def obtener_por_deporte(deporte_id: int):
        """Obtener equipos filtrados por deporte"""
        return EquipoRepository.get_by_deporte(deporte_id)

    @staticmethod
    def crear(nombre: str, deporte_id: int, ciudad: str, fecha_fundacion=None):
        """Crear un nuevo equipo con validaciones de negocio"""
        if not nombre or not nombre.strip():
            raise ValidationError("El nombre del equipo es obligatorio")
        if not ciudad or not ciudad.strip():
            raise ValidationError("La ciudad del equipo es obligatoria")
        if not DeporteRepository.get_by_id(deporte_id):
            raise ValidationError(f"No se encontró el deporte con ID {deporte_id}")

        nombre = nombre.strip()
        if EquipoRepository.exists_by_nombre(nombre):
            raise ValidationError(f"Ya existe un equipo con el nombre '{nombre}'")

        return EquipoRepository.create(
            nombre=nombre,
            deporte_id=deporte_id,
            ciudad=ciudad.strip(),
            fecha_fundacion=fecha_fundacion
        )

    @staticmethod
    def actualizar(equipo_id: int, nombre: str = None, deporte_id: int = None,
                   ciudad: str = None, fecha_fundacion=None):
        """Actualizar un equipo existente con validaciones"""
        equipo = EquipoRepository.get_by_id(equipo_id)
        if not equipo:
            raise ValidationError(f"No se encontró el equipo con ID {equipo_id}")

        if nombre is not None:
            nombre = nombre.strip()
            if not nombre:
                raise ValidationError("El nombre del equipo no puede estar vacío")
            if EquipoRepository.exists_by_nombre(nombre, excluir_id=equipo_id):
                raise ValidationError(f"Ya existe un equipo con el nombre '{nombre}'")

        if ciudad is not None:
            ciudad = ciudad.strip()
            if not ciudad:
                raise ValidationError("La ciudad del equipo no puede estar vacía")

        if deporte_id and not DeporteRepository.get_by_id(deporte_id):
            raise ValidationError(f"No se encontró el deporte con ID {deporte_id}")

        return EquipoRepository.update(
            equipo,
            nombre=nombre,
            deporte_id=deporte_id,
            ciudad=ciudad,
            fecha_fundacion=fecha_fundacion
        )

    @staticmethod
    def eliminar(equipo_id: int) -> bool:
        """Eliminar un equipo con validaciones de negocio"""
        if not EquipoRepository.get_by_id(equipo_id):
            raise ValidationError(f"No se encontró el equipo con ID {equipo_id}")
        return EquipoRepository.delete(equipo_id)


class SedeService:
    """Servicio con lógica de negocio para Sede"""

    @staticmethod
    def obtener_todos():
        return SedeRepository.get_all()

    @staticmethod
    def obtener_por_id(sede_id: int):
        return SedeRepository.get_by_id(sede_id)

    @staticmethod
    def _validar(datos: dict, excluir_id: Optional[int] = None) -> dict:
        """Normaliza y valida las reglas de negocio; devuelve los datos limpios"""
        datos = dict(datos)
        datos['nombre'] = (datos.get('nombre') or '').strip()
        if not datos['nombre']:
            raise ValidationError("Nombre es obligatoria")
        datos['direccion'] = (datos.get('direccion') or '').strip()
        if not datos['direccion']:
            raise ValidationError("Dirección es obligatoria")
        datos['ciudad'] = (datos.get('ciudad') or '').strip()
        if not datos['ciudad']:
            raise ValidationError("Ciudad es obligatoria")
        if datos.get('capacidad') is not None and datos['capacidad'] <= 0:
            raise ValidationError("Capacidad debe ser mayor que cero")
        if SedeRepository.exists(excluir_id, nombre=datos['nombre']):
            raise ValidationError("Ya existe una sede con esos datos (nombre)")
        return datos

    @staticmethod
    def crear(**datos):
        """Crear con validaciones de negocio"""
        return SedeRepository.create(**SedeService._validar(datos))

    @staticmethod
    def actualizar(sede_id: int, **datos):
        """Actualizar con validaciones de negocio"""
        instancia = SedeRepository.get_by_id(sede_id)
        if not instancia:
            raise ValidationError(f"No se encontró sede con ID {sede_id}")
        return SedeRepository.update(instancia, **SedeService._validar(datos, excluir_id=sede_id))

    @staticmethod
    def eliminar(sede_id: int) -> bool:
        """Eliminar con validaciones de negocio"""
        if not SedeRepository.get_by_id(sede_id):
            raise ValidationError(f"No se encontró sede con ID {sede_id}")
        if Evento.objects.filter(sede_id=sede_id).exists():
            raise ValidationError("No se puede eliminar la sede porque tiene eventos asignados")
        return SedeRepository.delete(sede_id)


class CategoriaService:
    """Servicio con lógica de negocio para Categoria"""

    @staticmethod
    def obtener_todos():
        return CategoriaRepository.get_all()

    @staticmethod
    def obtener_por_id(categoria_id: int):
        return CategoriaRepository.get_by_id(categoria_id)

    @staticmethod
    def _validar(datos: dict, excluir_id: Optional[int] = None) -> dict:
        """Normaliza y valida las reglas de negocio; devuelve los datos limpios"""
        datos = dict(datos)
        if not EventoRepository.get_by_id(datos.get('evento_id')):
            raise ValidationError(f"No se encontró evento con ID {datos.get('evento_id')}")
        datos['nombre'] = (datos.get('nombre') or '').strip()
        if not datos['nombre']:
            raise ValidationError("Nombre es obligatoria")
        datos['descripcion'] = (datos.get('descripcion') or '').strip() or None
        if datos.get('cupo_maximo') is not None and datos['cupo_maximo'] <= 0:
            raise ValidationError("Cupo máximo debe ser mayor que cero")
        if CategoriaRepository.exists(excluir_id, evento_id=datos['evento_id'], nombre=datos['nombre']):
            raise ValidationError("Ya existe una categoría con esos datos (evento, nombre)")
        return datos

    @staticmethod
    def crear(**datos):
        """Crear con validaciones de negocio"""
        return CategoriaRepository.create(**CategoriaService._validar(datos))

    @staticmethod
    def actualizar(categoria_id: int, **datos):
        """Actualizar con validaciones de negocio"""
        instancia = CategoriaRepository.get_by_id(categoria_id)
        if not instancia:
            raise ValidationError(f"No se encontró categoría con ID {categoria_id}")
        return CategoriaRepository.update(instancia, **CategoriaService._validar(datos, excluir_id=categoria_id))

    @staticmethod
    def eliminar(categoria_id: int) -> bool:
        """Eliminar con validaciones de negocio"""
        if not CategoriaRepository.get_by_id(categoria_id):
            raise ValidationError(f"No se encontró categoría con ID {categoria_id}")
        return CategoriaRepository.delete(categoria_id)


class ArbitroService:
    """Servicio con lógica de negocio para Arbitro"""

    @staticmethod
    def obtener_todos():
        return ArbitroRepository.get_all()

    @staticmethod
    def obtener_por_id(arbitro_id: int):
        return ArbitroRepository.get_by_id(arbitro_id)

    @staticmethod
    def _validar(datos: dict, excluir_id: Optional[int] = None) -> dict:
        """Normaliza y valida las reglas de negocio; devuelve los datos limpios"""
        datos = dict(datos)
        datos['nombre'] = (datos.get('nombre') or '').strip()
        if not datos['nombre']:
            raise ValidationError("Nombre es obligatorio")
        datos['apellido'] = (datos.get('apellido') or '').strip()
        if not datos['apellido']:
            raise ValidationError("Apellido es obligatorio")
        datos['licencia'] = (datos.get('licencia') or '').strip()
        if not datos['licencia']:
            raise ValidationError("Licencia es obligatorio")
        datos['telefono'] = (datos.get('telefono') or '').strip() or None
        datos['email'] = (datos.get('email') or '').strip().lower() or None
        if datos['email'] and ArbitroRepository.exists(excluir_id, email=datos['email']):
            raise ValidationError("Ya existe un árbitro con ese correo electrónico")
        if ArbitroRepository.exists(excluir_id, licencia=datos['licencia']):
            raise ValidationError("Ya existe un árbitro con esos datos (licencia)")
        return datos

    @staticmethod
    def crear(**datos):
        """Crear con validaciones de negocio"""
        return ArbitroRepository.create(**ArbitroService._validar(datos))

    @staticmethod
    def actualizar(arbitro_id: int, **datos):
        """Actualizar con validaciones de negocio"""
        instancia = ArbitroRepository.get_by_id(arbitro_id)
        if not instancia:
            raise ValidationError(f"No se encontró árbitro con ID {arbitro_id}")
        return ArbitroRepository.update(instancia, **ArbitroService._validar(datos, excluir_id=arbitro_id))

    @staticmethod
    def eliminar(arbitro_id: int) -> bool:
        """Eliminar con validaciones de negocio"""
        if not ArbitroRepository.get_by_id(arbitro_id):
            raise ValidationError(f"No se encontró árbitro con ID {arbitro_id}")
        return ArbitroRepository.delete(arbitro_id)

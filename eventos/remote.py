"""
Cliente de la capa de negocio (se usa en la PC 1, presentación).

`DeporteService`, `EventoService`... aquí son proxies: cada método llama por HTTP al
mismo método del service real que corre en la PC 2 y devuelve el resultado reconstruido.
"""
import json
import urllib.error
import urllib.request

from django.conf import settings
from django.core.exceptions import ValidationError

from .serializacion import codificar, decodificar


class ServicioNoDisponible(Exception):
    """La capa de negocio (PC 2) no responde o rechazó la petición."""


def llamar(servicio, metodo, args, kwargs):
    url = f"{settings.NEGOCIO_URL.rstrip('/')}/api/rpc/{servicio}/{metodo}/"
    cuerpo = json.dumps({'args': codificar(list(args)), 'kwargs': codificar(kwargs)}).encode()
    peticion = urllib.request.Request(
        url, data=cuerpo, method='POST',
        headers={'Content-Type': 'application/json', 'X-API-Key': settings.API_KEY},
    )
    try:
        with urllib.request.urlopen(peticion, timeout=settings.NEGOCIO_TIMEOUT) as respuesta:
            datos = json.loads(respuesta.read().decode())
    except urllib.error.HTTPError as e:
        try:
            datos = json.loads(e.read().decode())
        except ValueError:
            raise ServicioNoDisponible(f"La capa de negocio respondió HTTP {e.code}") from e
        if datos.get('error') == 'no_autorizado':
            raise ServicioNoDisponible("La capa de negocio rechazó la API_KEY (revisa que sea la misma en ambas PCs)") from e
    except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
        raise ServicioNoDisponible(f"No se pudo conectar con la capa de negocio en {settings.NEGOCIO_URL}: {e}") from e

    if datos.get('ok'):
        return decodificar(datos['resultado'])
    if datos.get('error') == 'validacion':
        mensajes = datos.get('mensajes') or ['Error de validación']
        raise ValidationError(mensajes[0] if len(mensajes) == 1 else mensajes)
    raise ServicioNoDisponible(f"Error en la capa de negocio: {datos.get('detalle') or datos.get('error')}")


class ServicioRemoto:
    """Proxy: `ServicioRemoto('DeporteService').crear(nombre='X')` -> POST a la PC 2."""

    def __init__(self, nombre):
        self._nombre = nombre

    def __getattr__(self, metodo):
        if metodo.startswith('_'):
            raise AttributeError(metodo)

        def invocar(*args, **kwargs):
            return llamar(self._nombre, metodo, args, kwargs)
        return invocar


DeporteService = ServicioRemoto('DeporteService')
ParticipanteService = ServicioRemoto('ParticipanteService')
EventoService = ServicioRemoto('EventoService')
EquipoService = ServicioRemoto('EquipoService')
SedeService = ServicioRemoto('SedeService')
CategoriaService = ServicioRemoto('CategoriaService')
ArbitroService = ServicioRemoto('ArbitroService')

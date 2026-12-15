"""
API de la capa de negocio (PC 2).

Expone los services por HTTP con un único endpoint RPC:
    POST /api/rpc/<Servicio>/<metodo>/      cuerpo: {"args": [...], "kwargs": {...}}
Solo se pueden invocar los métodos públicos de los *Service* y se exige la cabecera X-API-Key.
"""
import hmac
import json

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import connection
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from . import services
from .serializacion import codificar, decodificar

SERVICIOS = {
    nombre: getattr(services, nombre)
    for nombre in (
        'DeporteService', 'ParticipanteService', 'EventoService', 'EquipoService',
        'SedeService', 'CategoriaService', 'ArbitroService',
    )
}


def _clave_valida(request):
    recibida = request.headers.get('X-API-Key', '')
    return hmac.compare_digest(recibida.encode(), settings.API_KEY.encode())


@require_GET
def salud(request):
    """Comprobación de estado: indica si la PC 2 llega a la base de datos de la PC 3."""
    try:
        connection.ensure_connection()
        base_datos = {'ok': True, 'motor': connection.vendor, 'host': connection.settings_dict.get('HOST') or 'local'}
    except Exception as e:  # noqa: BLE001 - se informa tal cual al operador
        base_datos = {'ok': False, 'error': str(e)}
    return JsonResponse({'capa': 'negocio', 'servicios': sorted(SERVICIOS), 'base_datos': base_datos})


@csrf_exempt
@require_POST
def rpc(request, servicio, metodo):
    if not _clave_valida(request):
        return JsonResponse({'ok': False, 'error': 'no_autorizado'}, status=401)

    clase = SERVICIOS.get(servicio)
    if clase is None or metodo.startswith('_') or not callable(getattr(clase, metodo, None)):
        return JsonResponse({'ok': False, 'error': 'no_encontrado'}, status=404)

    try:
        cuerpo = json.loads(request.body or b'{}')
        args = decodificar(cuerpo.get('args', []))
        kwargs = decodificar(cuerpo.get('kwargs', {}))
    except (ValueError, AttributeError):
        return JsonResponse({'ok': False, 'error': 'peticion_invalida'}, status=400)

    try:
        resultado = getattr(clase, metodo)(*args, **kwargs)
    except ValidationError as e:
        return JsonResponse({'ok': False, 'error': 'validacion', 'mensajes': e.messages}, status=422)
    except Exception as e:  # noqa: BLE001 - se devuelve a la presentación como error interno
        return JsonResponse({'ok': False, 'error': 'interno', 'detalle': f'{type(e).__name__}: {e}'}, status=500)

    return JsonResponse({'ok': True, 'resultado': codificar(resultado)})

from django.http import HttpResponse
from django.utils.html import escape

from .remote import ServicioNoDisponible


class ServicioNoDisponibleMiddleware:
    """Si la capa de negocio (PC 2) no responde, muestra un aviso claro en vez de un error 500."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_exception(self, request, exception):
        if isinstance(exception, ServicioNoDisponible):
            html = (
                '<!DOCTYPE html><html lang="es"><meta charset="utf-8"><title>Capa de negocio no disponible</title>'
                '<body style="font-family:sans-serif;max-width:640px;margin:4rem auto">'
                '<h1>Capa de negocio no disponible</h1>'
                f'<p>{escape(str(exception))}</p>'
                '<p>Verifica que la PC 2 esté encendida, con el servicio levantado y que <code>NEGOCIO_URL</code> sea correcta.</p>'
                '</body></html>'
            )
            return HttpResponse(html, status=503)
        return None

"""
Punto único por el que la capa de presentación obtiene los services.

  - monolito / negocio -> los services reales (`services.py`)
  - presentacion       -> proxies que llaman por HTTP a la PC 2 (`remote.py`)

Así views.py y forms.py son idénticos en los tres modos.
"""
from django.conf import settings

if settings.NODE_ROLE == 'presentacion':
    from .remote import (  # noqa: F401
        DeporteService, ParticipanteService, EventoService, EquipoService,
        SedeService, CategoriaService, ArbitroService,
    )
else:
    from .services import (  # noqa: F401
        DeporteService, ParticipanteService, EventoService, EquipoService,
        SedeService, CategoriaService, ArbitroService,
    )

from .models import Deporte, Participante, Evento, Equipo, Sede, Categoria, Arbitro

SERVICIO_POR_MODELO = {
    Deporte: DeporteService,
    Participante: ParticipanteService,
    Evento: EventoService,
    Equipo: EquipoService,
    Sede: SedeService,
    Categoria: CategoriaService,
    Arbitro: ArbitroService,
}

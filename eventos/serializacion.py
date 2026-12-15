"""
Serialización compartida entre la capa de negocio (PC 2) y la de presentación (PC 1).

La PC 2 convierte lo que devuelven los services (modelos, querysets, fechas...) a JSON.
La PC 1 reconstruye instancias de modelo *sin tocar la base de datos*: las relaciones
(FK, M2M y relaciones inversas) se dejan precargadas en la caché de Django, de modo que
las plantillas siguen funcionando igual (`evento.deporte.nombre`, `evento.arbitros.all`...).
"""
import datetime

from django.apps import apps
from django.db import models

from .repositories import SIN_CAMBIO

MAX_PROFUNDIDAD_FK = 4


# ======================= CODIFICAR (PC 2) =======================

def codificar(valor):
    """Convierte un valor Python (resultado de un service) a algo serializable en JSON."""
    if isinstance(valor, models.Model):
        return _codificar_modelo(valor)
    if isinstance(valor, models.QuerySet):
        return _codificar_lista(valor.model, valor, con_conjuntos=True)
    if valor is SIN_CAMBIO:
        return {'__t': 'sin_cambio'}
    if isinstance(valor, datetime.datetime):
        return {'__t': 'dt', 'v': valor.isoformat()}
    if isinstance(valor, datetime.date):
        return {'__t': 'd', 'v': valor.isoformat()}
    if isinstance(valor, (list, tuple)):
        return [codificar(x) for x in valor]
    if isinstance(valor, dict):
        return {str(k): codificar(x) for k, x in valor.items()}
    return valor


def _codificar_lista(modelo, objetos, con_conjuntos=False):
    return {
        '__t': 'qs',
        'm': modelo._meta.label_lower,
        'items': [_codificar_modelo(o, con_conjuntos=con_conjuntos) for o in objetos],
    }


def _codificar_modelo(obj, con_conjuntos=True, nivel=0):
    meta = obj._meta
    datos = {
        '__t': 'model',
        'm': meta.label_lower,
        'f': {f.attname: codificar(f.value_from_object(obj)) for f in meta.concrete_fields},
        'fk': {},
        'sets': {},
    }
    if nivel < MAX_PROFUNDIDAD_FK:
        for f in meta.concrete_fields:
            if f.many_to_one:
                rel = getattr(obj, f.name)
                datos['fk'][f.name] = None if rel is None else _codificar_modelo(rel, False, nivel + 1)
    if con_conjuntos:
        for f in meta.get_fields():
            if isinstance(f, models.ManyToManyField):
                nombre, rel_modelo = f.name, f.related_model
            elif isinstance(f, (models.ManyToOneRel, models.ManyToManyRel)) and f.related_name:
                # Solo relaciones inversas con related_name explícito (las demás no se usan)
                nombre, rel_modelo = f.get_accessor_name(), f.related_model
            else:
                continue
            datos['sets'][nombre] = _codificar_lista(rel_modelo, getattr(obj, nombre).all())
    return datos


# ======================= DECODIFICAR =======================

class ListaRemota:
    """
    Sustituto mínimo de un QuerySet para la capa de presentación.
    Guarda los objetos ya traídos de la capa de negocio (carga perezosa) y ofrece lo que
    Django, los formularios y las plantillas necesitan (`count`, `get`, `filter(pk__in=...)`...).
    """
    _prefetch_related_lookups = ()
    ordered = True

    def __init__(self, modelo, items=None, cargador=None):
        self.model = modelo
        self._cache = None if items is None else list(items)
        self._cargador = cargador

    @property
    def _items(self):
        if self._cache is None:
            self._cache = list(self._cargador())
        return self._cache

    # --- protocolo de colección ---
    def __iter__(self):
        return iter(self._items)

    def __len__(self):
        return len(self._items)

    def __bool__(self):
        return bool(self._items)

    def __getitem__(self, indice):
        if isinstance(indice, slice):
            return ListaRemota(self.model, self._items[indice])
        return self._items[indice]

    # --- API tipo QuerySet ---
    def all(self):
        return ListaRemota(self.model, cargador=lambda: self._items)

    def none(self):
        return ListaRemota(self.model, [])

    def count(self):
        return len(self._items)

    def exists(self):
        return bool(self._items)

    def iterator(self, *args, **kwargs):
        return iter(self._items)

    def order_by(self, *args, **kwargs):
        return self

    def select_related(self, *args, **kwargs):
        return self

    def prefetch_related(self, *args, **kwargs):
        return self

    def filter(self, **criterios):
        if criterios and set(criterios) <= {'pk', 'id'}:
            valor = str(next(iter(criterios.values())))
            return ListaRemota(self.model, [o for o in self._items if str(o.pk) == valor])
        if set(criterios) <= {'pk__in', 'id__in'}:
            ids = {str(v) for v in next(iter(criterios.values()))}
            return ListaRemota(self.model, [o for o in self._items if str(o.pk) in ids])
        raise NotImplementedError(f"ListaRemota solo soporta filter(pk=...) y filter(pk__in=...), no {list(criterios)}")

    def get(self, **criterios):
        if set(criterios) <= {'pk', 'id'} and criterios:
            valor = str(next(iter(criterios.values())))
            for obj in self._items:
                if str(obj.pk) == valor:
                    return obj
            raise self.model.DoesNotExist(f"{self.model.__name__} {valor} no existe")
        raise NotImplementedError(f"ListaRemota solo soporta get(pk=...), no {list(criterios)}")


def decodificar(valor):
    """Reconstruye valores Python (y modelos sin BD) a partir del JSON de la capa de negocio."""
    if isinstance(valor, list):
        return [decodificar(x) for x in valor]
    if isinstance(valor, dict):
        tipo = valor.get('__t')
        if tipo == 'model':
            return _decodificar_modelo(valor)
        if tipo == 'qs':
            return _decodificar_lista(valor)
        if tipo == 'dt':
            return datetime.datetime.fromisoformat(valor['v'])
        if tipo == 'd':
            return datetime.date.fromisoformat(valor['v'])
        if tipo == 'sin_cambio':
            return SIN_CAMBIO
        return {k: decodificar(x) for k, x in valor.items()}
    return valor


def _decodificar_lista(datos):
    modelo = apps.get_model(datos['m'])
    return ListaRemota(modelo, [_decodificar_modelo(d) for d in datos['items']])


def _decodificar_modelo(datos):
    modelo = apps.get_model(datos['m'])
    obj = modelo(**{nombre: decodificar(v) for nombre, v in datos['f'].items()})
    obj._state.adding = False
    obj._state.db = 'default'

    for nombre, rel in datos.get('fk', {}).items():
        modelo._meta.get_field(nombre).set_cached_value(obj, None if rel is None else _decodificar_modelo(rel))

    if datos.get('sets'):
        obj._prefetched_objects_cache = {}
        for nombre, lista in datos['sets'].items():
            items = _decodificar_lista(lista)
            qs = items.model._default_manager.none()
            qs._result_cache = list(items)
            qs._prefetch_done = True
            obj._prefetched_objects_cache[nombre] = qs
    return obj

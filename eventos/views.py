from django.http import Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, CreateView, DetailView, UpdateView, DeleteView
from django.contrib import messages
from django.urls import reverse_lazy
from django.core.exceptions import ValidationError
from .models import Deporte, Evento, Participante, Equipo, Sede, Categoria, Arbitro, EventoParticipante
from .forms import DeporteForm, EventoForm, ParticipanteForm, EquipoForm, SedeForm, CategoriaForm, ArbitroForm, InscripcionForm
from .gateway import DeporteService, EventoService, ParticipanteService, EquipoService, SedeService, CategoriaService, ArbitroService


class ObjetoPorServicioMixin:
    """
    Las vistas de editar/eliminar obtienen el objeto desde el service (no desde el ORM),
    así funcionan igual cuando la presentación corre en otra PC sin base de datos.
    """
    servicio = None
    metodo_obtener = 'obtener_por_id'

    def get_object(self, queryset=None):
        obj = getattr(self.servicio, self.metodo_obtener)(self.kwargs.get('pk'))
        if obj is None:
            raise Http404('No encontrado')
        return obj


# ==================== VISTAS PARA DEPORTES ====================

class DeporteListView(ListView):
    """Vista para listar todos los deportes"""
    model = Deporte
    template_name = 'eventos/lista_deportes.html'
    context_object_name = 'deportes'

    def get_queryset(self):
        return DeporteService.obtener_todos()


class DeporteCreateView(CreateView):
    """Vista para crear un nuevo deporte"""
    model = Deporte
    form_class = DeporteForm
    template_name = 'eventos/crear_deporte.html'
    success_url = reverse_lazy('eventos:lista_deportes')

    def form_valid(self, form):
        try:
            nombre = form.cleaned_data['nombre']
            descripcion = form.cleaned_data.get('descripcion', '')
            DeporteService.crear(nombre=nombre, descripcion=descripcion)
            messages.success(self.request, f'Deporte "{nombre}" creado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return self.form_invalid(form)


class DeporteDetailView(DetailView):
    """Vista para ver los detalles de un deporte"""
    model = Deporte
    template_name = 'eventos/detalle_deporte.html'
    context_object_name = 'deporte'

    def get_object(self):
        deporte_id = self.kwargs.get('pk')
        deporte = DeporteService.obtener_por_id(deporte_id)
        if not deporte:
            messages.error(self.request, 'Deporte no encontrado.')
            return None
        return deporte

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.object:
            context['eventos'] = EventoService.obtener_por_deporte(self.object.id)
        return context


class DeporteUpdateView(ObjetoPorServicioMixin, UpdateView):
    """Vista para actualizar un deporte"""
    servicio = DeporteService
    model = Deporte
    form_class = DeporteForm
    template_name = 'eventos/crear_deporte.html'
    success_url = reverse_lazy('eventos:lista_deportes')

    def form_valid(self, form):
        try:
            deporte_id = self.kwargs.get('pk')
            nombre = form.cleaned_data.get('nombre')
            descripcion = form.cleaned_data.get('descripcion')
            DeporteService.actualizar(deporte_id, nombre=nombre, descripcion=descripcion)
            messages.success(self.request, 'Deporte actualizado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return self.form_invalid(form)


class DeporteDeleteView(ObjetoPorServicioMixin, DeleteView):
    """Vista para eliminar un deporte"""
    servicio = DeporteService
    model = Deporte
    template_name = 'eventos/eliminar_deporte.html'
    success_url = reverse_lazy('eventos:lista_deportes')

    def form_valid(self, form):
        try:
            deporte_id = self.kwargs.get('pk')
            DeporteService.eliminar(deporte_id)
            messages.success(self.request, 'Deporte eliminado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return redirect(self.success_url)


# ==================== VISTAS PARA PARTICIPANTES ====================

class ParticipanteListView(ListView):
    """Vista para listar todos los participantes"""
    model = Participante
    template_name = 'eventos/lista_participantes.html'
    context_object_name = 'participantes'

    def get_queryset(self):
        return ParticipanteService.obtener_todos()


class ParticipanteCreateView(CreateView):
    """Vista para crear un nuevo participante"""
    model = Participante
    form_class = ParticipanteForm
    template_name = 'eventos/crear_participante.html'
    success_url = reverse_lazy('eventos:lista_participantes')

    def form_valid(self, form):
        try:
            nombre = form.cleaned_data['nombre']
            apellido = form.cleaned_data['apellido']
            email = form.cleaned_data['email']
            telefono = form.cleaned_data.get('telefono', '')
            ParticipanteService.crear(
                nombre=nombre,
                apellido=apellido,
                email=email,
                telefono=telefono
            )
            messages.success(self.request, f'Participante "{nombre} {apellido}" creado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return self.form_invalid(form)


class ParticipanteDetailView(DetailView):
    """Vista para ver los detalles de un participante"""
    model = Participante
    template_name = 'eventos/detalle_participante.html'
    context_object_name = 'participante'

    def get_object(self):
        participante_id = self.kwargs.get('pk')
        participante = ParticipanteService.obtener_por_id(participante_id)
        if not participante:
            messages.error(self.request, 'Participante no encontrado.')
            return None
        return participante

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.object:
            context['eventos'] = self.object.eventos.all()
        return context


class ParticipanteUpdateView(ObjetoPorServicioMixin, UpdateView):
    """Vista para actualizar un participante"""
    servicio = ParticipanteService
    model = Participante
    form_class = ParticipanteForm
    template_name = 'eventos/crear_participante.html'
    success_url = reverse_lazy('eventos:lista_participantes')

    def form_valid(self, form):
        try:
            participante_id = self.kwargs.get('pk')
            nombre = form.cleaned_data.get('nombre')
            apellido = form.cleaned_data.get('apellido')
            email = form.cleaned_data.get('email')
            telefono = form.cleaned_data.get('telefono')
            ParticipanteService.actualizar(
                participante_id,
                nombre=nombre,
                apellido=apellido,
                email=email,
                telefono=telefono
            )
            messages.success(self.request, 'Participante actualizado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return self.form_invalid(form)


class ParticipanteDeleteView(ObjetoPorServicioMixin, DeleteView):
    """Vista para eliminar un participante"""
    servicio = ParticipanteService
    model = Participante
    template_name = 'eventos/eliminar_participante.html'
    success_url = reverse_lazy('eventos:lista_participantes')

    def form_valid(self, form):
        try:
            participante_id = self.kwargs.get('pk')
            ParticipanteService.eliminar(participante_id)
            messages.success(self.request, 'Participante eliminado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return redirect(self.success_url)


# ==================== VISTAS PARA EVENTOS ====================

class EventoListView(ListView):
    """Vista para listar todos los eventos"""
    model = Evento
    template_name = 'eventos/lista_eventos.html'
    context_object_name = 'eventos'

    def get_queryset(self):
        return EventoService.obtener_todos()


class EventoCreateView(CreateView):
    """Vista para crear un nuevo evento"""
    model = Evento
    form_class = EventoForm
    template_name = 'eventos/crear_evento.html'
    success_url = reverse_lazy('eventos:lista_eventos')

    def form_valid(self, form):
        try:
            nombre = form.cleaned_data['nombre']
            deporte_id = form.cleaned_data['deporte'].id
            fecha = form.cleaned_data['fecha']
            lugar = form.cleaned_data['lugar']
            descripcion = form.cleaned_data.get('descripcion', '')
            EventoService.crear(
                nombre=nombre,
                deporte_id=deporte_id,
                fecha=fecha,
                lugar=lugar,
                descripcion=descripcion,
                sede_id=form.cleaned_data['sede'].id if form.cleaned_data.get('sede') else None,
                arbitro_ids=[a.id for a in form.cleaned_data.get('arbitros', [])]
            )
            messages.success(self.request, f'Evento "{nombre}" creado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return self.form_invalid(form)


class EventoDetailView(DetailView):
    """Vista para ver los detalles de un evento"""
    model = Evento
    template_name = 'eventos/detalle_evento.html'
    context_object_name = 'evento'

    def get_object(self):
        evento_id = self.kwargs.get('pk')
        evento = EventoService.obtener_por_id(evento_id)
        if not evento:
            messages.error(self.request, 'Evento no encontrado.')
            return None
        return evento

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.object:
            context['participantes'] = self.object.participantes.all()
            context['todos_participantes'] = ParticipanteService.obtener_todos()
        return context


class EventoUpdateView(ObjetoPorServicioMixin, UpdateView):
    """Vista para actualizar un evento"""
    servicio = EventoService
    model = Evento
    form_class = EventoForm
    template_name = 'eventos/crear_evento.html'
    success_url = reverse_lazy('eventos:lista_eventos')

    def form_valid(self, form):
        try:
            evento_id = self.kwargs.get('pk')
            nombre = form.cleaned_data.get('nombre')
            deporte_id = form.cleaned_data.get('deporte').id if form.cleaned_data.get('deporte') else None
            fecha = form.cleaned_data.get('fecha')
            lugar = form.cleaned_data.get('lugar')
            descripcion = form.cleaned_data.get('descripcion')
            EventoService.actualizar(
                evento_id,
                nombre=nombre,
                deporte_id=deporte_id,
                fecha=fecha,
                lugar=lugar,
                descripcion=descripcion,
                sede_id=form.cleaned_data['sede'].id if form.cleaned_data.get('sede') else None,
                arbitro_ids=[a.id for a in form.cleaned_data.get('arbitros', [])]
            )
            messages.success(self.request, 'Evento actualizado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return self.form_invalid(form)


class EventoDeleteView(ObjetoPorServicioMixin, DeleteView):
    """Vista para eliminar un evento"""
    servicio = EventoService
    model = Evento
    template_name = 'eventos/eliminar_evento.html'
    success_url = reverse_lazy('eventos:lista_eventos')

    def form_valid(self, form):
        try:
            evento_id = self.kwargs.get('pk')
            EventoService.eliminar(evento_id)
            messages.success(self.request, 'Evento eliminado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return redirect(self.success_url)


# ==================== VISTAS PARA EQUIPOS ====================

class EquipoListView(ListView):
    """Vista para listar todos los equipos"""
    model = Equipo
    template_name = 'eventos/lista_equipos.html'
    context_object_name = 'equipos'

    def get_queryset(self):
        return EquipoService.obtener_todos()


class EquipoCreateView(CreateView):
    """Vista para crear un nuevo equipo"""
    model = Equipo
    form_class = EquipoForm
    template_name = 'eventos/crear_equipo.html'
    success_url = reverse_lazy('eventos:lista_equipos')

    def form_valid(self, form):
        try:
            EquipoService.crear(
                nombre=form.cleaned_data['nombre'],
                deporte_id=form.cleaned_data['deporte'].id,
                ciudad=form.cleaned_data['ciudad'],
                fecha_fundacion=form.cleaned_data.get('fecha_fundacion'),
            )
            messages.success(self.request, f'Equipo "{form.cleaned_data["nombre"]}" creado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return self.form_invalid(form)


class EquipoDetailView(DetailView):
    """Vista para ver los detalles de un equipo"""
    model = Equipo
    template_name = 'eventos/detalle_equipo.html'
    context_object_name = 'equipo'

    def get_object(self):
        equipo = EquipoService.obtener_por_id(self.kwargs.get('pk'))
        if not equipo:
            messages.error(self.request, 'Equipo no encontrado.')
            return None
        return equipo


class EquipoUpdateView(ObjetoPorServicioMixin, UpdateView):
    """Vista para actualizar un equipo"""
    servicio = EquipoService
    model = Equipo
    form_class = EquipoForm
    template_name = 'eventos/crear_equipo.html'
    success_url = reverse_lazy('eventos:lista_equipos')

    def form_valid(self, form):
        try:
            EquipoService.actualizar(
                self.kwargs.get('pk'),
                nombre=form.cleaned_data['nombre'],
                deporte_id=form.cleaned_data['deporte'].id,
                ciudad=form.cleaned_data['ciudad'],
                fecha_fundacion=form.cleaned_data.get('fecha_fundacion'),
            )
            messages.success(self.request, 'Equipo actualizado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return self.form_invalid(form)


class EquipoDeleteView(ObjetoPorServicioMixin, DeleteView):
    """Vista para eliminar un equipo"""
    servicio = EquipoService
    model = Equipo
    template_name = 'eventos/eliminar_equipo.html'
    success_url = reverse_lazy('eventos:lista_equipos')

    def form_valid(self, form):
        try:
            EquipoService.eliminar(self.kwargs.get('pk'))
            messages.success(self.request, 'Equipo eliminado exitosamente.')
        except ValidationError as e:
            messages.error(self.request, str(e))
        return redirect(self.success_url)


# ==================== VISTAS PARA SEDES ====================

class SedeListView(ListView):
    """Vista para listar sedes"""
    model = Sede
    template_name = 'eventos/lista_sedes.html'
    context_object_name = 'sedes'

    def get_queryset(self):
        return SedeService.obtener_todos()


class SedeCreateView(CreateView):
    """Vista para crear una sede"""
    model = Sede
    form_class = SedeForm
    template_name = 'eventos/crear_sede.html'
    success_url = reverse_lazy('eventos:lista_sedes')

    def form_valid(self, form):
        datos = {
            'nombre': form.cleaned_data.get('nombre'),
            'direccion': form.cleaned_data.get('direccion'),
            'ciudad': form.cleaned_data.get('ciudad'),
            'capacidad': form.cleaned_data.get('capacidad'),
        }
        try:
            SedeService.crear(**datos)
            messages.success(self.request, 'Sede creada exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return self.form_invalid(form)


class SedeDetailView(DetailView):
    """Vista para ver el detalle de una sede"""
    model = Sede
    template_name = 'eventos/detalle_sede.html'
    context_object_name = 'sede'

    def get_object(self):
        obj = SedeService.obtener_por_id(self.kwargs.get('pk'))
        if not obj:
            messages.error(self.request, 'Sede no encontrada.')
            return None
        return obj


class SedeUpdateView(ObjetoPorServicioMixin, UpdateView):
    """Vista para actualizar una sede"""
    servicio = SedeService
    model = Sede
    form_class = SedeForm
    template_name = 'eventos/crear_sede.html'
    success_url = reverse_lazy('eventos:lista_sedes')

    def form_valid(self, form):
        datos = {
            'nombre': form.cleaned_data.get('nombre'),
            'direccion': form.cleaned_data.get('direccion'),
            'ciudad': form.cleaned_data.get('ciudad'),
            'capacidad': form.cleaned_data.get('capacidad'),
        }
        try:
            SedeService.actualizar(self.kwargs.get('pk'), **datos)
            messages.success(self.request, 'Sede actualizada exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return self.form_invalid(form)


class SedeDeleteView(ObjetoPorServicioMixin, DeleteView):
    """Vista para eliminar una sede"""
    servicio = SedeService
    model = Sede
    template_name = 'eventos/eliminar_sede.html'
    success_url = reverse_lazy('eventos:lista_sedes')

    def form_valid(self, form):
        try:
            SedeService.eliminar(self.kwargs.get('pk'))
            messages.success(self.request, 'Sede eliminada exitosamente.')
        except ValidationError as e:
            messages.error(self.request, str(e))
        return redirect(self.success_url)


# ==================== VISTAS PARA CATEGORÍAS ====================

class CategoriaListView(ListView):
    """Vista para listar categorías"""
    model = Categoria
    template_name = 'eventos/lista_categorias.html'
    context_object_name = 'categorias'

    def get_queryset(self):
        return CategoriaService.obtener_todos()


class CategoriaCreateView(CreateView):
    """Vista para crear una categoría"""
    model = Categoria
    form_class = CategoriaForm
    template_name = 'eventos/crear_categoria.html'
    success_url = reverse_lazy('eventos:lista_categorias')

    def form_valid(self, form):
        datos = {
            'evento_id': form.cleaned_data['evento'].id,
            'nombre': form.cleaned_data.get('nombre'),
            'descripcion': form.cleaned_data.get('descripcion'),
            'cupo_maximo': form.cleaned_data.get('cupo_maximo'),
        }
        try:
            CategoriaService.crear(**datos)
            messages.success(self.request, 'Categoría creada exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return self.form_invalid(form)


class CategoriaDetailView(DetailView):
    """Vista para ver el detalle de una categoría"""
    model = Categoria
    template_name = 'eventos/detalle_categoria.html'
    context_object_name = 'categoria'

    def get_object(self):
        obj = CategoriaService.obtener_por_id(self.kwargs.get('pk'))
        if not obj:
            messages.error(self.request, 'Categoría no encontrada.')
            return None
        return obj


class CategoriaUpdateView(ObjetoPorServicioMixin, UpdateView):
    """Vista para actualizar una categoría"""
    servicio = CategoriaService
    model = Categoria
    form_class = CategoriaForm
    template_name = 'eventos/crear_categoria.html'
    success_url = reverse_lazy('eventos:lista_categorias')

    def form_valid(self, form):
        datos = {
            'evento_id': form.cleaned_data['evento'].id,
            'nombre': form.cleaned_data.get('nombre'),
            'descripcion': form.cleaned_data.get('descripcion'),
            'cupo_maximo': form.cleaned_data.get('cupo_maximo'),
        }
        try:
            CategoriaService.actualizar(self.kwargs.get('pk'), **datos)
            messages.success(self.request, 'Categoría actualizada exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return self.form_invalid(form)


class CategoriaDeleteView(ObjetoPorServicioMixin, DeleteView):
    """Vista para eliminar una categoría"""
    servicio = CategoriaService
    model = Categoria
    template_name = 'eventos/eliminar_categoria.html'
    success_url = reverse_lazy('eventos:lista_categorias')

    def form_valid(self, form):
        try:
            CategoriaService.eliminar(self.kwargs.get('pk'))
            messages.success(self.request, 'Categoría eliminada exitosamente.')
        except ValidationError as e:
            messages.error(self.request, str(e))
        return redirect(self.success_url)


# ==================== VISTAS PARA ÁRBITROS ====================

class ArbitroListView(ListView):
    """Vista para listar árbitros"""
    model = Arbitro
    template_name = 'eventos/lista_arbitros.html'
    context_object_name = 'arbitros'

    def get_queryset(self):
        return ArbitroService.obtener_todos()


class ArbitroCreateView(CreateView):
    """Vista para crear un árbitro"""
    model = Arbitro
    form_class = ArbitroForm
    template_name = 'eventos/crear_arbitro.html'
    success_url = reverse_lazy('eventos:lista_arbitros')

    def form_valid(self, form):
        datos = {
            'nombre': form.cleaned_data.get('nombre'),
            'apellido': form.cleaned_data.get('apellido'),
            'licencia': form.cleaned_data.get('licencia'),
            'telefono': form.cleaned_data.get('telefono'),
            'email': form.cleaned_data.get('email'),
        }
        try:
            ArbitroService.crear(**datos)
            messages.success(self.request, 'Árbitro creado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return self.form_invalid(form)


class ArbitroDetailView(DetailView):
    """Vista para ver el detalle de un árbitro"""
    model = Arbitro
    template_name = 'eventos/detalle_arbitro.html'
    context_object_name = 'arbitro'

    def get_object(self):
        obj = ArbitroService.obtener_por_id(self.kwargs.get('pk'))
        if not obj:
            messages.error(self.request, 'Árbitro no encontrado.')
            return None
        return obj


class ArbitroUpdateView(ObjetoPorServicioMixin, UpdateView):
    """Vista para actualizar un árbitro"""
    servicio = ArbitroService
    model = Arbitro
    form_class = ArbitroForm
    template_name = 'eventos/crear_arbitro.html'
    success_url = reverse_lazy('eventos:lista_arbitros')

    def form_valid(self, form):
        datos = {
            'nombre': form.cleaned_data.get('nombre'),
            'apellido': form.cleaned_data.get('apellido'),
            'licencia': form.cleaned_data.get('licencia'),
            'telefono': form.cleaned_data.get('telefono'),
            'email': form.cleaned_data.get('email'),
        }
        try:
            ArbitroService.actualizar(self.kwargs.get('pk'), **datos)
            messages.success(self.request, 'Árbitro actualizado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return self.form_invalid(form)


class ArbitroDeleteView(ObjetoPorServicioMixin, DeleteView):
    """Vista para eliminar un árbitro"""
    servicio = ArbitroService
    model = Arbitro
    template_name = 'eventos/eliminar_arbitro.html'
    success_url = reverse_lazy('eventos:lista_arbitros')

    def form_valid(self, form):
        try:
            ArbitroService.eliminar(self.kwargs.get('pk'))
            messages.success(self.request, 'Árbitro eliminado exitosamente.')
        except ValidationError as e:
            messages.error(self.request, str(e))
        return redirect(self.success_url)


# ==================== VISTAS PARA INSCRIPCIONES ====================

class InscripcionListView(ListView):
    """Vista para listar todas las inscripciones"""
    model = EventoParticipante
    template_name = 'eventos/lista_inscripciones.html'
    context_object_name = 'inscripciones'

    def get_queryset(self):
        return EventoService.obtener_inscripciones()


class InscripcionCreateView(CreateView):
    """Vista para inscribir un participante en un evento"""
    model = EventoParticipante
    form_class = InscripcionForm
    template_name = 'eventos/crear_inscripcion.html'
    success_url = reverse_lazy('eventos:lista_inscripciones')

    def get_initial(self):
        # Permite llegar desde el detalle del evento con ?evento=<id>
        initial = super().get_initial()
        if self.request.GET.get('evento'):
            initial['evento'] = self.request.GET['evento']
        return initial

    def form_valid(self, form):
        data = form.cleaned_data
        try:
            EventoService.inscribir_participante(
                data['evento'].id,
                data['participante'].id,
                numero_inscripcion=data.get('numero_inscripcion'),
                equipo_id=data['equipo'].id if data.get('equipo') else None,
                categoria_id=data['categoria'].id if data.get('categoria') else None,
            )
            messages.success(self.request, 'Inscripción registrada exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return self.form_invalid(form)


class InscripcionDeleteView(ObjetoPorServicioMixin, DeleteView):
    """Vista para cancelar una inscripción"""
    servicio = EventoService
    metodo_obtener = 'obtener_inscripcion'
    model = EventoParticipante
    template_name = 'eventos/eliminar_inscripcion.html'
    success_url = reverse_lazy('eventos:lista_inscripciones')

    def form_valid(self, form):
        try:
            EventoService.cancelar_inscripcion(self.kwargs.get('pk'))
            messages.success(self.request, 'Inscripción cancelada exitosamente.')
        except ValidationError as e:
            messages.error(self.request, str(e))
        return redirect(self.success_url)


# ==================== VISTA PRINCIPAL ====================

def home(request):
    """Vista principal del sistema"""
    context = {
        'total_deportes': DeporteService.obtener_todos().count(),
        'total_eventos': EventoService.obtener_todos().count(),
        'total_participantes': ParticipanteService.obtener_todos().count(),
        'eventos_futuros': EventoService.obtener_futuros()[:5],
    }
    return render(request, 'eventos/home.html', context)

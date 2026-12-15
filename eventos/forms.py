from django import forms
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import Deporte, Evento, Participante, Equipo, Sede, Categoria, Arbitro, EventoParticipante
from .gateway import SERVICIO_POR_MODELO

EN_PRESENTACION = settings.NODE_ROLE == 'presentacion'


class FormularioBase(forms.ModelForm):
    """
    Base de los formularios. En la PC de presentación no hay base de datos, por lo que:
      - las opciones de los campos de selección se piden a la capa de negocio (`opciones`)
      - no se valida contra la BD (unicidad, existencia de FK): eso lo hace el service
    En modo monolito se comporta como un ModelForm normal.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if EN_PRESENTACION:
            for campo in self.fields.values():
                if isinstance(campo, forms.ModelChoiceField):
                    campo.queryset = self.opciones(campo.queryset.model)

    @staticmethod
    def opciones(modelo):
        """Opciones de un campo de selección: ORM en monolito, capa de negocio en presentación"""
        if EN_PRESENTACION:
            return SERVICIO_POR_MODELO[modelo].obtener_todos()
        return modelo.objects.all()

    def _post_clean(self):
        if EN_PRESENTACION:
            return
        super()._post_clean()


class DeporteForm(FormularioBase):
    """Formulario para crear y editar Deportes"""

    class Meta:
        model = Deporte
        fields = ['nombre', 'descripcion']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese el nombre del deporte'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Ingrese una descripción del deporte (opcional)'
            })
        }
        labels = {
            'nombre': 'Nombre del Deporte',
            'descripcion': 'Descripción'
        }

    def clean_nombre(self):
        nombre = self.cleaned_data.get('nombre')
        if nombre:
            nombre = nombre.strip()
            if not nombre:
                raise ValidationError("El nombre no puede estar vacío")
        return nombre


class ParticipanteForm(FormularioBase):
    """Formulario para crear y editar Participantes"""

    class Meta:
        model = Participante
        fields = ['nombre', 'apellido', 'email', 'telefono']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese el nombre'
            }),
            'apellido': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese el apellido'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'ejemplo@correo.com'
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese el teléfono (opcional)'
            })
        }
        labels = {
            'nombre': 'Nombre',
            'apellido': 'Apellido',
            'email': 'Email',
            'telefono': 'Teléfono'
        }

    def clean_nombre(self):
        nombre = self.cleaned_data.get('nombre')
        if nombre:
            nombre = nombre.strip()
            if not nombre:
                raise ValidationError("El nombre no puede estar vacío")
        return nombre

    def clean_apellido(self):
        apellido = self.cleaned_data.get('apellido')
        if apellido:
            apellido = apellido.strip()
            if not apellido:
                raise ValidationError("El apellido no puede estar vacío")
        return apellido

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:
            email = email.strip().lower()
        return email


class EventoForm(FormularioBase):
    """Formulario para crear y editar Eventos"""

    class Meta:
        model = Evento
        fields = ['nombre', 'deporte', 'fecha', 'lugar', 'sede', 'arbitros', 'descripcion']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese el nombre del evento'
            }),
            'deporte': forms.Select(attrs={
                'class': 'form-control'
            }),
            'fecha': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),
            'lugar': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese el lugar del evento'
            }),
            'sede': forms.Select(attrs={'class': 'form-control'}),
            'arbitros': forms.CheckboxSelectMultiple(),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Ingrese una descripción del evento (opcional)'
            })
        }
        labels = {
            'nombre': 'Nombre del Evento',
            'deporte': 'Deporte',
            'fecha': 'Fecha y Hora',
            'lugar': 'Lugar',
            'sede': 'Sede / Escenario',
            'arbitros': 'Árbitros / Jueces',
            'descripcion': 'Descripción'
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['deporte'].queryset = self.opciones(Deporte).order_by('nombre')
        self.fields['sede'].queryset = self.opciones(Sede).order_by('nombre')
        self.fields['arbitros'].queryset = self.opciones(Arbitro)
        self.fields['arbitros'].required = False
        self.fields['sede'].empty_label = '— Sin sede —'

    def clean_nombre(self):
        nombre = self.cleaned_data.get('nombre')
        if nombre:
            nombre = nombre.strip()
            if not nombre:
                raise ValidationError("El nombre no puede estar vacío")
        return nombre

    def clean_lugar(self):
        lugar = self.cleaned_data.get('lugar')
        if lugar:
            lugar = lugar.strip()
            if not lugar:
                raise ValidationError("El lugar no puede estar vacío")
        return lugar

    def clean_fecha(self):
        fecha = self.cleaned_data.get('fecha')
        if fecha:
            # Validar que la fecha no sea en el pasado
            if fecha < timezone.now():
                raise ValidationError("No se pueden crear eventos en el pasado")
        return fecha


class EquipoForm(FormularioBase):
    """Formulario para crear y editar Equipos"""

    class Meta:
        model = Equipo
        fields = ['nombre', 'deporte', 'ciudad', 'fecha_fundacion']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ingrese el nombre del equipo'}),
            'deporte': forms.Select(attrs={'class': 'form-control'}),
            'ciudad': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ingrese la ciudad'}),
            'fecha_fundacion': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d'),
        }
        labels = {
            'nombre': 'Nombre del Equipo',
            'deporte': 'Deporte',
            'ciudad': 'Ciudad',
            'fecha_fundacion': 'Fecha de Fundación',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['deporte'].queryset = self.opciones(Deporte).order_by('nombre')

    def clean_nombre(self):
        nombre = (self.cleaned_data.get('nombre') or '').strip()
        if not nombre:
            raise ValidationError("El nombre no puede estar vacío")
        return nombre

    def clean_ciudad(self):
        ciudad = (self.cleaned_data.get('ciudad') or '').strip()
        if not ciudad:
            raise ValidationError("La ciudad no puede estar vacía")
        return ciudad


class SedeForm(FormularioBase):
    """Formulario para crear y editar Sedes"""

    class Meta:
        model = Sede
        fields = ['nombre', 'direccion', 'ciudad', 'capacidad']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre de la sede'}),
            'direccion': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Dirección'}),
            'ciudad': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ciudad'}),
            'capacidad': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Capacidad de espectadores', 'min': 1})
        }
        labels = {
            'nombre': 'Nombre',
            'direccion': 'Dirección',
            'ciudad': 'Ciudad',
            'capacidad': 'Capacidad'
        }


class CategoriaForm(FormularioBase):
    """Formulario para crear y editar Categorías"""

    class Meta:
        model = Categoria
        fields = ['evento', 'nombre', 'descripcion', 'cupo_maximo']
        widgets = {
            'evento': forms.Select(attrs={'class': 'form-control'}),
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej.: Sub-18, Libre, Femenino'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Descripción (opcional)'}),
            'cupo_maximo': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Vacío = sin límite', 'min': 1})
        }
        labels = {
            'evento': 'Evento',
            'nombre': 'Nombre',
            'descripcion': 'Descripción',
            'cupo_maximo': 'Cupo máximo'
        }


class ArbitroForm(FormularioBase):
    """Formulario para crear y editar Árbitros"""

    class Meta:
        model = Arbitro
        fields = ['nombre', 'apellido', 'licencia', 'telefono', 'email']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre'}),
            'apellido': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Apellido'}),
            'licencia': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Número de licencia'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Teléfono (opcional)'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Correo electrónico (opcional)'})
        }
        labels = {
            'nombre': 'Nombre',
            'apellido': 'Apellido',
            'licencia': 'Licencia',
            'telefono': 'Teléfono',
            'email': 'Correo electrónico'
        }


class InscripcionForm(FormularioBase):
    """Formulario para inscribir un participante en un evento"""

    class Meta:
        model = EventoParticipante
        fields = ['evento', 'participante', 'equipo', 'categoria', 'numero_inscripcion']
        widgets = {
            'evento': forms.Select(attrs={'class': 'form-control'}),
            'participante': forms.Select(attrs={'class': 'form-control'}),
            'equipo': forms.Select(attrs={'class': 'form-control'}),
            'categoria': forms.Select(attrs={'class': 'form-control'}),
            'numero_inscripcion': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Opcional: se genera automáticamente'
            }),
        }
        labels = {
            'evento': 'Evento',
            'participante': 'Participante',
            'equipo': 'Equipo / Club',
            'categoria': 'Categoría',
            'numero_inscripcion': 'Número de Inscripción',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['equipo'].empty_label = '— Sin equipo —'
        self.fields['categoria'].empty_label = '— Sin categoría —'
        self.fields['equipo'].required = False
        self.fields['categoria'].required = False
        self.fields['evento'].queryset = self.opciones(Evento).order_by('-fecha')
        self.fields['categoria'].queryset = self.opciones(Categoria).select_related('evento')

    def validate_unique(self):
        # La unicidad evento+participante la valida el servicio con un mensaje de negocio
        pass

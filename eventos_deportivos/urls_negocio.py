"""URLs de la PC 2 (capa de negocio): solo expone la API de servicios."""
from django.urls import path, include

urlpatterns = [
    path('api/', include('eventos.api_urls')),
]

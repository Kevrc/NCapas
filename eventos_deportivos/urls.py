"""
URL configuration for eventos_deportivos project.

Según NODE_ROLE (ver settings.py):
  - monolito:     admin + interfaz web
  - presentacion: solo interfaz web (sin admin: no hay base de datos en esta PC)
La capa de negocio usa eventos_deportivos/urls_negocio.py
"""
from django.conf import settings
from django.contrib import admin
from django.urls import path, include

urlpatterns = []

if settings.NODE_ROLE == 'monolito':
    urlpatterns.append(path('admin/', admin.site.urls))

urlpatterns.append(path('', include('eventos.urls')))

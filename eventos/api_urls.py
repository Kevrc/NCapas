from django.urls import path
from . import api

urlpatterns = [
    path('salud/', api.salud, name='api_salud'),
    path('rpc/<str:servicio>/<str:metodo>/', api.rpc, name='api_rpc'),
]

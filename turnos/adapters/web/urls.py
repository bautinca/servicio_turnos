from django.urls import path

from . import views

app_name = "web"

urlpatterns = [
    path("", views.home, name="home"),
    path("turnos/solicitar/", views.datos_del_paciente, name="datos_del_paciente"),
    path("turnos/solicitar/horario/", views.elegir_horario, name="elegir_horario"),
    path("turnos/solicitar/confirmacion/", views.confirmacion, name="confirmacion"),
]

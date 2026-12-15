from django.apps import AppConfig


class WebConfig(AppConfig):
    """Adaptador de entrada: frontend HTML embebido servido por Django."""

    name = "turnos.adapters.web"
    label = "turnos_web"

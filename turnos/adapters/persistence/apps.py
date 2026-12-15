from django.apps import AppConfig


class PersistenceConfig(AppConfig):
    """Adaptador de salida: implementa los puertos de repositorio sobre PostgreSQL
    usando el ORM de Django. Los modelos ORM viven acá y se mapean a/desde las
    entidades del dominio; nunca se exponen al hexágono."""

    name = "turnos.adapters.persistence"
    label = "turnos_persistence"

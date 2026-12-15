from datetime import datetime

from django.utils import timezone


class RelojDelSistema:
    """Implementa el puerto Reloj: hora local de la odontología (settings.TIME_ZONE)."""

    def ahora(self) -> datetime:
        return timezone.localtime().replace(tzinfo=None)

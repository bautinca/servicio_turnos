from datetime import time
from enum import Enum


class Franja(Enum):
    """Horarios de atención. Hay un único turno por franja y por día."""

    MANANA = "manana"
    TARDE = "tarde"
    NOCHE = "noche"

    @property
    def hora(self) -> time:
        return _HORAS[self]

    @property
    def nombre(self) -> str:
        return _NOMBRES[self]

    @property
    def etiqueta(self) -> str:
        return f"{self.nombre.capitalize()} ({self.hora:%H:%M})"


_HORAS = {
    Franja.MANANA: time(10, 0),
    Franja.TARDE: time(16, 0),
    Franja.NOCHE: time(20, 0),
}

_NOMBRES = {
    Franja.MANANA: "mañana",
    Franja.TARDE: "tarde",
    Franja.NOCHE: "noche",
}

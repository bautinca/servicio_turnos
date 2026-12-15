from dataclasses import dataclass
from datetime import date, datetime

from turnos.domain.franja import Franja
from turnos.domain.paciente import Paciente


@dataclass(frozen=True)
class Turno:
    paciente: Paciente
    fecha: date
    franja: Franja

    @property
    def fecha_hora(self) -> datetime:
        return datetime.combine(self.fecha, self.franja.hora)

    def esta_pendiente(self, ahora: datetime) -> bool:
        """Un turno está pendiente hasta que llega su hora; después se considera pasado."""
        return self.fecha_hora > ahora

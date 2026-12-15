"""Dobles de prueba de los puertos del dominio (sin base de datos)."""

from datetime import date, datetime

from turnos.domain.errores import HorarioNoDisponible, PacienteConTurnoPendiente
from turnos.domain.franja import Franja
from turnos.domain.turno import Turno


class RelojFijo:
    def __init__(self, ahora: datetime):
        self._ahora = ahora

    def ahora(self) -> datetime:
        return self._ahora


class RepositorioDeTurnosEnMemoria:
    def __init__(self, turnos: list[Turno] | None = None):
        self.turnos: list[Turno] = list(turnos or [])

    def turno_pendiente_de(self, email: str, ahora: datetime) -> Turno | None:
        return next(
            (t for t in self.turnos if t.paciente.email == email and t.esta_pendiente(ahora)),
            None,
        )

    def franjas_ocupadas(self, fecha: date) -> set[Franja]:
        return {t.franja for t in self.turnos if t.fecha == fecha}

    def guardar(self, turno: Turno, ahora: datetime) -> None:
        if pendiente := self.turno_pendiente_de(turno.paciente.email, ahora):
            raise PacienteConTurnoPendiente(pendiente)
        if turno.franja in self.franjas_ocupadas(turno.fecha):
            raise HorarioNoDisponible()
        self.turnos.append(turno)

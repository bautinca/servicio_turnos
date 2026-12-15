"""Puertos de salida: lo que el hexágono necesita del mundo exterior.

Los implementan los adaptadores (PostgreSQL, reloj del sistema) y, en los tests, dobles en memoria.
"""

from datetime import date, datetime
from typing import Protocol

from turnos.domain.franja import Franja
from turnos.domain.turno import Turno


class Reloj(Protocol):
    def ahora(self) -> datetime:
        """Fecha y hora local de la odontología (sin zona horaria)."""
        ...


class RepositorioDeTurnos(Protocol):
    def turno_pendiente_de(self, email: str, ahora: datetime) -> Turno | None:
        """El turno del paciente que todavía no pasó, si tiene uno."""
        ...

    def franjas_ocupadas(self, fecha: date) -> set[Franja]: ...

    def guardar(self, turno: Turno, ahora: datetime) -> None:
        """Registra el turno (y el paciente, si es nuevo) de forma atómica.

        Debe garantizar las reglas aun con pedidos simultáneos:
        lanza HorarioNoDisponible si la franja ya fue tomada y
        PacienteConTurnoPendiente si el paciente ya tiene un turno pendiente.
        """
        ...

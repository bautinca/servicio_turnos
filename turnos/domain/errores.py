from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from turnos.domain.turno import Turno


class ErrorDeDominio(Exception):
    """Una regla de negocio impide la operación. El mensaje es apto para el paciente."""


class DatosDePacienteInvalidos(ErrorDeDominio):
    def __init__(self, errores: dict[str, str]):
        self.errores = errores
        super().__init__("; ".join(errores.values()))


class FechaNoReservable(ErrorDeDominio):
    pass


class HorarioNoDisponible(ErrorDeDominio):
    def __init__(self):
        super().__init__("Ese horario ya no está disponible. Elegí otro.")


class PacienteConTurnoPendiente(ErrorDeDominio):
    def __init__(self, turno: Turno):
        self.turno = turno
        super().__init__(
            f"Ya tenés un turno pendiente el {turno.fecha:%d/%m/%Y} a las "
            f"{turno.franja.hora:%H:%M}. Podrás sacar otro cuando ese turno haya pasado."
        )

"""Reglas de la agenda de la odontología: qué días y horarios se pueden reservar."""

from collections.abc import Iterable
from datetime import date, timedelta

from turnos.domain.errores import FechaNoReservable
from turnos.domain.franja import Franja

DIAS_DE_ANTICIPACION = 1
SABADO = 5


def primera_fecha_reservable(hoy: date) -> date:
    return hoy + timedelta(days=DIAS_DE_ANTICIPACION)


def es_dia_de_atencion(fecha: date) -> bool:
    """Se atiende de lunes a viernes."""
    return fecha.weekday() < SABADO


def validar_fecha_reservable(fecha: date, hoy: date) -> None:
    if fecha < primera_fecha_reservable(hoy):
        raise FechaNoReservable("Los turnos se reservan con al menos un día de anticipación.")
    if not es_dia_de_atencion(fecha):
        raise FechaNoReservable("Solo se atiende de lunes a viernes.")


def franjas_libres(ocupadas: Iterable[Franja]) -> list[Franja]:
    """Franjas del día que todavía no tomó nadie, en orden horario."""
    ocupadas = set(ocupadas)
    return [franja for franja in Franja if franja not in ocupadas]

"""Raíz de composición: conecta los casos de uso con sus adaptadores concretos.

Es el único lugar que sabe qué implementación usa cada puerto. Los tests reemplazan `reloj`
para fijar "hoy" (p. ej. monkeypatch.setattr(dependencias, "reloj", RelojFijo(...))).
"""

from turnos.adapters.persistence.repositorio import RepositorioDeTurnosDjango
from turnos.adapters.reloj import RelojDelSistema
from turnos.application.casos_de_uso import (
    ConsultarHorariosDisponibles,
    IniciarSolicitudDeTurno,
    SolicitarTurno,
)
from turnos.domain.puertos import Reloj

reloj: Reloj = RelojDelSistema()


def iniciar_solicitud() -> IniciarSolicitudDeTurno:
    return IniciarSolicitudDeTurno(RepositorioDeTurnosDjango(), reloj)


def consultar_horarios() -> ConsultarHorariosDisponibles:
    return ConsultarHorariosDisponibles(RepositorioDeTurnosDjango(), reloj)


def solicitar_turno() -> SolicitarTurno:
    return SolicitarTurno(RepositorioDeTurnosDjango(), reloj)

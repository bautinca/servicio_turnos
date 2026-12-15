from datetime import date, datetime

import pytest

from tests.fakes import RelojFijo, RepositorioDeTurnosEnMemoria
from turnos.application.casos_de_uso import (
    ConsultarHorariosDisponibles,
    IniciarSolicitudDeTurno,
    SolicitarTurno,
)
from turnos.domain.errores import (
    DatosDePacienteInvalidos,
    FechaNoReservable,
    HorarioNoDisponible,
    PacienteConTurnoPendiente,
)
from turnos.domain.franja import Franja
from turnos.domain.paciente import Paciente
from turnos.domain.turno import Turno

HOY = datetime(2026, 12, 14, 9, 0)  # lunes
MIERCOLES = date(2026, 12, 16)
ANA = Paciente(nombre="Ana", apellido="García", email="ana@mail.com")
LUIS = Paciente(nombre="Luis", apellido="Pérez", email="luis@mail.com")


@pytest.fixture
def repositorio():
    return RepositorioDeTurnosEnMemoria()


@pytest.fixture
def reloj():
    return RelojFijo(HOY)


# --- Paso 1: datos del paciente ---------------------------------------------------------


def test_iniciar_solicitud_devuelve_el_paciente_normalizado(repositorio, reloj):
    paciente = IniciarSolicitudDeTurno(repositorio, reloj)("Ana", "García", "ANA@mail.com")

    assert paciente == ANA


def test_iniciar_solicitud_rechaza_datos_invalidos(repositorio, reloj):
    with pytest.raises(DatosDePacienteInvalidos):
        IniciarSolicitudDeTurno(repositorio, reloj)("Ana", "García", "")


def test_iniciar_solicitud_rechaza_a_quien_ya_tiene_un_turno_pendiente(repositorio, reloj):
    repositorio.turnos.append(Turno(ANA, MIERCOLES, Franja.TARDE))

    with pytest.raises(PacienteConTurnoPendiente):
        IniciarSolicitudDeTurno(repositorio, reloj)("Ana", "García", "Ana@Mail.com")


# --- Paso 2: horarios disponibles -------------------------------------------------------


def test_consultar_horarios_devuelve_solo_las_franjas_libres(repositorio, reloj):
    repositorio.turnos.append(Turno(LUIS, MIERCOLES, Franja.MANANA))

    assert ConsultarHorariosDisponibles(repositorio, reloj)(MIERCOLES) == [
        Franja.TARDE,
        Franja.NOCHE,
    ]


def test_consultar_horarios_rechaza_fechas_no_reservables(repositorio, reloj):
    with pytest.raises(FechaNoReservable):
        ConsultarHorariosDisponibles(repositorio, reloj)(HOY.date())


def test_la_primera_fecha_consultable_es_manana(repositorio, reloj):
    assert ConsultarHorariosDisponibles(repositorio, reloj).primera_fecha() == date(2026, 12, 15)


# --- Paso 2: reservar -------------------------------------------------------------------


def test_solicitar_turno_lo_registra(repositorio, reloj):
    turno = SolicitarTurno(repositorio, reloj)(ANA, MIERCOLES, Franja.TARDE)

    assert turno == Turno(ANA, MIERCOLES, Franja.TARDE)
    assert repositorio.turnos == [turno]


def test_solicitar_turno_rechaza_un_horario_ocupado(repositorio, reloj):
    repositorio.turnos.append(Turno(LUIS, MIERCOLES, Franja.TARDE))

    with pytest.raises(HorarioNoDisponible):
        SolicitarTurno(repositorio, reloj)(ANA, MIERCOLES, Franja.TARDE)

    assert len(repositorio.turnos) == 1


def test_solicitar_turno_rechaza_a_quien_ya_tiene_un_turno_pendiente(repositorio, reloj):
    repositorio.turnos.append(Turno(ANA, MIERCOLES, Franja.TARDE))

    with pytest.raises(PacienteConTurnoPendiente):
        SolicitarTurno(repositorio, reloj)(ANA, date(2026, 12, 17), Franja.MANANA)


def test_quien_tuvo_un_turno_que_ya_paso_puede_sacar_otro(repositorio, reloj):
    repositorio.turnos.append(Turno(ANA, date(2026, 12, 11), Franja.MANANA))

    SolicitarTurno(repositorio, reloj)(ANA, MIERCOLES, Franja.NOCHE)

    assert len(repositorio.turnos) == 2


@pytest.mark.parametrize("fecha", [date(2026, 12, 14), date(2026, 12, 19)])
def test_solicitar_turno_rechaza_fechas_no_reservables(repositorio, reloj, fecha):
    with pytest.raises(FechaNoReservable):
        SolicitarTurno(repositorio, reloj)(ANA, fecha, Franja.MANANA)

    assert repositorio.turnos == []

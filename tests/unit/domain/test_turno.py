from datetime import date, datetime

import pytest

from turnos.domain.errores import PacienteConTurnoPendiente
from turnos.domain.franja import Franja
from turnos.domain.paciente import Paciente
from turnos.domain.turno import Turno

ANA = Paciente(nombre="Ana", apellido="García", email="ana@mail.com")
TURNO = Turno(paciente=ANA, fecha=date(2026, 12, 16), franja=Franja.TARDE)


def test_la_fecha_y_hora_del_turno_surge_de_su_franja():
    assert TURNO.fecha_hora == datetime(2026, 12, 16, 16, 0)


@pytest.mark.parametrize(
    ("ahora", "pendiente"),
    [
        (datetime(2026, 12, 14, 9, 0), True),
        (datetime(2026, 12, 16, 15, 59), True),
        (datetime(2026, 12, 16, 16, 0), False),
        (datetime(2026, 12, 17, 9, 0), False),
    ],
)
def test_el_turno_esta_pendiente_hasta_su_hora(ahora, pendiente):
    assert TURNO.esta_pendiente(ahora) is pendiente


def test_el_error_de_turno_pendiente_informa_fecha_y_hora():
    error = PacienteConTurnoPendiente(TURNO)

    assert "16/12/2026 a las 16:00" in str(error)

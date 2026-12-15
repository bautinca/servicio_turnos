from datetime import date, time

import pytest

from turnos.domain.agenda import (
    es_dia_de_atencion,
    franjas_libres,
    primera_fecha_reservable,
    validar_fecha_reservable,
)
from turnos.domain.errores import FechaNoReservable
from turnos.domain.franja import Franja

LUNES = date(2026, 12, 14)


def test_las_franjas_tienen_horarios_de_manana_tarde_y_noche():
    assert [(f.hora, f.etiqueta) for f in Franja] == [
        (time(10, 0), "Mañana (10:00)"),
        (time(16, 0), "Tarde (16:00)"),
        (time(20, 0), "Noche (20:00)"),
    ]


@pytest.mark.parametrize(
    ("fecha", "atiende"),
    [
        (date(2026, 12, 14), True),  # lunes
        (date(2026, 12, 18), True),  # viernes
        (date(2026, 12, 19), False),  # sábado
        (date(2026, 12, 20), False),  # domingo
    ],
)
def test_se_atiende_de_lunes_a_viernes(fecha, atiende):
    assert es_dia_de_atencion(fecha) is atiende


def test_la_primera_fecha_reservable_es_manana():
    assert primera_fecha_reservable(LUNES) == date(2026, 12, 15)


@pytest.mark.parametrize("fecha", [date(2026, 12, 15), date(2026, 12, 18), date(2027, 6, 1)])
def test_se_puede_reservar_desde_el_dia_siguiente_sin_limite(fecha):
    validar_fecha_reservable(fecha, hoy=LUNES)


@pytest.mark.parametrize("fecha", [LUNES, date(2026, 12, 11), date(2025, 1, 6)])
def test_no_se_puede_reservar_para_hoy_ni_el_pasado(fecha):
    with pytest.raises(FechaNoReservable, match="al menos un día de anticipación"):
        validar_fecha_reservable(fecha, hoy=LUNES)


@pytest.mark.parametrize("fecha", [date(2026, 12, 19), date(2026, 12, 20)])
def test_no_se_puede_reservar_fines_de_semana(fecha):
    with pytest.raises(FechaNoReservable, match="lunes a viernes"):
        validar_fecha_reservable(fecha, hoy=LUNES)


def test_franjas_libres_excluye_las_ocupadas_y_respeta_el_orden_horario():
    assert franjas_libres([Franja.TARDE]) == [Franja.MANANA, Franja.NOCHE]
    assert franjas_libres([]) == [Franja.MANANA, Franja.TARDE, Franja.NOCHE]
    assert franjas_libres(list(Franja)) == []

"""Pasos de solicitar_turno.feature. Recorren el flujo web completo, como lo haría un paciente."""

import html
import re
from datetime import date, datetime, timedelta

import pytest
from django.urls import reverse
from pytest_bdd import given, parsers, scenarios, then, when

from tests.fakes import RelojFijo
from turnos.adapters.persistence.models import TurnoModel
from turnos.adapters.persistence.repositorio import RepositorioDeTurnosDjango
from turnos.adapters.web import dependencias
from turnos.domain.franja import Franja
from turnos.domain.paciente import Paciente
from turnos.domain.turno import Turno

pytestmark = pytest.mark.django_db

scenarios("solicitar_turno.feature")

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
FRANJAS = {franja.nombre: franja for franja in Franja}


def a_fecha(texto: str) -> date:
    return datetime.strptime(texto, "%d/%m/%Y").date()


def texto_de(respuesta) -> str:
    return html.unescape(respuesta.content.decode())


@pytest.fixture
def contexto():
    return {}


# --- Dado --------------------------------------------------------------------------------


@given(parsers.parse("que hoy es {dia} {fecha} a las {hora}"))
def hoy_es(monkeypatch, contexto, dia, fecha, hora):
    ahora = datetime.combine(a_fecha(fecha), datetime.strptime(hora, "%H:%M").time())
    assert DIAS[ahora.weekday()] == dia, f"el {fecha} no es {dia}"
    monkeypatch.setattr(dependencias, "reloj", RelojFijo(ahora))
    contexto["ahora"] = ahora


@given(
    parsers.parse(
        'que "{nombre}" "{apellido}" con email "{email}" tiene un turno el {fecha} a la {franja}'
    )
)
def tiene_un_turno(contexto, nombre, apellido, email, fecha, franja):
    turno = Turno(Paciente(nombre, apellido, email), a_fecha(fecha), FRANJAS[franja])
    RepositorioDeTurnosDjango().guardar(turno, contexto["ahora"])


@given(
    parsers.parse(
        'que "{nombre}" "{apellido}" con email "{email}" tuvo un turno el {fecha} a la {franja}'
    )
)
def tuvo_un_turno(nombre, apellido, email, fecha, franja):
    turno = Turno(Paciente(nombre, apellido, email), a_fecha(fecha), FRANJAS[franja])
    # Se reservó en su momento, una semana antes del turno.
    RepositorioDeTurnosDjango().guardar(turno, turno.fecha_hora - timedelta(days=7))


# --- Cuando ------------------------------------------------------------------------------


def completar_datos(client, nombre, apellido, email):
    return client.post(
        reverse("web:datos_del_paciente"),
        {"nombre": nombre, "apellido": apellido, "email": email},
    )


@when(
    parsers.parse(
        '"{nombre}" "{apellido}" con email "{email}" '
        "solicita un turno para el {fecha} a la {franja}"
    )
)
def solicita_un_turno(client, contexto, nombre, apellido, email, fecha, franja):
    respuesta = completar_datos(client, nombre, apellido, email)
    if respuesta.status_code == 302:  # paso 1 aceptado: pasa a elegir el horario
        respuesta = client.post(
            reverse("web:elegir_horario"),
            {"fecha": a_fecha(fecha).isoformat(), "franja": FRANJAS[franja].value},
            follow=True,
        )
    contexto["respuesta"] = respuesta


@when(
    parsers.parse('"{nombre}" "{apellido}" con email "{email}" consulta los horarios del {fecha}')
)
def consulta_los_horarios(client, contexto, nombre, apellido, email, fecha):
    assert completar_datos(client, nombre, apellido, email).status_code == 302
    contexto["respuesta"] = client.get(
        reverse("web:elegir_horario"), {"fecha": a_fecha(fecha).isoformat()}
    )


@when("un paciente envía sus datos sin email")
def envia_datos_sin_email(client, contexto):
    contexto["respuesta"] = completar_datos(client, "Ana", "García", "")


# --- Entonces ----------------------------------------------------------------------------


@then(parsers.parse("su turno queda confirmado para el {dia} {fecha} a las {hora}"))
def turno_confirmado(contexto, dia, fecha, hora):
    respuesta = contexto["respuesta"]
    assert respuesta.redirect_chain[-1][0] == reverse("web:confirmacion")
    pagina = texto_de(respuesta)
    assert "Turno confirmado" in pagina
    assert f"{dia} {fecha}" in pagina
    assert hora in pagina


@then(parsers.parse("los horarios disponibles son {franjas}"))
def horarios_disponibles(contexto, franjas):
    esperadas = {FRANJAS[nombre].value for nombre in re.split(r",\s*|\s+y\s+", franjas)}
    ofrecidas = set(re.findall(r'name="franja" value="(\w+)"', texto_de(contexto["respuesta"])))
    assert ofrecidas == esperadas


@then(parsers.parse('se le informa que "{mensaje}"'))
def se_le_informa(contexto, mensaje):
    assert mensaje.lower() in texto_de(contexto["respuesta"]).lower()


@then(parsers.parse('"{email}" no tiene turnos'))
def no_tiene_turnos(email):
    assert not TurnoModel.objects.filter(paciente__email=email).exists()

"""Adaptador web: navegación entre pasos, sesión y formularios (las reglas de negocio se
prueban en los tests unitarios y en los escenarios de aceptación)."""

from datetime import date, datetime

import pytest
from django.urls import reverse

from tests.fakes import RelojFijo
from turnos.adapters.persistence.models import PacienteModel, TurnoModel
from turnos.adapters.web import dependencias

pytestmark = pytest.mark.django_db

DATOS = reverse("web:datos_del_paciente")
HORARIO = reverse("web:elegir_horario")
CONFIRMACION = reverse("web:confirmacion")
MIERCOLES = date(2026, 12, 16)


@pytest.fixture(autouse=True)
def hoy_es_lunes(monkeypatch):
    monkeypatch.setattr(dependencias, "reloj", RelojFijo(datetime(2026, 12, 14, 9, 0)))


@pytest.fixture
def con_datos(client):
    respuesta = client.post(DATOS, {"nombre": "Ana", "apellido": "García", "email": "ana@mail.com"})
    assert respuesta.status_code == 302
    return client


def ocupar(fecha: date, *franjas: str) -> None:
    for indice, franja in enumerate(franjas):
        paciente = PacienteModel.objects.create(
            nombre="Otro", apellido="Paciente", email=f"otro{indice}@mail.com"
        )
        TurnoModel.objects.create(paciente=paciente, fecha=fecha, franja=franja)


# --- Paso 1 ------------------------------------------------------------------------------


def test_paso_1_muestra_el_formulario_de_datos(client):
    contenido = client.get(DATOS).content.decode()

    for campo in ("nombre", "apellido", "email"):
        assert f'name="{campo}"' in contenido
    assert ">Siguiente</button>" in contenido


def test_paso_1_con_datos_validos_guarda_en_sesion_y_pasa_al_paso_2(client):
    respuesta = client.post(
        DATOS, {"nombre": " Ana ", "apellido": "García", "email": "ANA@mail.com"}
    )

    assert respuesta.status_code == 302
    assert respuesta.url == HORARIO
    assert client.session["solicitud_de_turno"] == {
        "nombre": "Ana",
        "apellido": "García",
        "email": "ana@mail.com",
    }


def test_paso_1_con_datos_invalidos_muestra_los_errores_por_campo(client):
    respuesta = client.post(DATOS, {"nombre": "", "apellido": "García", "email": "ana@"})

    contenido = respuesta.content.decode()
    assert respuesta.status_code == 200
    assert "Ingresá un email válido." in contenido
    assert "solicitud_de_turno" not in client.session


def test_volver_al_paso_1_conserva_los_datos_cargados(con_datos):
    contenido = con_datos.get(DATOS).content.decode()

    assert 'value="ana@mail.com"' in contenido


# --- Paso 2 ------------------------------------------------------------------------------


def test_paso_2_sin_completar_el_paso_1_vuelve_al_paso_1(client):
    assert client.get(HORARIO).url == DATOS
    assert client.post(HORARIO, {"fecha": "2026-12-16", "franja": "tarde"}).url == DATOS


def test_paso_2_ofrece_fechas_desde_manana(con_datos):
    contenido = con_datos.get(HORARIO).content.decode()

    assert 'min="2026-12-15"' in contenido
    assert 'name="franja"' not in contenido  # sin día elegido no hay horarios


def test_paso_2_muestra_los_horarios_libres_del_dia_elegido(con_datos):
    ocupar(MIERCOLES, "noche")

    contenido = con_datos.get(HORARIO, {"fecha": "2026-12-16"}).content.decode()

    assert 'value="manana"' in contenido
    assert 'value="tarde"' in contenido
    assert 'value="noche"' not in contenido
    assert 'type="hidden" name="fecha" value="2026-12-16"' in contenido


def test_paso_2_informa_si_el_dia_no_tiene_horarios_libres(con_datos):
    ocupar(MIERCOLES, "manana", "tarde", "noche")

    contenido = con_datos.get(HORARIO, {"fecha": "2026-12-16"}).content.decode()

    assert "No quedan horarios libres ese día" in contenido
    assert "Confirmar turno" not in contenido


def test_paso_2_con_una_fecha_mal_formada_lo_informa(con_datos):
    contenido = con_datos.get(HORARIO, {"fecha": "16/12/2026"}).content.decode()

    assert "Ingresá una fecha válida." in contenido


def test_paso_2_sin_elegir_horario_lo_pide(con_datos):
    respuesta = con_datos.post(HORARIO, {"fecha": "2026-12-16"})

    assert "Elegí un horario." in respuesta.content.decode()
    assert not TurnoModel.objects.exists()


# --- Confirmación -------------------------------------------------------------------------


def test_al_confirmar_redirige_al_resumen_y_limpia_la_solicitud(con_datos):
    respuesta = con_datos.post(HORARIO, {"fecha": "2026-12-16", "franja": "tarde"})

    assert respuesta.url == CONFIRMACION
    assert "solicitud_de_turno" not in con_datos.session

    contenido = con_datos.get(CONFIRMACION).content.decode()
    assert "Ana García" in contenido
    assert "miércoles 16/12/2026" in contenido
    assert "16:00 (tarde)" in contenido


def test_despues_de_confirmar_no_se_puede_reenviar_el_paso_2(con_datos):
    con_datos.post(HORARIO, {"fecha": "2026-12-16", "franja": "tarde"})

    assert con_datos.post(HORARIO, {"fecha": "2026-12-17", "franja": "tarde"}).url == DATOS
    assert TurnoModel.objects.count() == 1


def test_confirmacion_sin_turno_vuelve_al_inicio(client):
    assert client.get(CONFIRMACION).url == reverse("web:home")


@pytest.mark.parametrize("url", [reverse("web:home"), CONFIRMACION])
def test_paginas_de_solo_lectura_no_aceptan_post(client, url):
    assert client.post(url).status_code == 405

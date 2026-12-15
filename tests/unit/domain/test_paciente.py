import pytest

from turnos.domain.errores import DatosDePacienteInvalidos
from turnos.domain.paciente import Paciente


def test_crea_un_paciente_normalizando_espacios_y_email():
    paciente = Paciente.crear(nombre="  Ana  María ", apellido=" García ", email=" Ana@Mail.COM ")

    assert paciente == Paciente(nombre="Ana María", apellido="García", email="ana@mail.com")
    assert paciente.nombre_completo == "Ana María García"


@pytest.mark.parametrize(
    ("nombre", "apellido", "email", "campo"),
    [
        ("", "García", "ana@mail.com", "nombre"),
        ("   ", "García", "ana@mail.com", "nombre"),
        ("Ana", "", "ana@mail.com", "apellido"),
        ("Ana", "García", "", "email"),
        ("Ana", "García", "ana", "email"),
        ("Ana", "García", "ana@mail", "email"),
        ("Ana", "García", "ana @mail.com", "email"),
        ("A" * 101, "García", "ana@mail.com", "nombre"),
        ("Ana", "García", "a" * 250 + "@mail.com", "email"),
    ],
)
def test_rechaza_datos_invalidos_indicando_el_campo(nombre, apellido, email, campo):
    with pytest.raises(DatosDePacienteInvalidos) as error:
        Paciente.crear(nombre=nombre, apellido=apellido, email=email)

    assert list(error.value.errores) == [campo]


def test_informa_todos_los_campos_invalidos_a_la_vez():
    with pytest.raises(DatosDePacienteInvalidos) as error:
        Paciente.crear(nombre="", apellido="", email="no-es-email")

    assert set(error.value.errores) == {"nombre", "apellido", "email"}

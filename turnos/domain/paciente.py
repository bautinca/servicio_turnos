import re
from dataclasses import dataclass

from turnos.domain.errores import DatosDePacienteInvalidos

LONGITUD_MAXIMA_NOMBRE = 100
LONGITUD_MAXIMA_EMAIL = 254
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@dataclass(frozen=True)
class Paciente:
    """Persona que solicita turnos. Se identifica por su email."""

    nombre: str
    apellido: str
    email: str

    @classmethod
    def crear(cls, nombre: str, apellido: str, email: str) -> "Paciente":
        """Normaliza y valida los datos. Lanza DatosDePacienteInvalidos con un error por campo."""
        nombre = _normalizar_texto(nombre)
        apellido = _normalizar_texto(apellido)
        email = email.strip().lower()

        errores = {}
        if error := _validar_texto(nombre, "tu nombre"):
            errores["nombre"] = error
        if error := _validar_texto(apellido, "tu apellido"):
            errores["apellido"] = error
        if not _EMAIL.match(email) or len(email) > LONGITUD_MAXIMA_EMAIL:
            errores["email"] = "Ingresá un email válido."
        if errores:
            raise DatosDePacienteInvalidos(errores)

        return cls(nombre=nombre, apellido=apellido, email=email)

    @property
    def nombre_completo(self) -> str:
        return f"{self.nombre} {self.apellido}"


def _normalizar_texto(valor: str) -> str:
    return " ".join(valor.split())


def _validar_texto(valor: str, descripcion: str) -> str | None:
    if not valor:
        return f"Ingresá {descripcion}."
    if len(valor) > LONGITUD_MAXIMA_NOMBRE:
        return f"{descripcion.capitalize()} no puede superar {LONGITUD_MAXIMA_NOMBRE} caracteres."
    return None

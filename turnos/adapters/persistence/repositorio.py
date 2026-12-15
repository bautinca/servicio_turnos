"""Implementación del puerto RepositorioDeTurnos sobre PostgreSQL (ORM de Django)."""

from datetime import date, datetime

from django.db import IntegrityError, transaction

from turnos.adapters.persistence.models import PacienteModel, TurnoModel
from turnos.domain.errores import HorarioNoDisponible, PacienteConTurnoPendiente
from turnos.domain.franja import Franja
from turnos.domain.paciente import Paciente
from turnos.domain.turno import Turno

RESTRICCION_HORARIO_UNICO = "turno_fecha_franja_unica"


class RepositorioDeTurnosDjango:
    def turno_pendiente_de(self, email: str, ahora: datetime) -> Turno | None:
        candidatos = TurnoModel.objects.select_related("paciente").filter(
            paciente__email=email, fecha__gte=ahora.date()
        )
        return _primer_pendiente(candidatos, ahora)

    def franjas_ocupadas(self, fecha: date) -> set[Franja]:
        valores = TurnoModel.objects.filter(fecha=fecha).values_list("franja", flat=True)
        return {Franja(valor) for valor in valores}

    def guardar(self, turno: Turno, ahora: datetime) -> None:
        try:
            with transaction.atomic():
                paciente = self._registrar_paciente_bloqueado(turno.paciente)
                candidatos = paciente.turnos.select_related("paciente").filter(
                    fecha__gte=ahora.date()
                )
                if pendiente := _primer_pendiente(candidatos, ahora):
                    raise PacienteConTurnoPendiente(pendiente)
                TurnoModel.objects.create(
                    paciente=paciente, fecha=turno.fecha, franja=turno.franja.value
                )
        except IntegrityError as error:
            if _restriccion_violada(error) == RESTRICCION_HORARIO_UNICO:
                raise HorarioNoDisponible() from error
            raise

    def _registrar_paciente_bloqueado(self, paciente: Paciente) -> PacienteModel:
        """Crea o actualiza al paciente y bloquea su fila hasta el fin de la transacción, para
        que dos pedidos simultáneos del mismo paciente no puedan reservar dos turnos."""
        modelo, creado = PacienteModel.objects.select_for_update().get_or_create(
            email=paciente.email,
            defaults={"nombre": paciente.nombre, "apellido": paciente.apellido},
        )
        if not creado and (modelo.nombre, modelo.apellido) != (paciente.nombre, paciente.apellido):
            modelo.nombre, modelo.apellido = paciente.nombre, paciente.apellido
            modelo.save(update_fields=["nombre", "apellido"])
        return modelo


def _a_dominio(modelo: TurnoModel) -> Turno:
    paciente = Paciente(
        nombre=modelo.paciente.nombre,
        apellido=modelo.paciente.apellido,
        email=modelo.paciente.email,
    )
    return Turno(paciente=paciente, fecha=modelo.fecha, franja=Franja(modelo.franja))


def _primer_pendiente(modelos, ahora: datetime) -> Turno | None:
    turnos = (_a_dominio(modelo) for modelo in modelos)
    return next((turno for turno in turnos if turno.esta_pendiente(ahora)), None)


def _restriccion_violada(error: IntegrityError) -> str | None:
    diagnostico = getattr(error.__cause__, "diag", None)
    return getattr(diagnostico, "constraint_name", None)

"""Casos de uso del flujo "Solicitar turno".

Paso 1: IniciarSolicitudDeTurno  -> valida los datos del paciente.
Paso 2: ConsultarHorariosDisponibles -> franjas libres para la fecha elegida.
        SolicitarTurno            -> reserva la franja elegida.
"""

from datetime import date

from turnos.domain.agenda import franjas_libres, primera_fecha_reservable, validar_fecha_reservable
from turnos.domain.errores import HorarioNoDisponible, PacienteConTurnoPendiente
from turnos.domain.franja import Franja
from turnos.domain.paciente import Paciente
from turnos.domain.puertos import Reloj, RepositorioDeTurnos
from turnos.domain.turno import Turno


class IniciarSolicitudDeTurno:
    def __init__(self, repositorio: RepositorioDeTurnos, reloj: Reloj):
        self._repositorio = repositorio
        self._reloj = reloj

    def __call__(self, nombre: str, apellido: str, email: str) -> Paciente:
        """Lanza DatosDePacienteInvalidos o PacienteConTurnoPendiente."""
        paciente = Paciente.crear(nombre=nombre, apellido=apellido, email=email)
        pendiente = self._repositorio.turno_pendiente_de(paciente.email, self._reloj.ahora())
        if pendiente:
            raise PacienteConTurnoPendiente(pendiente)
        return paciente


class ConsultarHorariosDisponibles:
    def __init__(self, repositorio: RepositorioDeTurnos, reloj: Reloj):
        self._repositorio = repositorio
        self._reloj = reloj

    def primera_fecha(self) -> date:
        return primera_fecha_reservable(self._reloj.ahora().date())

    def __call__(self, fecha: date) -> list[Franja]:
        """Lanza FechaNoReservable."""
        validar_fecha_reservable(fecha, self._reloj.ahora().date())
        return franjas_libres(self._repositorio.franjas_ocupadas(fecha))


class SolicitarTurno:
    def __init__(self, repositorio: RepositorioDeTurnos, reloj: Reloj):
        self._repositorio = repositorio
        self._reloj = reloj

    def __call__(self, paciente: Paciente, fecha: date, franja: Franja) -> Turno:
        """Lanza FechaNoReservable, PacienteConTurnoPendiente o HorarioNoDisponible."""
        ahora = self._reloj.ahora()
        validar_fecha_reservable(fecha, ahora.date())

        pendiente = self._repositorio.turno_pendiente_de(paciente.email, ahora)
        if pendiente:
            raise PacienteConTurnoPendiente(pendiente)
        if franja in self._repositorio.franjas_ocupadas(fecha):
            raise HorarioNoDisponible()

        turno = Turno(paciente=paciente, fecha=fecha, franja=franja)
        # El repositorio vuelve a verificar ambas reglas dentro de una transacción: entre la
        # consulta anterior y este punto otro pedido simultáneo pudo haber tomado el horario.
        self._repositorio.guardar(turno, ahora)
        return turno

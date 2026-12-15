import threading
from datetime import date, datetime

import pytest
from django.db import IntegrityError, connection, transaction

from turnos.adapters.persistence.models import PacienteModel, TurnoModel
from turnos.adapters.persistence.repositorio import RepositorioDeTurnosDjango
from turnos.domain.errores import HorarioNoDisponible, PacienteConTurnoPendiente
from turnos.domain.franja import Franja
from turnos.domain.paciente import Paciente
from turnos.domain.turno import Turno

AHORA = datetime(2026, 12, 14, 9, 0)  # lunes
MIERCOLES = date(2026, 12, 16)
ANA = Paciente(nombre="Ana", apellido="García", email="ana@mail.com")
LUIS = Paciente(nombre="Luis", apellido="Pérez", email="luis@mail.com")


@pytest.fixture
def repositorio():
    return RepositorioDeTurnosDjango()


@pytest.mark.django_db
class TestRepositorio:
    def test_guarda_el_turno_y_el_paciente(self, repositorio):
        repositorio.guardar(Turno(ANA, MIERCOLES, Franja.TARDE), AHORA)

        turno = TurnoModel.objects.select_related("paciente").get()
        assert (turno.fecha, turno.franja) == (MIERCOLES, "tarde")
        assert (turno.paciente.nombre, turno.paciente.email) == ("Ana", "ana@mail.com")

    def test_recupera_el_turno_pendiente_como_entidad_del_dominio(self, repositorio):
        repositorio.guardar(Turno(ANA, MIERCOLES, Franja.TARDE), AHORA)

        assert repositorio.turno_pendiente_de("ana@mail.com", AHORA) == Turno(
            ANA, MIERCOLES, Franja.TARDE
        )
        assert repositorio.turno_pendiente_de("luis@mail.com", AHORA) is None

    def test_un_turno_que_ya_paso_no_esta_pendiente(self, repositorio):
        repositorio.guardar(Turno(ANA, MIERCOLES, Franja.TARDE), AHORA)

        assert repositorio.turno_pendiente_de("ana@mail.com", datetime(2026, 12, 16, 16, 0)) is None

    def test_informa_las_franjas_ocupadas_de_una_fecha(self, repositorio):
        repositorio.guardar(Turno(ANA, MIERCOLES, Franja.TARDE), AHORA)
        repositorio.guardar(Turno(LUIS, MIERCOLES, Franja.NOCHE), AHORA)

        assert repositorio.franjas_ocupadas(MIERCOLES) == {Franja.TARDE, Franja.NOCHE}
        assert repositorio.franjas_ocupadas(date(2026, 12, 17)) == set()

    def test_rechaza_un_horario_ya_tomado(self, repositorio):
        repositorio.guardar(Turno(LUIS, MIERCOLES, Franja.TARDE), AHORA)

        with pytest.raises(HorarioNoDisponible):
            repositorio.guardar(Turno(ANA, MIERCOLES, Franja.TARDE), AHORA)

        assert not PacienteModel.objects.filter(email="ana@mail.com").exists()

    def test_rechaza_un_segundo_turno_pendiente_del_mismo_paciente(self, repositorio):
        repositorio.guardar(Turno(ANA, MIERCOLES, Franja.TARDE), AHORA)

        with pytest.raises(PacienteConTurnoPendiente):
            repositorio.guardar(Turno(ANA, date(2026, 12, 17), Franja.MANANA), AHORA)

        assert TurnoModel.objects.count() == 1

    def test_un_paciente_que_vuelve_conserva_su_historial_y_actualiza_sus_datos(self, repositorio):
        repositorio.guardar(Turno(ANA, date(2026, 12, 11), Franja.MANANA), datetime(2026, 12, 1))
        ana_casada = Paciente(nombre="Ana", apellido="García López", email="ana@mail.com")

        repositorio.guardar(Turno(ana_casada, MIERCOLES, Franja.NOCHE), AHORA)

        paciente = PacienteModel.objects.get()
        assert paciente.apellido == "García López"
        assert paciente.turnos.count() == 2


@pytest.mark.django_db
class TestRestriccionesDeLaBaseDeDatos:
    """Las reglas que la base puede garantizar por sí misma, aun sin pasar por el dominio."""

    @pytest.fixture
    def paciente(self):
        return PacienteModel.objects.create(nombre="Ana", apellido="García", email="ana@mail.com")

    def test_un_horario_no_puede_tener_dos_turnos(self, paciente):
        otro = PacienteModel.objects.create(nombre="Luis", apellido="Pérez", email="luis@mail.com")
        TurnoModel.objects.create(paciente=paciente, fecha=MIERCOLES, franja="tarde")

        with pytest.raises(IntegrityError), transaction.atomic():
            TurnoModel.objects.create(paciente=otro, fecha=MIERCOLES, franja="tarde")

    def test_el_email_del_paciente_es_unico(self, paciente):
        with pytest.raises(IntegrityError), transaction.atomic():
            PacienteModel.objects.create(nombre="Otra", apellido="Ana", email="ana@mail.com")

    @pytest.mark.parametrize(
        ("fecha", "franja"),
        [(date(2026, 12, 19), "tarde"), (date(2026, 12, 20), "tarde"), (MIERCOLES, "siesta")],
    )
    def test_solo_admite_dias_habiles_y_franjas_validas(self, paciente, fecha, franja):
        with pytest.raises(IntegrityError), transaction.atomic():
            TurnoModel.objects.create(paciente=paciente, fecha=fecha, franja=franja)


@pytest.mark.django_db(transaction=True)
class TestPedidosSimultaneos:
    """Dos pedidos al mismo tiempo, cada uno en su propia conexión a PostgreSQL."""

    def _en_paralelo(self, *turnos: Turno) -> list[Exception | None]:
        barrera = threading.Barrier(len(turnos))
        resultados: list[Exception | None] = [None] * len(turnos)

        def reservar(indice: int, turno: Turno):
            try:
                barrera.wait()
                RepositorioDeTurnosDjango().guardar(turno, AHORA)
            except Exception as error:  # noqa: BLE001 - se verifica en el test
                resultados[indice] = error
            finally:
                connection.close()

        hilos = [threading.Thread(target=reservar, args=(i, t)) for i, t in enumerate(turnos)]
        for hilo in hilos:
            hilo.start()
        for hilo in hilos:
            hilo.join()
        return resultados

    def test_dos_pacientes_por_el_mismo_horario_solo_uno_lo_obtiene(self):
        resultados = self._en_paralelo(
            Turno(ANA, MIERCOLES, Franja.TARDE), Turno(LUIS, MIERCOLES, Franja.TARDE)
        )

        assert sorted(type(r).__name__ for r in resultados) == ["HorarioNoDisponible", "NoneType"]
        assert TurnoModel.objects.count() == 1

    @pytest.mark.parametrize("paciente_existente", [False, True], ids=["nuevo", "que_vuelve"])
    def test_un_paciente_pidiendo_dos_horarios_a_la_vez_obtiene_uno_solo(self, paciente_existente):
        # Paciente nuevo: lo serializa el índice único del email.
        # Paciente que vuelve (ya existe su fila): lo serializa el bloqueo de fila del repositorio.
        if paciente_existente:
            RepositorioDeTurnosDjango().guardar(
                Turno(ANA, date(2026, 12, 11), Franja.MANANA), datetime(2026, 12, 1)
            )

        resultados = self._en_paralelo(
            Turno(ANA, MIERCOLES, Franja.MANANA), Turno(ANA, MIERCOLES, Franja.NOCHE)
        )

        assert sorted(type(r).__name__ for r in resultados) == [
            "NoneType",
            "PacienteConTurnoPendiente",
        ]
        assert TurnoModel.objects.filter(fecha=MIERCOLES).count() == 1
        assert PacienteModel.objects.count() == 1

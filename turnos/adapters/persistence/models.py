"""Modelos ORM: detalle de infraestructura. No salen de este adaptador; el repositorio los
traduce a las entidades del dominio."""

from django.db import models

from turnos.domain.franja import Franja

FRANJAS = [(franja.value, franja.etiqueta) for franja in Franja]


class PacienteModel(models.Model):
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    email = models.EmailField(max_length=254, unique=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "paciente"
        verbose_name = "paciente"

    def __str__(self) -> str:
        return f"{self.nombre} {self.apellido} <{self.email}>"


class TurnoModel(models.Model):
    # 1 paciente -> N turnos (historial). "Un solo turno pendiente por paciente" depende de la
    # hora actual, por lo que lo garantiza el repositorio dentro de una transacción.
    paciente = models.ForeignKey(PacienteModel, on_delete=models.PROTECT, related_name="turnos")
    fecha = models.DateField()
    franja = models.CharField(max_length=10, choices=FRANJAS)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "turno"
        verbose_name = "turno"
        ordering = ["fecha", "franja"]
        constraints = [
            models.UniqueConstraint(fields=["fecha", "franja"], name="turno_fecha_franja_unica"),
            models.CheckConstraint(
                condition=models.Q(franja__in=[valor for valor, _ in FRANJAS]),
                name="turno_franja_valida",
            ),
            models.CheckConstraint(
                condition=models.Q(fecha__iso_week_day__lte=5),
                name="turno_dia_habil",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.fecha:%d/%m/%Y} {self.get_franja_display()} - {self.paciente}"

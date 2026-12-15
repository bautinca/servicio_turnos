"""Formularios HTML: solo convierten texto del request a tipos de Python.
Las reglas de negocio las valida el dominio."""

from django import forms

from turnos.domain.franja import Franja

_FRANJAS = [(franja.value, franja.etiqueta) for franja in Franja]


class DatosDelPacienteForm(forms.Form):
    # Sin validaciones propias (required=False): las reglas y sus mensajes son del dominio
    # (Paciente.crear), así hay una única fuente de verdad.
    nombre = forms.CharField(label="Nombre", required=False)
    apellido = forms.CharField(label="Apellido", required=False)
    email = forms.CharField(
        label="Email",
        required=False,
        widget=forms.EmailInput(attrs={"autocomplete": "email"}),
    )


class FechaForm(forms.Form):
    fecha = forms.DateField(
        label="Día",
        widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        input_formats=["%Y-%m-%d"],
        error_messages={"required": "Elegí un día.", "invalid": "Ingresá una fecha válida."},
    )


class ReservaForm(forms.Form):
    fecha = forms.DateField(widget=forms.HiddenInput, input_formats=["%Y-%m-%d"])
    franja = forms.ChoiceField(
        label="Horario",
        choices=_FRANJAS,
        widget=forms.RadioSelect,
        error_messages={"required": "Elegí un horario."},
    )

    def ofrecer(self, franjas: list[Franja]) -> None:
        """Limita las opciones a las franjas libres del día."""
        self.fields["franja"].choices = [(f.value, f.etiqueta) for f in franjas]

    def franja_elegida(self) -> Franja:
        return Franja(self.cleaned_data["franja"])

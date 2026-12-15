"""Adaptador de entrada web. Las vistas traducen HTTP <-> casos de uso; no tienen reglas de negocio.

Flujo "Solicitar turno":
  1. datos_del_paciente  (nombre, apellido, email)      -> se guardan en la sesión
  2. elegir_horario       (día -> horarios libres -> confirmar)
  3. confirmacion         (resumen del turno)
"""

from datetime import date

from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET, require_http_methods

from turnos.adapters.web import dependencias
from turnos.adapters.web.forms import DatosDelPacienteForm, FechaForm, ReservaForm
from turnos.domain.errores import (
    DatosDePacienteInvalidos,
    ErrorDeDominio,
    FechaNoReservable,
)
from turnos.domain.franja import Franja
from turnos.domain.paciente import Paciente

SESION_SOLICITUD = "solicitud_de_turno"
SESION_CONFIRMADO = "turno_confirmado"


@require_GET
def home(request: HttpRequest) -> HttpResponse:
    return render(request, "web/home.html", {"franjas": list(Franja)})


@require_http_methods(["GET", "POST"])
def datos_del_paciente(request: HttpRequest) -> HttpResponse:
    if request.method == "GET":
        form = DatosDelPacienteForm(initial=request.session.get(SESION_SOLICITUD))
        return render(request, "web/datos_del_paciente.html", {"form": form})

    form = DatosDelPacienteForm(request.POST)
    if form.is_valid():
        try:
            paciente = dependencias.iniciar_solicitud()(**form.cleaned_data)
        except DatosDePacienteInvalidos as error:
            for campo, mensaje in error.errores.items():
                form.add_error(campo, mensaje)
        except ErrorDeDominio as error:
            form.add_error(None, str(error))
        else:
            request.session[SESION_SOLICITUD] = {
                "nombre": paciente.nombre,
                "apellido": paciente.apellido,
                "email": paciente.email,
            }
            return redirect("web:elegir_horario")
    return render(request, "web/datos_del_paciente.html", {"form": form})


@require_http_methods(["GET", "POST"])
def elegir_horario(request: HttpRequest) -> HttpResponse:
    datos = request.session.get(SESION_SOLICITUD)
    if not datos:
        return redirect("web:datos_del_paciente")
    paciente = Paciente(**datos)

    if request.method == "GET":
        fecha_form = FechaForm(request.GET or None)
        fecha = fecha_form.cleaned_data["fecha"] if fecha_form.is_valid() else None
        return _pantalla_de_horarios(request, paciente, fecha_form, fecha)

    reserva = ReservaForm(request.POST)
    if not reserva.is_valid():
        fecha = reserva.cleaned_data.get("fecha")
        fecha_form = FechaForm(initial={"fecha": fecha})
        return _pantalla_de_horarios(request, paciente, fecha_form, fecha, reserva_invalida=reserva)

    fecha = reserva.cleaned_data["fecha"]
    try:
        turno = dependencias.solicitar_turno()(paciente, fecha, reserva.franja_elegida())
    except ErrorDeDominio as error:
        fecha_form = FechaForm(initial={"fecha": fecha})
        return _pantalla_de_horarios(request, paciente, fecha_form, fecha, error=str(error))

    del request.session[SESION_SOLICITUD]
    request.session[SESION_CONFIRMADO] = {
        "nombre_completo": turno.paciente.nombre_completo,
        "email": turno.paciente.email,
        "fecha": turno.fecha.isoformat(),
        "franja": turno.franja.value,
    }
    return redirect("web:confirmacion")


@require_GET
def confirmacion(request: HttpRequest) -> HttpResponse:
    datos = request.session.get(SESION_CONFIRMADO)
    if not datos:
        return redirect("web:home")
    contexto = {
        "nombre_completo": datos["nombre_completo"],
        "email": datos["email"],
        "fecha": date.fromisoformat(datos["fecha"]),
        "franja": Franja(datos["franja"]),
    }
    return render(request, "web/confirmacion.html", contexto)


def _pantalla_de_horarios(
    request: HttpRequest,
    paciente: Paciente,
    fecha_form: FechaForm,
    fecha: date | None,
    *,
    error: str | None = None,
    reserva_invalida: ReservaForm | None = None,
) -> HttpResponse:
    consultar = dependencias.consultar_horarios()
    reserva = None
    if fecha is not None:
        try:
            franjas = consultar(fecha)
        except FechaNoReservable as rechazo:
            error = str(rechazo)
        else:
            if franjas:
                reserva = reserva_invalida or ReservaForm(initial={"fecha": fecha})
                reserva.ofrecer(franjas)
            elif error is None:
                error = "No quedan horarios libres ese día. Elegí otro."

    contexto = {
        "paciente": paciente,
        "fecha_form": fecha_form,
        "fecha": fecha,
        "fecha_minima": consultar.primera_fecha(),
        "reserva": reserva,
        "error": error,
    }
    return render(request, "web/elegir_horario.html", contexto)

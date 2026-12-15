from django.test import RequestFactory

from turnos.adapters.web.views import home


def test_home_responde_ok_con_boton_solicitar_turno():
    request = RequestFactory().get("/")

    response = home(request)

    assert response.status_code == 200
    assert b"Solicitar turno" in response.content

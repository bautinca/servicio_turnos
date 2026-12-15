from unittest import mock

from django.db import OperationalError
from django.test import RequestFactory

from config import health as health_module


def test_health_responde_503_si_la_base_de_datos_no_responde():
    request = RequestFactory().get("/health/")

    with mock.patch.object(health_module, "connection") as connection:
        connection.cursor.side_effect = OperationalError("sin conexión")
        response = health_module.health(request)

    assert response.status_code == 503

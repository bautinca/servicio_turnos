import json

import pytest


@pytest.mark.django_db
def test_health_responde_ok_con_la_base_de_datos_disponible(client):
    response = client.get("/health/")

    assert response.status_code == 200
    assert json.loads(response.content) == {"status": "ok"}

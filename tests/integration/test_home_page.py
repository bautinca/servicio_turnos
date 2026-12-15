from django.urls import reverse


def test_homepage_se_sirve_en_la_raiz(client):
    response = client.get("/")

    assert response.status_code == 200
    assert reverse("web:home") == "/"
    assert "web/home.html" in [t.name for t in response.templates]


def test_boton_solicitar_turno_no_envia_formulario(client):
    content = client.get("/").content.decode()

    assert '<button type="button" id="solicitar-turno">Solicitar turno</button>' in content
    assert "<form" not in content

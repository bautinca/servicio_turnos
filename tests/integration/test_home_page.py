from django.urls import reverse


def test_homepage_se_sirve_en_la_raiz(client):
    response = client.get("/")

    assert response.status_code == 200
    assert reverse("web:home") == "/"
    assert "web/home.html" in [t.name for t in response.templates]


def test_muestra_los_horarios_de_atencion(client):
    content = client.get("/").content.decode()

    for horario in ("Mañana (10:00)", "Tarde (16:00)", "Noche (20:00)"):
        assert horario in content


def test_el_boton_solicitar_turno_lleva_al_primer_paso(client):
    content = client.get("/").content.decode()

    assert f'<form method="get" action="{reverse("web:datos_del_paciente")}">' in content
    assert '<button type="submit" id="solicitar-turno">Solicitar turno</button>' in content

from pytest_bdd import given, parsers, scenarios, then, when

scenarios("pagina_inicio.feature")


@given("que soy un cliente", target_fixture="cliente")
def cliente(client):
    return client


@when("ingreso a la página de inicio", target_fixture="pagina")
def ingresar_a_pagina_de_inicio(cliente):
    return cliente.get("/")


@then(parsers.parse('veo el botón "{texto}"'))
def veo_el_boton(pagina, texto):
    assert pagina.status_code == 200
    assert f">{texto}</button>" in pagina.content.decode()

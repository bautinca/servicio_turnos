"""Bounded context de Turnos.

Estructura (arquitectura hexagonal / puertos y adaptadores):

    domain/       -> DENTRO del hexágono. Entidades, value objects, reglas de negocio
                     y puertos (interfaces) que el dominio necesita. Python puro.
    application/  -> DENTRO del hexágono. Casos de uso que orquestan el dominio a
                     través de los puertos. Python puro.
    adapters/     -> FUERA del hexágono. Implementaciones concretas de los puertos
                     (PostgreSQL vía ORM de Django, APIs externas) y adaptadores de
                     entrada (vistas web de Django).

Regla de dependencias: adapters -> application -> domain. Nunca al revés.
`tests/unit/test_arquitectura.py` verifica que domain/ y application/ no importen
Django, drivers de base de datos ni adaptadores.
"""

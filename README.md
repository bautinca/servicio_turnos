# Servicio de turnos

Aplicación web de gestión de turnos. Django + PostgreSQL, todo corriendo en Docker.

## Requisitos

Solo Docker (con Docker Compose v2). No se instala nada en la máquina local.

## Puesta en marcha (desarrollo)

```bash
cp .env.example .env   # y completar los valores
make up                # http://localhost:8000
```

Sin `make`: `docker compose up --build`.

### Variables de entorno

- La configuración sensible vive en `.env`, que **no se versiona**. `docker-compose.yml` no tiene
  secretos: si falta una variable obligatoria, Compose se niega a arrancar e indica cuál.
- `.env.example` es solo la plantilla documentada (nada lo lee). Al agregar una variable nueva,
  agregarla también ahí.
- Si cambiás `POSTGRES_PASSWORD` en un `.env` existente, hay que recrear el volumen de la base
  (`docker compose down -v`), porque PostgreSQL solo toma la contraseña al inicializarse.

## Comandos

| Comando | Qué hace |
|---|---|
| `make up` / `make down` | Levanta / baja el ambiente |
| `make test` | Corre todos los tests |
| `make test-unit` | Tests unitarios (sin BD) |
| `make test-integration` | Tests de integración (Django + PostgreSQL) |
| `make test-acceptance` | Escenarios Gherkin de aceptación |
| `make coverage` | Tests con reporte de cobertura |
| `make lint` / `make format` | Ruff (lint y formato) |
| `make manage cmd="makemigrations"` | Cualquier comando de `manage.py` |
| `make shell` | Bash dentro del contenedor |

## Arquitectura hexagonal

```
turnos/
├── domain/          ┐ DENTRO del hexágono: Python puro.
├── application/     ┘ Entidades, reglas de negocio, puertos y casos de uso.
└── adapters/          FUERA del hexágono.
    ├── web/           Entrada: vistas y templates HTML de Django.
    └── persistence/   Salida: repositorios sobre PostgreSQL (ORM de Django).
config/                Proyecto Django (settings, urls, wsgi).
```

- Las dependencias apuntan hacia adentro: `adapters → application → domain`.
- Los puertos (interfaces) se definen dentro del hexágono; los adaptadores los implementan.
- Los modelos ORM viven en `adapters/persistence` y se mapean a entidades del dominio; nunca cruzan al hexágono.
- `tests/unit/test_arquitectura.py` falla si `domain/` o `application/` importan Django, drivers de BD o adaptadores.

## Tests

```
tests/
├── unit/          Rápidos, sin BD ni I/O (dominio, casos de uso, vistas aisladas, reglas de arquitectura).
├── integration/   Adaptadores contra infraestructura real (PostgreSQL, stack HTTP de Django).
└── acceptance/
    ├── features/  Escenarios Gherkin en español, en lenguaje de negocio.
    └── test_*.py  Definición de pasos (pytest-bdd).
```

Cada test se marca automáticamente según su carpeta (`unit`, `integration`, `acceptance`).

## Ramas

| Rama | Uso |
|---|---|
| `main` | Desarrollo. |
| `staging` | Despliegue para validación del PO. |
| `prod` | Despliegue a producción para clientes. |

Flujo: `main → staging → prod` mediante pull requests. El CI (`.github/workflows/ci.yml`) corre lint y
los tres niveles de tests en cada push y PR a cualquiera de las tres ramas, y verifica que la imagen
de producción se construya.

## Despliegue (Render)

La infraestructura está declarada en [`render.yaml`](render.yaml) (Render Blueprint).

| Ambiente | Rama | Recursos |
|---|---|---|
| Staging | `staging` | `turnos-staging-web` (Docker) + `turnos-staging-db` (PostgreSQL 17) |
| Producción | `prod` | Pendiente |

- **Imagen:** el `Dockerfile` tiene tres etapas. `dev` (usada por docker-compose y CI) y `prod`
  (la que construye Render: sin dependencias de desarrollo, estáticos con WhiteNoise, gunicorn).
- **Deploy automático:** al hacer push a `staging`, Render despliega solo si el CI pasó
  (`autoDeployTrigger: checksPass`).
- **Plan gratuito (staging):** el servicio web se apaga tras 15 min sin tráfico (la siguiente visita
  tarda ~1 min) y la base **vence a los 30 días** de creada, sin backups. Solo puede haber una base
  gratuita por workspace.
- **Migraciones:** como el plan gratuito no admite `preDeployCommand`, corren al arrancar el
  contenedor (`RUN_MIGRATIONS_ON_START=1`). Si fallan, el contenedor no arranca, el health check
  falla y sigue activa la versión anterior.
- **Health check:** `GET /health/` responde 200 si la app y la base responden; si no, 503 y Render no
  envía tráfico a esa instancia.
- **Secretos:** `DJANGO_SECRET_KEY` la genera Render; las credenciales de PostgreSQL se inyectan desde
  la base. La base no acepta conexiones desde internet, solo desde la red privada de Render.

# ---------------------------------------------------------------------------
# base: dependencias de runtime, compartidas por desarrollo y producción
# ---------------------------------------------------------------------------
FROM python:3.13-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    # Cachés fuera de /app: en el CI la carpeta montada pertenece a otro usuario y no es escribible
    RUFF_CACHE_DIR=/tmp/.ruff_cache

# Usuario no-root con UID/GID 1000 (el habitual del primer usuario en Linux), para que los
# archivos generados desde el contenedor en el volumen montado queden a nombre del usuario del host.
RUN groupadd --gid 1000 app && useradd --uid 1000 --gid 1000 --create-home app

WORKDIR /app

COPY requirements.txt ./
RUN pip install -r requirements.txt

# ---------------------------------------------------------------------------
# dev: desarrollo local y CI (agrega pytest, ruff, etc.). Lo usa docker-compose.
# ---------------------------------------------------------------------------
FROM base AS dev

COPY requirements-dev.txt ./
RUN pip install -r requirements-dev.txt

COPY --chown=app:app . .

USER app

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]

# ---------------------------------------------------------------------------
# prod: staging y producción (Render). Es la última etapa, por lo que es la que se
# construye por defecto. Sin dependencias de desarrollo y servida con gunicorn.
# ---------------------------------------------------------------------------
FROM base AS prod

COPY --chown=app:app . .

# Los estáticos se generan en la imagen. La SECRET_KEY es solo para poder cargar los
# settings durante el build; en runtime se usa la real del ambiente.
RUN DJANGO_SECRET_KEY=solo-para-build python manage.py collectstatic --noinput

USER app

# Render define PORT (por defecto 10000); en local se usa 8000.
ENV PORT=8000
EXPOSE 8000

# Con RUN_MIGRATIONS_ON_START=1 aplica las migraciones antes de arrancar (para planes sin
# preDeployCommand, como el gratuito de Render). Si la migración falla, el contenedor no arranca.
CMD ["sh", "-c", "if [ \"$RUN_MIGRATIONS_ON_START\" = 1 ]; then python manage.py migrate --noinput || exit 1; fi; exec gunicorn config.wsgi:application --bind 0.0.0.0:${PORT} --workers ${WEB_CONCURRENCY:-2} --access-logfile - --error-logfile -"]

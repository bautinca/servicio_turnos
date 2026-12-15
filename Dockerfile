FROM python:3.13-slim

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

COPY requirements.txt requirements-dev.txt ./
RUN pip install -r requirements-dev.txt

COPY --chown=app:app . .

USER app

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]

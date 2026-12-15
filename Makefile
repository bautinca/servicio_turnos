.PHONY: build up down logs shell manage migrate test test-unit test-integration test-acceptance coverage lint format

DC = docker compose
RUN = $(DC) run --rm web

build:          ## Construye las imágenes
	$(DC) build

up:               ## Levanta el ambiente de desarrollo en http://localhost:8000
	$(DC) up --build

down:             ## Baja los contenedores
	$(DC) down

logs:
	$(DC) logs -f

shell:            ## Shell dentro del contenedor web
	$(RUN) bash

manage:           ## Ej: make manage cmd="makemigrations"
	$(RUN) python manage.py $(cmd)

migrate:
	$(RUN) python manage.py migrate

test:             ## Todos los tests
	$(RUN) pytest

test-unit:
	$(RUN) pytest -m unit

test-integration:
	$(RUN) pytest -m integration

test-acceptance:
	$(RUN) pytest -m acceptance

coverage:
	$(RUN) pytest --cov=turnos --cov=config --cov-report=term-missing

lint:
	$(RUN) ruff check .
	$(RUN) ruff format --check .

format:
	$(RUN) ruff check --fix .
	$(RUN) ruff format .

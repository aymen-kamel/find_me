# Commandes du projet. Sous Windows sans make : .\make.ps1 <cible> (mêmes cibles).
COMPOSE := docker compose -f infra/docker-compose.yml --env-file .env
UV ?= uv
WEB := npm --prefix apps/web

.PHONY: help install models up down logs migrate test test-unit lint e2e bench

help:
	@echo "install   dépendances Python (uv) et web (npm)"
	@echo "models    télécharge et vérifie les modèles IA (MODELS.md)"
	@echo "up        lance postgres, redis, s3, api, worker, web (docker compose)"
	@echo "down      arrête les services"
	@echo "logs      suit les logs des services"
	@echo "migrate   alembic upgrade head (étape 7)"
	@echo "test      pytest (unitaires + intégration) + vitest"
	@echo "test-unit tests sans services Docker"
	@echo "lint      ruff, mypy, eslint, tsc"
	@echo "e2e       playwright (étape 10)"
	@echo "bench     python benchmark/run.py (étape 5)"

.env:
	cp .env.example .env

install:
	$(UV) sync
	$(WEB) ci

models:
	$(UV) run python scripts/download_models.py

up: .env
	$(COMPOSE) up -d --build --wait

down:
	$(COMPOSE) down

logs:
	$(COMPOSE) logs -f

migrate:
	@echo "Pas encore de migrations : Alembic arrive à l'étape 7."

test:
	$(UV) run pytest
	$(WEB) test

test-unit:
	$(UV) run pytest -m "not integration"
	$(WEB) test

lint:
	$(UV) run ruff check .
	$(UV) run ruff format --check .
	$(UV) run mypy
	$(WEB) run lint
	$(WEB) run typecheck

e2e:
	@echo "Pas encore de tests e2e : Playwright arrive à l'étape 10."

bench:
	$(UV) run python benchmark/run.py

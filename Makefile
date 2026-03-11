SHELL := /bin/zsh

COMPOSE := docker compose

.PHONY: demarrer arreter relancer logs tests format reset

demarrer:
	$(COMPOSE) up --build

arreter:
	$(COMPOSE) down

relancer:
	$(COMPOSE) down -v
	$(COMPOSE) up --build

logs:
	$(COMPOSE) logs -f --tail=200

tests:
	python3 -m pytest tests -q

format:
	python3 -m ruff format ingestion api visualisation tests

reset:
	bash scripts/reinitialiser_local.sh

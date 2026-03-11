"""Fonctions d'acces a l'API FastAPI pour la visualisation."""

from __future__ import annotations

import os
from typing import Any

import requests


def _url_base_api() -> str:
    return os.getenv("URL_API", "http://api:8000")


def recuperer_json(chemin: str, parametres: dict[str, Any] | None = None) -> Any:
    reponse = requests.get(f"{_url_base_api()}{chemin}", params=parametres, timeout=20)
    reponse.raise_for_status()
    return reponse.json()


def lire_actifs() -> list[dict[str, Any]]:
    return recuperer_json("/actifs")


def lire_top_performances(limite: int = 6) -> list[dict[str, Any]]:
    return recuperer_json("/top-performances", {"limite": limite})


def lire_volatilite(fenetre_jours: int = 30) -> list[dict[str, Any]]:
    return recuperer_json("/volatilite", {"fenetre_jours": fenetre_jours})


def lire_resume_marche() -> dict[str, Any]:
    return recuperer_json("/resume-marche")

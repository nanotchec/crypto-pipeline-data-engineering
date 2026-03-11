from __future__ import annotations

from fastapi.testclient import TestClient

from api.application import application
from api.base import obtenir_session


def test_sante_retourne_ok() -> None:
    client = TestClient(application)

    reponse = client.get("/sante")

    assert reponse.status_code == 200
    assert reponse.json()["statut"] == "ok"


def test_top_performances_utilise_la_requete(monkeypatch) -> None:
    def faux_executeur(_session, _requete, _parametres=None):
        return [
            {
                "date_reference": "2026-03-11",
                "actif_id": "bitcoin",
                "symbole": "BTC",
                "nom": "Bitcoin",
                "rendement_journalier_pct": 2.5,
                "rang_performance": 1,
                "volatilite_7j_pct": 3.2,
            }
        ]

    application.dependency_overrides[obtenir_session] = lambda: iter([object()])
    monkeypatch.setattr("api.application._executer_requete_lignes", faux_executeur)

    client = TestClient(application)
    reponse = client.get("/top-performances?limite=1")

    assert reponse.status_code == 200
    assert reponse.json()[0]["actif_id"] == "bitcoin"
    application.dependency_overrides.clear()

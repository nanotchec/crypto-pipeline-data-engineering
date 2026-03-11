from __future__ import annotations

from datetime import UTC, datetime

from ingestion.chargeur import ChargeurPostgreSQL
from ingestion.configuration import ParametresApplication
from ingestion.modeles import Actif


class FauxCurseur:
    def __init__(self) -> None:
        self.requetes: list[tuple[str, list[dict] | None]] = []

    def execute(self, requete: str, params=None) -> None:
        self.requetes.append((requete, params))

    def executemany(self, requete: str, params) -> None:
        self.requetes.append((requete, list(params)))

    def fetchone(self):
        return [0]

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class FauxTransaction:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class FauxConnexion:
    def __init__(self) -> None:
        self.curseur = FauxCurseur()

    def cursor(self) -> FauxCurseur:
        return self.curseur

    def transaction(self) -> FauxTransaction:
        return FauxTransaction()

    def close(self) -> None:
        return None


def test_charger_actifs_prepare_un_upsert(monkeypatch) -> None:
    connexion = FauxConnexion()
    monkeypatch.setattr("ingestion.chargeur.psycopg.connect", lambda *_args, **_kwargs: connexion)

    chargeur = ChargeurPostgreSQL(ParametresApplication())
    chargeur.charger_actifs(
        [
            Actif(
                actif_id="bitcoin",
                symbole="BTC",
                nom="Bitcoin",
                categorie="Cryptocurrency",
                rang_market_cap=1,
                offre_circulation=19_000_000,
                date_mise_a_jour=datetime.now(tz=UTC),
            )
        ]
    )

    requete, parametres = connexion.curseur.requetes[0]
    assert "ON CONFLICT (actif_id) DO UPDATE" in requete
    assert parametres[0]["actif_id"] == "bitcoin"


def test_est_historique_vide_interroge_la_table(monkeypatch) -> None:
    connexion = FauxConnexion()
    monkeypatch.setattr("ingestion.chargeur.psycopg.connect", lambda *_args, **_kwargs: connexion)
    chargeur = ChargeurPostgreSQL(ParametresApplication())

    assert chargeur.est_historique_vide() is True
    assert "FROM brut.prix_historique_horaire" in connexion.curseur.requetes[0][0]

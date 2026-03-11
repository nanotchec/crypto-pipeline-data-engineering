from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from ingestion.modeles import Actif, JeuDonneesExtraites, PointHistoriqueHoraire, SnapshotMarche
from ingestion.validateur import ErreurValidationDonnees, ValidateurDonnees


def _jeu_donnees_valide() -> JeuDonneesExtraites:
    maintenant = datetime.now(tz=UTC)
    return JeuDonneesExtraites(
        actifs=[
            Actif(
                actif_id="bitcoin",
                symbole="BTC",
                nom="Bitcoin",
                categorie="Cryptocurrency",
                rang_market_cap=1,
                offre_circulation=19000000,
                date_mise_a_jour=maintenant,
            )
        ],
        snapshots=[
            SnapshotMarche(
                actif_id="bitcoin",
                symbole="BTC",
                prix_usd=50000,
                volume_24h=1000,
                market_cap=2000000,
                variation_24h=1.2,
                horodatage_source=maintenant,
                horodatage_collecte=maintenant,
            )
        ],
        historique_horaire=[
            PointHistoriqueHoraire(
                actif_id="bitcoin",
                prix_usd=50000,
                market_cap=2000000,
                volume_24h=1000,
                horodatage_source=maintenant + timedelta(hours=index),
                date_charge=maintenant,
            )
            for index in range(30)
        ],
    )


def test_valider_rejette_prix_negatif() -> None:
    jeu = _jeu_donnees_valide()
    jeu.snapshots[0].prix_usd = -1

    with pytest.raises(ErreurValidationDonnees):
        ValidateurDonnees().valider_snapshots(jeu.snapshots, minimum=1)


def test_valider_rejette_volume_negatif() -> None:
    jeu = _jeu_donnees_valide()
    jeu.historique_horaire[0].volume_24h = -5

    with pytest.raises(ErreurValidationDonnees):
        ValidateurDonnees().valider_historique_horaire(jeu.historique_horaire, minimum=1)


def test_valider_rejette_nombre_lignes_insuffisant() -> None:
    jeu = _jeu_donnees_valide()

    with pytest.raises(ErreurValidationDonnees):
        ValidateurDonnees().valider_historique_horaire(jeu.historique_horaire[:1], minimum=2)


def test_valider_rejette_doublons_snapshots() -> None:
    jeu = _jeu_donnees_valide()
    jeu.snapshots.append(jeu.snapshots[0].model_copy())

    with pytest.raises(ErreurValidationDonnees):
        ValidateurDonnees().valider_snapshots(jeu.snapshots, minimum=1)

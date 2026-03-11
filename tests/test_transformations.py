from __future__ import annotations

from pathlib import Path


RACINE_DBT = Path(__file__).resolve().parents[1] / "transformations" / "dbt_crypto" / "models" / "marts"


def test_modele_fait_prix_journalier_contient_les_indicateurs_attendus() -> None:
    contenu = (RACINE_DBT / "fait_prix_journalier.sql").read_text()

    assert "rendement_journalier_pct" in contenu
    assert "moyenne_mobile_7j" in contenu
    assert "moyenne_mobile_30j" in contenu
    assert "volatilite_7j" in contenu


def test_modele_top_actifs_expose_le_classement() -> None:
    contenu = (RACINE_DBT / "agg_top_actifs.sql").read_text()

    assert "rang_performance" in contenu
    assert "volatilite_7j_pct" in contenu

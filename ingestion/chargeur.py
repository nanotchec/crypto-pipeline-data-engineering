"""Chargement et verification de la base PostgreSQL."""

from __future__ import annotations

from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from typing import Iterator

import psycopg

from ingestion.configuration import ParametresApplication, obtenir_parametres
from ingestion.modeles import Actif, IndicateurBinance, JeuDonneesExtraites, PointHistoriqueHoraire, SnapshotMarche


class ChargeurPostgreSQL:
    """Encapsule les operations d'ecriture et de verification PostgreSQL."""

    def __init__(self, parametres: ParametresApplication | None = None) -> None:
        self.parametres = parametres or obtenir_parametres()

    @contextmanager
    def connexion(self) -> Iterator[psycopg.Connection]:
        connexion = psycopg.connect(self.parametres.chaine_connexion_psycopg)
        try:
            yield connexion
        finally:
            connexion.close()

    def est_historique_vide(self) -> bool:
        with self.connexion() as connexion, connexion.cursor() as curseur:
            curseur.execute("SELECT COUNT(*) FROM brut.prix_historique_horaire")
            total = curseur.fetchone()[0]
        return total == 0

    def charger_actifs(self, actifs: list[Actif]) -> None:
        requete = """
            INSERT INTO brut.actifs (
                actif_id, symbole, nom, categorie, rang_market_cap, offre_circulation, date_mise_a_jour
            )
            VALUES (%(actif_id)s, %(symbole)s, %(nom)s, %(categorie)s, %(rang_market_cap)s, %(offre_circulation)s, %(date_mise_a_jour)s)
            ON CONFLICT (actif_id) DO UPDATE SET
                symbole = EXCLUDED.symbole,
                nom = EXCLUDED.nom,
                categorie = EXCLUDED.categorie,
                rang_market_cap = EXCLUDED.rang_market_cap,
                offre_circulation = EXCLUDED.offre_circulation,
                date_mise_a_jour = EXCLUDED.date_mise_a_jour
        """
        with self.connexion() as connexion, connexion.transaction(), connexion.cursor() as curseur:
            curseur.executemany(requete, [actif.model_dump() for actif in actifs])

    def charger_snapshots(self, snapshots: list[SnapshotMarche]) -> None:
        requete = """
            INSERT INTO brut.prix_marche_snapshot (
                actif_id, symbole, prix_usd, volume_24h, market_cap, variation_24h,
                horodatage_source, horodatage_collecte, source_api
            )
            VALUES (
                %(actif_id)s, %(symbole)s, %(prix_usd)s, %(volume_24h)s, %(market_cap)s, %(variation_24h)s,
                %(horodatage_source)s, %(horodatage_collecte)s, %(source_api)s
            )
            ON CONFLICT ON CONSTRAINT uq_snapshot DO NOTHING
        """
        with self.connexion() as connexion, connexion.transaction(), connexion.cursor() as curseur:
            curseur.executemany(requete, [snapshot.model_dump() for snapshot in snapshots])

    def charger_historique_horaire(self, historique: list[PointHistoriqueHoraire]) -> None:
        requete = """
            INSERT INTO brut.prix_historique_horaire (
                actif_id, prix_usd, market_cap, volume_24h, horodatage_source, date_charge, source_api
            )
            VALUES (
                %(actif_id)s, %(prix_usd)s, %(market_cap)s, %(volume_24h)s,
                %(horodatage_source)s, %(date_charge)s, %(source_api)s
            )
            ON CONFLICT ON CONSTRAINT uq_horaire DO NOTHING
        """
        with self.connexion() as connexion, connexion.transaction(), connexion.cursor() as curseur:
            curseur.executemany(requete, [ligne.model_dump() for ligne in historique])

    def charger_indicateurs_binance(self, indicateurs: list[IndicateurBinance]) -> None:
        if not indicateurs:
            return
        requete = """
            INSERT INTO brut.indicateurs_binance (
                actif_id, paire, dernier_prix, variation_24h_pct, volume_base, volume_quote,
                plus_haut_24h, plus_bas_24h, horodatage_ouverture, horodatage_fermeture, date_collecte, source_api
            )
            VALUES (
                %(actif_id)s, %(paire)s, %(dernier_prix)s, %(variation_24h_pct)s, %(volume_base)s, %(volume_quote)s,
                %(plus_haut_24h)s, %(plus_bas_24h)s, %(horodatage_ouverture)s, %(horodatage_fermeture)s, %(date_collecte)s, %(source_api)s
            )
        """
        with self.connexion() as connexion, connexion.transaction(), connexion.cursor() as curseur:
            curseur.executemany(requete, [indicateur.model_dump() for indicateur in indicateurs])

    def charger_jeu_donnees(self, jeu: JeuDonneesExtraites) -> None:
        self.charger_actifs(jeu.actifs)
        self.charger_snapshots(jeu.snapshots)
        self.charger_historique_horaire(jeu.historique_horaire)
        self.charger_indicateurs_binance(jeu.indicateurs_binance)

    def verifier_fraicheur_analytique(self, tolerance_heures: int = 6) -> bool:
        requete = """
            SELECT MAX(horodatage_reference)
            FROM analytics.fait_prix_horaire
        """
        with self.connexion() as connexion, connexion.cursor() as curseur:
            curseur.execute(requete)
            resultat = curseur.fetchone()
        horodatage_max = resultat[0] if resultat else None
        if horodatage_max is None:
            return False
        return horodatage_max >= datetime.now(tz=UTC) - timedelta(hours=tolerance_heures)

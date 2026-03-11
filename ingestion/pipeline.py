"""Orchestration locale du pipeline en dehors d'Airflow."""

from __future__ import annotations

import argparse
import logging

from ingestion.chargeur import ChargeurPostgreSQL
from ingestion.client_api import ClientBinance, ClientCoinGecko
from ingestion.configuration import ParametresApplication, obtenir_parametres
from ingestion.extracteur import (
    extraire_historique_horaire,
    extraire_indicateurs_binance,
    extraire_metadonnees_actifs,
    extraire_snapshot_marche,
)
from ingestion.journalisation import configurer_journalisation
from ingestion.modeles import JeuDonneesExtraites
from ingestion.validateur import ValidateurDonnees


def verifier_sources(parametres: ParametresApplication | None = None) -> dict[str, bool]:
    """Teste la disponibilite des deux sources externes."""

    parametres = parametres or obtenir_parametres()
    coin_gecko = ClientCoinGecko(parametres)
    binance = ClientBinance(parametres)
    return {
        "coingecko": coin_gecko.verifier_disponibilite(),
        "binance": binance.verifier_disponibilite(),
    }


def extraire_donnees(parametres: ParametresApplication | None = None) -> JeuDonneesExtraites:
    """Extrait l'ensemble des donnees d'une execution."""

    parametres = parametres or obtenir_parametres()
    chargeur = ChargeurPostgreSQL(parametres)
    mode_execution = "initialisation" if chargeur.est_historique_vide() else "horaire"
    fenetre = parametres.fenetre_backfill_jours if mode_execution == "initialisation" else 2

    actifs = extraire_metadonnees_actifs(parametres=parametres)
    snapshots = extraire_snapshot_marche(parametres=parametres)
    historique = extraire_historique_horaire(jours=fenetre, parametres=parametres)
    indicateurs = extraire_indicateurs_binance(parametres=parametres)

    return JeuDonneesExtraites(
        actifs=actifs,
        snapshots=snapshots,
        historique_horaire=historique,
        indicateurs_binance=indicateurs,
        mode_execution=mode_execution,
    )


def valider_donnees(jeu: JeuDonneesExtraites, parametres: ParametresApplication | None = None) -> None:
    """Applique les regles de qualite avant chargement."""

    parametres = parametres or obtenir_parametres()
    minimum_historique = max(24 * len(parametres.actifs_suivis), len(parametres.actifs_suivis) * 6)
    ValidateurDonnees().valider_jeu_donnees(
        jeu=jeu,
        minimum_snapshots=len(parametres.actifs_suivis),
        minimum_historique=minimum_historique,
    )


def charger_zone_brute(jeu: JeuDonneesExtraites, parametres: ParametresApplication | None = None) -> None:
    """Charge l'ensemble des donnees valides dans PostgreSQL."""

    chargeur = ChargeurPostgreSQL(parametres or obtenir_parametres())
    chargeur.charger_jeu_donnees(jeu)


def executer_pipeline() -> JeuDonneesExtraites:
    """Enchaine verification, extraction, validation et chargement."""

    configurer_journalisation()
    logger = logging.getLogger(__name__)

    etat_sources = verifier_sources()
    if not all(etat_sources.values()):
        raise RuntimeError(f"Sources indisponibles: {etat_sources}")

    jeu = extraire_donnees()
    logger.info("Extraction terminee avec %s snapshots et %s points horaires.", len(jeu.snapshots), len(jeu.historique_horaire))
    valider_donnees(jeu)
    charger_zone_brute(jeu)
    logger.info("Chargement PostgreSQL termine en mode %s.", jeu.mode_execution)
    return jeu


def main() -> None:
    parser = argparse.ArgumentParser(description="Execute le pipeline d'ingestion crypto.")
    parser.add_argument("--verifier-sources", action="store_true", help="Verifie seulement les APIs externes.")
    arguments = parser.parse_args()

    configurer_journalisation()
    if arguments.verifier_sources:
        print(verifier_sources())
        return
    executer_pipeline()


if __name__ == "__main__":
    main()

"""Regles de qualite appliquees avant le chargement en base."""

from __future__ import annotations

from collections import Counter
from datetime import timedelta

from ingestion.modeles import Actif, IndicateurBinance, JeuDonneesExtraites, PointHistoriqueHoraire, SnapshotMarche


class ErreurValidationDonnees(ValueError):
    """Erreur levee lorsqu'un controle qualite echoue."""


class ValidateurDonnees:
    """Ensemble de controles simples mais explicites pour le pipeline."""

    def valider_actifs(self, actifs: list[Actif]) -> None:
        if not actifs:
            raise ErreurValidationDonnees("Aucun actif n'a ete extrait.")
        identifiants = [actif.actif_id for actif in actifs]
        doublons = [cle for cle, compte in Counter(identifiants).items() if compte > 1]
        if doublons:
            raise ErreurValidationDonnees(f"Doublons detectes pour les actifs: {doublons}")
        for actif in actifs:
            if not actif.symbole or not actif.nom:
                raise ErreurValidationDonnees("Un actif obligatoire est incomplet.")

    def valider_snapshots(self, snapshots: list[SnapshotMarche], minimum: int) -> None:
        if len(snapshots) < minimum:
            raise ErreurValidationDonnees(
                f"Nombre de snapshots insuffisant: {len(snapshots)} < {minimum}"
            )
        cles = [(s.actif_id, s.horodatage_source, s.horodatage_collecte) for s in snapshots]
        doublons = [cle for cle, compte in Counter(cles).items() if compte > 1]
        if doublons:
            raise ErreurValidationDonnees(f"Doublons detectes dans les snapshots: {doublons[:3]}")
        for snapshot in snapshots:
            if snapshot.prix_usd <= 0:
                raise ErreurValidationDonnees("Un prix snapshot doit etre strictement positif.")
            if snapshot.volume_24h < 0:
                raise ErreurValidationDonnees("Le volume snapshot ne peut pas etre negatif.")
            if snapshot.horodatage_source > snapshot.horodatage_collecte + timedelta(minutes=5):
                raise ErreurValidationDonnees("Le horodatage source snapshot est incoherent.")

    def valider_historique_horaire(self, historique: list[PointHistoriqueHoraire], minimum: int) -> None:
        if len(historique) < minimum:
            raise ErreurValidationDonnees(
                f"Historique horaire insuffisant: {len(historique)} < {minimum}"
            )
        cles = [(ligne.actif_id, ligne.horodatage_source) for ligne in historique]
        doublons = [cle for cle, compte in Counter(cles).items() if compte > 1]
        if doublons:
            raise ErreurValidationDonnees(f"Doublons detectes dans l'historique: {doublons[:3]}")
        for ligne in historique:
            if ligne.prix_usd <= 0:
                raise ErreurValidationDonnees("Un prix historique doit etre strictement positif.")
            if ligne.volume_24h is not None and ligne.volume_24h < 0:
                raise ErreurValidationDonnees("Un volume historique ne peut pas etre negatif.")
            if ligne.horodatage_source > ligne.date_charge + timedelta(hours=1):
                raise ErreurValidationDonnees("Un horodatage historique est incoherent.")

    def valider_indicateurs_binance(self, indicateurs: list[IndicateurBinance]) -> None:
        for indicateur in indicateurs:
            if indicateur.dernier_prix <= 0:
                raise ErreurValidationDonnees("Un dernier prix Binance doit etre strictement positif.")
            if indicateur.volume_base < 0 or indicateur.volume_quote < 0:
                raise ErreurValidationDonnees("Les volumes Binance ne peuvent pas etre negatifs.")
            if indicateur.horodatage_ouverture >= indicateur.horodatage_fermeture:
                raise ErreurValidationDonnees("Les timestamps Binance sont incoherents.")

    def valider_jeu_donnees(self, jeu: JeuDonneesExtraites, minimum_snapshots: int, minimum_historique: int) -> None:
        self.valider_actifs(jeu.actifs)
        self.valider_snapshots(jeu.snapshots, minimum_snapshots)
        self.valider_historique_horaire(jeu.historique_horaire, minimum_historique)
        self.valider_indicateurs_binance(jeu.indicateurs_binance)

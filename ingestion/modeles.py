"""Modeles de donnees utilises entre extraction, validation et chargement."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class Actif(BaseModel):
    actif_id: str
    symbole: str
    nom: str
    categorie: str | None = None
    rang_market_cap: int | None = None
    offre_circulation: float | None = None
    date_mise_a_jour: datetime


class SnapshotMarche(BaseModel):
    actif_id: str
    symbole: str
    prix_usd: float
    volume_24h: float
    market_cap: float | None = None
    variation_24h: float | None = None
    horodatage_source: datetime
    horodatage_collecte: datetime
    source_api: str = "coingecko"


class PointHistoriqueHoraire(BaseModel):
    actif_id: str
    prix_usd: float
    market_cap: float | None = None
    volume_24h: float | None = None
    horodatage_source: datetime
    date_charge: datetime
    source_api: str = "coingecko"


class IndicateurBinance(BaseModel):
    actif_id: str
    paire: str
    dernier_prix: float
    variation_24h_pct: float | None = None
    volume_base: float
    volume_quote: float
    plus_haut_24h: float | None = None
    plus_bas_24h: float | None = None
    horodatage_ouverture: datetime
    horodatage_fermeture: datetime
    date_collecte: datetime
    source_api: str = "binance"


class JeuDonneesExtraites(BaseModel):
    actifs: list[Actif] = Field(default_factory=list)
    snapshots: list[SnapshotMarche] = Field(default_factory=list)
    historique_horaire: list[PointHistoriqueHoraire] = Field(default_factory=list)
    indicateurs_binance: list[IndicateurBinance] = Field(default_factory=list)
    mode_execution: str = "horaire"

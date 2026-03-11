"""Schemas de reponse de l'API."""

from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel


class ReponseSante(BaseModel):
    statut: str
    horodatage: datetime


class ReponseActif(BaseModel):
    actif_id: str
    symbole: str
    nom: str
    categorie: str | None = None
    rang_market_cap: int | None = None
    paire_binance: str | None = None


class ReponsePerformance(BaseModel):
    date_reference: date
    actif_id: str
    symbole: str
    nom: str
    rendement_journalier_pct: float | None = None
    rang_performance: int
    volatilite_7j_pct: float | None = None


class ReponseVolatilite(BaseModel):
    actif_id: str
    symbole: str
    nom: str
    date_reference: date
    volatilite_7j_pct: float | None = None


class ReponseResumeMarche(BaseModel):
    date_reference: date
    nombre_actifs: int
    performance_moyenne_pct: float | None = None
    actif_le_plus_performant: str | None = None
    volatilite_moyenne_pct: float | None = None

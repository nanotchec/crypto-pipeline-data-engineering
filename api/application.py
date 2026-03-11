"""Application FastAPI de consultation de la couche analytique."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Annotated, Any

from fastapi import Depends, FastAPI, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from api.base import obtenir_session
from api.schemas import (
    ReponseActif,
    ReponsePerformance,
    ReponseResumeMarche,
    ReponseSante,
    ReponseVolatilite,
)

application = FastAPI(
    title="API analytique crypto",
    description="Expose les principaux jeux de donnees analytiques du pipeline crypto.",
    version="1.0.0",
)


def _executer_requete_lignes(session: Session, requete: str, parametres: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    resultat = session.execute(text(requete), parametres or {})
    return [dict(ligne) for ligne in resultat.mappings().all()]


@application.get("/sante", response_model=ReponseSante)
def lire_sante() -> ReponseSante:
    return ReponseSante(statut="ok", horodatage=datetime.now(tz=UTC))


@application.get("/actifs", response_model=list[ReponseActif])
def lister_actifs(session: Annotated[Session, Depends(obtenir_session)]) -> list[ReponseActif]:
    lignes = _executer_requete_lignes(
        session,
        """
        SELECT actif_id, symbole, nom, categorie, rang_market_cap, paire_binance
        FROM analytics.dim_actif
        ORDER BY rang_market_cap NULLS LAST, nom
        """,
    )
    return [ReponseActif(**ligne) for ligne in lignes]


@application.get("/top-performances", response_model=list[ReponsePerformance])
def lire_top_performances(
    session: Annotated[Session, Depends(obtenir_session)],
    limite: int = Query(default=10, ge=1, le=20),
) -> list[ReponsePerformance]:
    lignes = _executer_requete_lignes(
        session,
        """
        SELECT date_reference, actif_id, symbole, nom, rendement_journalier_pct, rang_performance, volatilite_7j_pct
        FROM analytics.agg_top_actifs
        ORDER BY rang_performance
        LIMIT :limite
        """,
        {"limite": limite},
    )
    return [ReponsePerformance(**ligne) for ligne in lignes]


@application.get("/volatilite", response_model=list[ReponseVolatilite])
def lire_volatilite(
    session: Annotated[Session, Depends(obtenir_session)],
    fenetre_jours: int = Query(default=30, ge=7, le=90),
) -> list[ReponseVolatilite]:
    lignes = _executer_requete_lignes(
        session,
        """
        WITH selection AS (
            SELECT
                actif_id,
                symbole,
                nom,
                horodatage_reference::date AS date_reference,
                volatilite_7j
            FROM analytics.fait_prix_journalier
            WHERE horodatage_reference::date >= CURRENT_DATE - (:fenetre_jours || ' days')::interval
        ),
        recent AS (
            SELECT *,
                   row_number() OVER (PARTITION BY actif_id ORDER BY date_reference DESC) AS rang_recent
            FROM selection
        )
        SELECT actif_id, symbole, nom, date_reference, volatilite_7j AS volatilite_7j_pct
        FROM recent
        WHERE rang_recent = 1
        ORDER BY volatilite_7j_pct DESC NULLS LAST
        """,
        {"fenetre_jours": fenetre_jours},
    )
    return [ReponseVolatilite(**ligne) for ligne in lignes]


@application.get("/resume-marche", response_model=ReponseResumeMarche)
def lire_resume_marche(session: Annotated[Session, Depends(obtenir_session)]) -> ReponseResumeMarche:
    ligne = _executer_requete_lignes(
        session,
        """
        WITH jour_courant AS (
            SELECT *
            FROM analytics.agg_top_actifs
        ),
        volatilite AS (
            SELECT avg(volatilite_7j_pct) AS volatilite_moyenne_pct
            FROM analytics.agg_volatilite
        )
        SELECT
            max(date_reference) AS date_reference,
            count(*) AS nombre_actifs,
            avg(rendement_journalier_pct) AS performance_moyenne_pct,
            (array_agg(nom ORDER BY rang_performance))[1] AS actif_le_plus_performant,
            (SELECT volatilite_moyenne_pct FROM volatilite) AS volatilite_moyenne_pct
        FROM jour_courant
        """,
    )[0]
    return ReponseResumeMarche(**ligne)

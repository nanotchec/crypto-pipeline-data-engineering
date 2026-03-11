"""Acces lecture seule a PostgreSQL pour l'API."""

from __future__ import annotations

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from api.configuration import obtenir_parametres

PARAMETRES = obtenir_parametres()
MOTEUR = create_engine(PARAMETRES.url_sqlalchemy, future=True, pool_pre_ping=True)
FABRIQUE_SESSION = sessionmaker(bind=MOTEUR, autoflush=False, autocommit=False, future=True)


def obtenir_session() -> Generator[Session, None, None]:
    session = FABRIQUE_SESSION()
    try:
        yield session
    finally:
        session.close()

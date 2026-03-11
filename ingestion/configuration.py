"""Chargement centralise de la configuration applicative."""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class ParametresApplication(BaseSettings):
    """Parametres partages entre l'ingestion, l'API et l'orchestration."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    postgres_hote: str = Field(default="postgres", alias="POSTGRES_HOTE")
    postgres_port: int = Field(default=5432, alias="POSTGRES_PORT")
    postgres_base_analytique: str = Field(default="crypto_analytique", alias="POSTGRES_BASE_ANALYTIQUE")
    postgres_base_airflow: str = Field(default="airflow_metadonnees", alias="POSTGRES_BASE_AIRFLOW")
    postgres_utilisateur: str = Field(default="crypto_admin", alias="POSTGRES_UTILISATEUR")
    postgres_motdepasse: str = Field(default="crypto_admin", alias="POSTGRES_MOTDEPASSE")
    actifs_suivis_brut: str = Field(
        default="bitcoin,ethereum,solana,binancecoin,cardano,chainlink",
        alias="ACTIFS_SUIVIS",
    )
    fenetre_backfill_jours: int = Field(default=90, alias="FENETRE_BACKFILL_JOURS")
    api_port: int = Field(default=8000, alias="API_PORT")
    streamlit_port: int = Field(default=8501, alias="STREAMLIT_PORT")

    coingecko_url_base: str = "https://api.coingecko.com/api/v3"
    binance_url_base: str = "https://api.binance.com/api/v3"
    delai_requete_secondes: int = 30
    tentatives_api: int = 3

    @property
    def actifs_suivis(self) -> list[str]:
        return [actif.strip() for actif in self.actifs_suivis_brut.split(",") if actif.strip()]

    @property
    def chaine_connexion_psycopg(self) -> str:
        return (
            f"host={self.postgres_hote} "
            f"port={self.postgres_port} "
            f"dbname={self.postgres_base_analytique} "
            f"user={self.postgres_utilisateur} "
            f"password={self.postgres_motdepasse}"
        )

    @property
    def url_sqlalchemy(self) -> str:
        return (
            "postgresql+psycopg://"
            f"{self.postgres_utilisateur}:{self.postgres_motdepasse}"
            f"@{self.postgres_hote}:{self.postgres_port}/{self.postgres_base_analytique}"
        )

    @property
    def correspondance_paires_binance(self) -> dict[str, str]:
        return {
            "bitcoin": "BTCUSDT",
            "ethereum": "ETHUSDT",
            "solana": "SOLUSDT",
            "binancecoin": "BNBUSDT",
            "cardano": "ADAUSDT",
            "chainlink": "LINKUSDT",
        }


@lru_cache(maxsize=1)
def obtenir_parametres() -> ParametresApplication:
    """Retourne une instance memoisee des parametres."""

    return ParametresApplication()

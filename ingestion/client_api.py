"""Clients HTTP vers les APIs publiques externes."""

from __future__ import annotations

import logging
import json
import time
from typing import Any

import requests

from ingestion.configuration import ParametresApplication, obtenir_parametres


class ErreurAPI(RuntimeError):
    """Erreur fonctionnelle levee lors d'un appel API invalide."""


class ClientHTTPBase:
    """Socle minimal pour centraliser timeouts, retry et logs."""

    def __init__(self, url_base: str, parametres: ParametresApplication | None = None) -> None:
        self.parametres = parametres or obtenir_parametres()
        self.url_base = url_base.rstrip("/")
        self.session = requests.Session()
        self.logger = logging.getLogger(self.__class__.__name__)

    def _requete(self, methode: str, chemin: str, **kwargs: Any) -> Any:
        url = f"{self.url_base}/{chemin.lstrip('/')}"
        derniere_erreur: Exception | None = None

        for tentative in range(1, self.parametres.tentatives_api + 1):
            try:
                reponse = self.session.request(
                    methode,
                    url,
                    timeout=self.parametres.delai_requete_secondes,
                    **kwargs,
                )
                reponse.raise_for_status()
                return reponse.json()
            except requests.RequestException as erreur:
                derniere_erreur = erreur
                self.logger.warning(
                    "Echec API %s %s (tentative %s/%s): %s",
                    methode,
                    url,
                    tentative,
                    self.parametres.tentatives_api,
                    erreur,
                )
                if tentative < self.parametres.tentatives_api:
                    time.sleep(tentative)

        raise ErreurAPI(f"Echec appel API sur {url}: {derniere_erreur}") from derniere_erreur

    def verifier_disponibilite(self) -> bool:
        raise NotImplementedError


class ClientCoinGecko(ClientHTTPBase):
    """Client dedie aux endpoints CoinGecko utilises dans le projet."""

    def __init__(self, parametres: ParametresApplication | None = None) -> None:
        super().__init__((parametres or obtenir_parametres()).coingecko_url_base, parametres)

    def verifier_disponibilite(self) -> bool:
        donnees = self._requete("GET", "ping")
        return bool(donnees.get("gecko_says"))

    def recuperer_marche_actifs(self, actifs: list[str]) -> list[dict[str, Any]]:
        return self._requete(
            "GET",
            "coins/markets",
            params={
                "vs_currency": "usd",
                "ids": ",".join(actifs),
                "price_change_percentage": "24h",
                "order": "market_cap_desc",
                "per_page": len(actifs),
                "page": 1,
            },
        )

    def recuperer_details_actif(self, actif_id: str) -> dict[str, Any]:
        return self._requete(
            "GET",
            f"coins/{actif_id}",
            params={
                "localization": "false",
                "tickers": "false",
                "market_data": "false",
                "community_data": "false",
                "developer_data": "false",
                "sparkline": "false",
            },
        )

    def recuperer_historique_marche(self, actif_id: str, jours: int) -> dict[str, Any]:
        return self._requete(
            "GET",
            f"coins/{actif_id}/market_chart",
            params={"vs_currency": "usd", "days": jours},
        )


class ClientBinance(ClientHTTPBase):
    """Client dedie aux endpoints Binance utilises dans le projet."""

    def __init__(self, parametres: ParametresApplication | None = None) -> None:
        super().__init__((parametres or obtenir_parametres()).binance_url_base, parametres)

    def verifier_disponibilite(self) -> bool:
        donnees = self._requete("GET", "ping")
        return donnees == {}

    def recuperer_tickers_24h(self, paires: list[str]) -> list[dict[str, Any]]:
        return self._requete(
            "GET",
            "ticker/24hr",
            params={"symbols": json.dumps(paires, separators=(",", ":"))},
        )

    def recuperer_klines_horaires(
        self,
        paire: str,
        debut_ms: int,
        fin_ms: int,
        limite: int = 1000,
    ) -> list[list[Any]]:
        resultats: list[list[Any]] = []
        curseur = debut_ms

        while curseur < fin_ms:
            lot = self._requete(
                "GET",
                "klines",
                params={
                    "symbol": paire,
                    "interval": "1h",
                    "startTime": curseur,
                    "endTime": fin_ms,
                    "limit": limite,
                },
            )
            if not lot:
                break
            resultats.extend(lot)
            curseur = int(lot[-1][0]) + 3_600_000
            if len(lot) < limite:
                break
        return resultats

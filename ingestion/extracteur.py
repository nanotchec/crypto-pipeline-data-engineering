"""Fonctions d'extraction et de normalisation des donnees externes."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import UTC, datetime, timedelta

from ingestion.client_api import ClientBinance, ClientCoinGecko, ErreurAPI
from ingestion.configuration import ParametresApplication, obtenir_parametres
from ingestion.modeles import Actif, IndicateurBinance, PointHistoriqueHoraire, SnapshotMarche

_CATEGORIES_PAR_DEFAUT = {
    "bitcoin": "Layer 1",
    "ethereum": "Layer 1",
    "solana": "Layer 1",
    "binancecoin": "Exchange",
    "cardano": "Layer 1",
    "chainlink": "Oracle",
}


def _convertir_datetime_millis(valeur: int | float) -> datetime:
    return datetime.fromtimestamp(float(valeur) / 1000, tz=UTC)


def extraire_metadonnees_actifs(
    client_coingecko: ClientCoinGecko | None = None,
    parametres: ParametresApplication | None = None,
) -> list[Actif]:
    """Recupere les metadonnees des actifs suivis."""

    parametres = parametres or obtenir_parametres()
    client_coingecko = client_coingecko or ClientCoinGecko(parametres)
    marches = client_coingecko.recuperer_marche_actifs(parametres.actifs_suivis)

    actifs: list[Actif] = []
    for marche in marches:
        actifs.append(
            Actif(
                actif_id=marche["id"],
                symbole=str(marche["symbol"]).upper(),
                nom=marche["name"],
                categorie=_CATEGORIES_PAR_DEFAUT.get(marche["id"]),
                rang_market_cap=marche.get("market_cap_rank"),
                offre_circulation=marche.get("circulating_supply"),
                date_mise_a_jour=datetime.now(tz=UTC),
            )
        )
    return actifs


def extraire_snapshot_marche(
    client_coingecko: ClientCoinGecko | None = None,
    parametres: ParametresApplication | None = None,
) -> list[SnapshotMarche]:
    """Construit un snapshot de marche a partir de CoinGecko."""

    parametres = parametres or obtenir_parametres()
    client_coingecko = client_coingecko or ClientCoinGecko(parametres)
    marches = client_coingecko.recuperer_marche_actifs(parametres.actifs_suivis)
    horodatage_collecte = datetime.now(tz=UTC)

    snapshots: list[SnapshotMarche] = []
    for marche in marches:
        snapshots.append(
            SnapshotMarche(
                actif_id=marche["id"],
                symbole=str(marche["symbol"]).upper(),
                prix_usd=marche["current_price"],
                volume_24h=marche.get("total_volume") or 0.0,
                market_cap=marche.get("market_cap"),
                variation_24h=marche.get("price_change_percentage_24h_in_currency")
                or marche.get("price_change_percentage_24h"),
                horodatage_source=datetime.fromisoformat(marche["last_updated"].replace("Z", "+00:00")),
                horodatage_collecte=horodatage_collecte,
            )
        )
    return snapshots


def _fusionner_series_horaires(
    actif_id: str,
    prix: Iterable[list[float]],
    market_caps: Iterable[list[float]],
    volumes: Iterable[list[float]],
) -> list[PointHistoriqueHoraire]:
    market_caps_par_ts = {int(ligne[0]): ligne[1] for ligne in market_caps}
    volumes_par_ts = {int(ligne[0]): ligne[1] for ligne in volumes}
    date_charge = datetime.now(tz=UTC)

    points: list[PointHistoriqueHoraire] = []
    for horodatage, prix_usd in prix:
        ts = int(horodatage)
        points.append(
            PointHistoriqueHoraire(
                actif_id=actif_id,
                prix_usd=prix_usd,
                market_cap=market_caps_par_ts.get(ts),
                volume_24h=volumes_par_ts.get(ts),
                horodatage_source=_convertir_datetime_millis(ts),
                date_charge=date_charge,
            )
        )
    return points


def _convertir_klines_binance_en_historique(
    actif_id: str,
    klines: Iterable[list[float | str]],
) -> list[PointHistoriqueHoraire]:
    date_charge = datetime.now(tz=UTC)
    historique: list[PointHistoriqueHoraire] = []
    for ligne in klines:
        historique.append(
            PointHistoriqueHoraire(
                actif_id=actif_id,
                prix_usd=float(ligne[4]),
                market_cap=None,
                volume_24h=float(ligne[7]),
                horodatage_source=_convertir_datetime_millis(int(ligne[0])),
                date_charge=date_charge,
                source_api="binance",
            )
        )
    return historique


def extraire_historique_horaire(
    jours: int,
    client_coingecko: ClientCoinGecko | None = None,
    client_binance: ClientBinance | None = None,
    parametres: ParametresApplication | None = None,
) -> list[PointHistoriqueHoraire]:
    """Recupere l'historique horaire sur une fenetre donnee."""

    parametres = parametres or obtenir_parametres()
    client_coingecko = client_coingecko or ClientCoinGecko(parametres)
    client_binance = client_binance or ClientBinance(parametres)

    historique: list[PointHistoriqueHoraire] = []
    fin = datetime.now(tz=UTC)
    debut = fin - timedelta(days=jours)
    for actif_id in parametres.actifs_suivis:
        try:
            donnees = client_coingecko.recuperer_historique_marche(actif_id, jours)
            historique.extend(
                _fusionner_series_horaires(
                    actif_id,
                    donnees.get("prices", []),
                    donnees.get("market_caps", []),
                    donnees.get("total_volumes", []),
                )
            )
        except ErreurAPI:
            paire = parametres.correspondance_paires_binance.get(actif_id)
            if not paire:
                raise
            klines = client_binance.recuperer_klines_horaires(
                paire=paire,
                debut_ms=int(debut.timestamp() * 1000),
                fin_ms=int(fin.timestamp() * 1000),
            )
            historique.extend(_convertir_klines_binance_en_historique(actif_id, klines))
    return historique


def extraire_indicateurs_binance(
    client_binance: ClientBinance | None = None,
    parametres: ParametresApplication | None = None,
) -> list[IndicateurBinance]:
    """Recupere les indicateurs 24h Binance quand une paire existe."""

    parametres = parametres or obtenir_parametres()
    client_binance = client_binance or ClientBinance(parametres)

    correspondance = {
        actif_id: paire
        for actif_id, paire in parametres.correspondance_paires_binance.items()
        if actif_id in parametres.actifs_suivis
    }
    donnees = client_binance.recuperer_tickers_24h(list(correspondance.values()))
    collecte = datetime.now(tz=UTC)

    actifs_par_paire = {paire: actif_id for actif_id, paire in correspondance.items()}
    indicateurs: list[IndicateurBinance] = []
    for ligne in donnees:
        paire = ligne["symbol"]
        actif_id = actifs_par_paire.get(paire)
        if not actif_id:
            continue
        indicateurs.append(
            IndicateurBinance(
                actif_id=actif_id,
                paire=paire,
                dernier_prix=float(ligne["lastPrice"]),
                variation_24h_pct=float(ligne["priceChangePercent"]),
                volume_base=float(ligne["volume"]),
                volume_quote=float(ligne["quoteVolume"]),
                plus_haut_24h=float(ligne["highPrice"]),
                plus_bas_24h=float(ligne["lowPrice"]),
                horodatage_ouverture=_convertir_datetime_millis(int(ligne["openTime"])),
                horodatage_fermeture=_convertir_datetime_millis(int(ligne["closeTime"])),
                date_collecte=collecte,
            )
        )
    return indicateurs

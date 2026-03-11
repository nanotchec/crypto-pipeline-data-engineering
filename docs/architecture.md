# Architecture technique

La plateforme suit une architecture en couches :

1. `ingestion/` collecte les données CoinGecko et Binance.
2. `brut` dans PostgreSQL historise les données sans logique analytique métier.
3. `transformations/dbt_crypto/` nettoie, standardise et agrège.
4. `analytics` expose une couche mart prête pour l’analyse.
5. `api/` et `visualisation/` consomment la couche analytique.

## Principes de conception

- Une source de vérité principale : CoinGecko pour les prix USD et l’historique.
- Une source secondaire : Binance pour enrichir la lecture marché.
- Une orchestration explicite : Airflow déclenche ingestion, chargement, transformations et contrôles.
- Une exposition légère : FastAPI pour les requêtes structurées, Streamlit pour la démonstration visuelle.

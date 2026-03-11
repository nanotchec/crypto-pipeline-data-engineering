# Crypto Pipeline Data Engineering

Pipeline de données crypto conçu comme un mini produit data engineering prêt pour GitHub.  
Le projet collecte des données de marché publiques, les historise dans PostgreSQL, les transforme avec dbt, les orchestre avec Airflow et les expose via API et dashboard.  
L’objectif est de montrer un niveau sérieux, lisible et démontrable pour un dossier de master Data Engineering / MIAGE.

## Pitch

Cette plateforme suit plusieurs actifs crypto, historise leurs prix et volumes, calcule des indicateurs analytiques et fournit une couche de consultation prête pour des tableaux de bord.

Le dépôt met en avant :
- une vraie séparation `raw -> staging -> marts`,
- une orchestration industrielle locale,
- une exposition propre des données transformées.

## Architecture

```mermaid
flowchart LR
    A["CoinGecko API"] --> B["Module Python d'ingestion"]
    A2["Binance API"] --> B
    B --> C["PostgreSQL - schéma brut"]
    C --> D["dbt staging"]
    D --> E["dbt marts analytiques"]
    E --> F["FastAPI"]
    E --> G["Streamlit"]
    H["Airflow DAG"] --> B
    H --> D
    H --> E
```

## Stack technique

- Python 3.12
- PostgreSQL 16
- Apache Airflow 2.10
- dbt Core + dbt-postgres
- FastAPI
- Streamlit
- Docker Compose
- pytest

## Fonctionnalités

- Ingestion multi-source :
  CoinGecko pour le socle analytique USD, Binance pour enrichir la lecture marché 24h.
- Historisation :
  snapshots de marché et historique horaire sur 90 jours au premier chargement.
- Contrôles qualité :
  prix positifs, volumes non négatifs, non-nullité, détection de doublons, fraîcheur des données.
- Modélisation analytique :
  dimensions, faits horaires, faits journaliers, agrégats de performance et de volatilité.
- Exposition :
  API de consultation et dashboard léger.

## Structure du dépôt

```text
crypto_pipeline_data_engineering/
├── ingestion/                   # Extraction, validation, chargement
├── orchestration/dags/          # DAG Airflow
├── entrepot/                    # SQL d'initialisation PostgreSQL
├── transformations/dbt_crypto/  # Modèles dbt et tests
├── api/                         # API FastAPI
├── visualisation/               # Dashboard Streamlit
├── scripts/                     # Scripts d'exploitation locale
├── tests/                       # Tests unitaires minimaux
└── docs/                        # Documentation d'architecture et schéma de données
```

## Données collectées

Actifs suivis par défaut :
- Bitcoin
- Ethereum
- Solana
- BNB
- Cardano
- Chainlink

Données récupérées :
- prix USD,
- volume 24h,
- market cap,
- variation 24h,
- métadonnées d’actifs,
- historique horaire,
- indicateurs 24h Binance.

Indicateurs calculés :
- rendement journalier,
- rendement horaire,
- moyenne mobile 7 jours,
- moyenne mobile 30 jours,
- volatilité glissante 7 jours,
- ratio volume / market cap,
- top actifs du jour.

## Installation

```bash
cp .env.example .env
docker compose up --build
```

Interfaces disponibles :
- Airflow : [http://localhost:8080](http://localhost:8080)
- API Swagger : [http://localhost:8000/docs](http://localhost:8000/docs)
- Streamlit : [http://localhost:8501](http://localhost:8501)

Identifiants Airflow par défaut :
- utilisateur : `admin`
- mot de passe : `admin`

## Guide de lancement

### Initialiser uniquement Airflow

```bash
bash scripts/initialiser_projet.sh
```

### Déclencher le pipeline

```bash
bash scripts/lancer_pipeline.sh
```

### Réinitialiser l’environnement local

```bash
bash scripts/reinitialiser_local.sh
```

## Couches de données

### Zone brute

- `brut.actifs`
- `brut.prix_marche_snapshot`
- `brut.prix_historique_horaire`
- `brut.indicateurs_binance`

### Zone analytique

- `analytics.dim_actif`
- `analytics.fait_prix_horaire`
- `analytics.fait_prix_journalier`
- `analytics.agg_performance_journaliere`
- `analytics.agg_volatilite`
- `analytics.agg_top_actifs`

## Exemples de requêtes SQL

```sql
SELECT *
FROM analytics.agg_top_actifs
ORDER BY date_reference DESC, rang_performance ASC
LIMIT 10;
```

```sql
SELECT actif_id, horodatage_reference, rendement_journalier_pct, moyenne_mobile_7j
FROM analytics.fait_prix_journalier
WHERE actif_id = 'bitcoin'
ORDER BY horodatage_reference DESC
LIMIT 30;
```

```sql
SELECT actif_id, volatilite_7j_pct
FROM analytics.agg_volatilite
ORDER BY volatilite_7j_pct DESC;
```

## API disponible

- `GET /sante`
- `GET /actifs`
- `GET /top-performances?limite=10`
- `GET /volatilite?fenetre_jours=30`
- `GET /resume-marche`

## Dashboard Streamlit

Le dashboard met en avant :
- des KPI marché,
- le classement journalier des actifs,
- un tableau de volatilité,
- le référentiel des actifs suivis.

Captures incluses dans le dépôt :
- `docs/captures/airflow_dag.png`
- `docs/captures/api_swagger.png`
- `docs/captures/streamlit_dashboard.png`

![Airflow DAG](docs/captures/airflow_dag.png)
![API Swagger](docs/captures/api_swagger.png)
![Dashboard Streamlit](docs/captures/streamlit_dashboard.png)

## Pipeline en production locale

Le DAG `pipeline_analytique_crypto` exécute :
1. la vérification des APIs externes,
2. l’extraction des données,
3. la validation qualité,
4. le chargement en zone brute,
5. `dbt seed`,
6. `dbt run`,
7. `dbt test`,
8. le contrôle de fraîcheur analytique.

## Cas d’usage analytiques

- Identifier le top des actifs sur la dernière journée.
- Comparer la volatilité récente entre actifs.
- Suivre l’évolution du ratio volume / market cap.
- Disposer d’une base réutilisable pour un dashboard ou un service métier.

## Difficultés techniques rencontrées

- Gérer une vraie séparation entre collecte brute et couche analytique.
- Construire une ingestion multi-source sans rendre le projet fragile.
- Rendre l’historisation exploitable à la fois pour des analyses horaires et journalières.
- Garder une architecture démonstrative mais réaliste pour une exécution locale.

## Améliorations futures

- ajout d’une couche d’alerting sur variation ou volatilité anormale,
- export CSV automatisé des agrégats,
- snapshots visuels générés automatiquement pour la documentation,
- observabilité plus poussée sur les temps d’exécution et la fraîcheur.

## Compétences démontrées

- conception modulaire Python,
- ingestion API robuste,
- gestion d’erreurs et journalisation,
- validation et qualité des données,
- chargement transactionnel PostgreSQL,
- orchestration Airflow,
- transformations analytiques dbt,
- exposition API,
- démonstration frontend légère,
- conteneurisation et reproductibilité.

## Pourquoi ce projet est pertinent pour un master Data Engineering / MIAGE

Ce projet montre plus qu’une simple analyse exploratoire :
- il structure un pipeline complet,
- il modélise proprement une donnée historisée,
- il sépare ingestion, transformation, exposition et documentation,
- il produit un dépôt GitHub immédiatement lisible par un jury ou un recruteur junior data.

Il constitue donc une pièce de portfolio crédible pour démontrer une compréhension concrète des briques d’un système data moderne.

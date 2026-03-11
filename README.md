# Crypto Pipeline Data Engineering

Projet de data engineering autour des marchés crypto.  
Il collecte des données publiques, les stocke dans PostgreSQL, les transforme avec dbt, les orchestre avec Airflow et les expose via une API et un dashboard.  
L’idée est simple : montrer un pipeline complet, propre et vraiment exécutable.

## Pitch

La plateforme suit plusieurs actifs crypto, historise leurs prix et leurs volumes, calcule quelques indicateurs utiles et publie une couche analytique exploitable telle quelle.

Le dépôt repose sur trois idées claires :
- une séparation nette `raw -> staging -> marts`,
- un pipeline local qu’on peut lancer sans bricolage,
- une sortie exploitable, côté API comme côté visualisation.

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
  CoinGecko sert de source principale en USD, Binance complète la lecture du marché sur les dernières 24 heures.
- Historisation :
  snapshots de marché et historique horaire sur 90 jours au premier chargement.
- Contrôles qualité :
  prix positifs, volumes non négatifs, champs obligatoires, doublons et fraîcheur des données.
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

Le dashboard affiche :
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

Le DAG `pipeline_analytique_crypto` suit cette séquence :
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

- Tenir une séparation claire entre collecte brute et couche analytique.
- Gérer une ingestion multi-source sans rendre le pipeline instable.
- Construire une historisation utile à la fois pour l’horaire et le journalier.
- Garder un projet assez ambitieux pour être intéressant, sans tomber dans une stack trop lourde pour du local.

## Améliorations futures

- ajouter une couche d’alerte sur les variations ou les pics de volatilité,
- automatiser l’export CSV de certains agrégats,
- générer les captures de documentation automatiquement,
- aller plus loin sur l’observabilité et le suivi de fraîcheur.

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

## Pourquoi ce projet est pertinent pour un master

Ce projet sort du cadre classique du notebook ou du script isolé. Il montre une vraie logique de pipeline, avec une ingestion automatisée, une base historisée, une couche de transformation lisible et des sorties directement consultables.

Pour un dossier de master, il permet surtout de montrer que tu sais construire un projet de bout en bout, faire des choix techniques cohérents et livrer quelque chose de propre.

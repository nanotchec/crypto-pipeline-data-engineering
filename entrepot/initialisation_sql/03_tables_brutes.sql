\connect crypto_analytique

CREATE TABLE IF NOT EXISTS brut.actifs (
    actif_id TEXT PRIMARY KEY,
    symbole TEXT NOT NULL,
    nom TEXT NOT NULL,
    categorie TEXT,
    rang_market_cap INTEGER,
    offre_circulation NUMERIC(30, 10),
    date_mise_a_jour TIMESTAMPTZ NOT NULL
);

CREATE TABLE IF NOT EXISTS brut.prix_marche_snapshot (
    id BIGSERIAL PRIMARY KEY,
    actif_id TEXT NOT NULL REFERENCES brut.actifs(actif_id),
    symbole TEXT NOT NULL,
    prix_usd NUMERIC(20, 8) NOT NULL CHECK (prix_usd > 0),
    volume_24h NUMERIC(24, 8) NOT NULL CHECK (volume_24h >= 0),
    market_cap NUMERIC(24, 2),
    variation_24h NUMERIC(12, 6),
    horodatage_source TIMESTAMPTZ NOT NULL,
    horodatage_collecte TIMESTAMPTZ NOT NULL,
    source_api TEXT NOT NULL,
    CONSTRAINT uq_snapshot UNIQUE (actif_id, horodatage_source, source_api, horodatage_collecte)
);

CREATE TABLE IF NOT EXISTS brut.prix_historique_horaire (
    id BIGSERIAL PRIMARY KEY,
    actif_id TEXT NOT NULL REFERENCES brut.actifs(actif_id),
    prix_usd NUMERIC(20, 8) NOT NULL CHECK (prix_usd > 0),
    market_cap NUMERIC(24, 2),
    volume_24h NUMERIC(24, 8),
    horodatage_source TIMESTAMPTZ NOT NULL,
    date_charge TIMESTAMPTZ NOT NULL,
    source_api TEXT NOT NULL,
    CONSTRAINT uq_horaire UNIQUE (actif_id, horodatage_source, source_api)
);

CREATE TABLE IF NOT EXISTS brut.indicateurs_binance (
    id BIGSERIAL PRIMARY KEY,
    actif_id TEXT NOT NULL REFERENCES brut.actifs(actif_id),
    paire TEXT NOT NULL,
    dernier_prix NUMERIC(20, 8) NOT NULL CHECK (dernier_prix > 0),
    variation_24h_pct NUMERIC(12, 6),
    volume_base NUMERIC(24, 8) NOT NULL CHECK (volume_base >= 0),
    volume_quote NUMERIC(24, 8) NOT NULL CHECK (volume_quote >= 0),
    plus_haut_24h NUMERIC(20, 8),
    plus_bas_24h NUMERIC(20, 8),
    horodatage_ouverture TIMESTAMPTZ NOT NULL,
    horodatage_fermeture TIMESTAMPTZ NOT NULL,
    date_collecte TIMESTAMPTZ NOT NULL,
    source_api TEXT NOT NULL
);

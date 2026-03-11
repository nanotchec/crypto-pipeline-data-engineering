\connect crypto_analytique

CREATE INDEX IF NOT EXISTS idx_actifs_symbole ON brut.actifs(symbole);
CREATE INDEX IF NOT EXISTS idx_snapshot_actif_horodatage ON brut.prix_marche_snapshot(actif_id, horodatage_source DESC);
CREATE INDEX IF NOT EXISTS idx_snapshot_source ON brut.prix_marche_snapshot(source_api);
CREATE INDEX IF NOT EXISTS idx_horaire_actif_horodatage ON brut.prix_historique_horaire(actif_id, horodatage_source DESC);
CREATE INDEX IF NOT EXISTS idx_horaire_source ON brut.prix_historique_horaire(source_api);
CREATE INDEX IF NOT EXISTS idx_binance_actif_collecte ON brut.indicateurs_binance(actif_id, date_collecte DESC);
CREATE INDEX IF NOT EXISTS idx_binance_source ON brut.indicateurs_binance(source_api);

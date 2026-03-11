# Schéma de données

## Zone brute

### `brut.actifs`
- Métadonnées de référence des cryptomonnaies suivies.

### `brut.prix_marche_snapshot`
- Snapshots de marché courants à chaque exécution.

### `brut.prix_historique_horaire`
- Série temporelle horaire historisée sur 90 jours.

### `brut.indicateurs_binance`
- Indicateurs de marché 24h issus de Binance.

## Zone analytique

### `analytics.dim_actif`
- Dimension de référence des actifs.

### `analytics.fait_prix_horaire`
- Série horaire enrichie.

### `analytics.fait_prix_journalier`
- Série journalière avec rendement et moyennes mobiles.

### `analytics.agg_performance_journaliere`
- Classement quotidien des performances.

### `analytics.agg_volatilite`
- Volatilité glissante 7 jours.

### `analytics.agg_top_actifs`
- Vue de consommation simple pour la consultation.

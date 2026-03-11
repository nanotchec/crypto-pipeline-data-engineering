SELECT *
FROM analytics.agg_top_actifs
ORDER BY date_reference DESC, rang_performance ASC
LIMIT 20;

SELECT actif_id, horodatage_reference, rendement_journalier_pct, moyenne_mobile_7j
FROM analytics.fait_prix_journalier
WHERE actif_id = 'bitcoin'
ORDER BY horodatage_reference DESC
LIMIT 30;

SELECT actif_id, volatilite_7j_pct
FROM analytics.agg_volatilite
ORDER BY volatilite_7j_pct DESC;

{{ config(materialized='table') }}

with journalier as (
    select
        actif_id,
        symbole,
        nom,
        date_trunc('day', horodatage_reference) as horodatage_reference,
        avg(prix_usd) as prix_moyen_usd,
        max(prix_usd) as prix_max_usd,
        min(prix_usd) as prix_min_usd,
        avg(volume_24h) as volume_moyen_24h,
        avg(market_cap) as market_cap_moyen,
        avg(ratio_volume_market_cap) as ratio_volume_market_cap
    from {{ ref('fait_prix_horaire') }}
    group by 1, 2, 3, 4
),
avec_indicateurs as (
    select
        *,
        lag(prix_moyen_usd) over (partition by actif_id order by horodatage_reference) as prix_moyen_jour_precedent,
        avg(prix_moyen_usd) over (
            partition by actif_id
            order by horodatage_reference
            rows between 6 preceding and current row
        ) as moyenne_mobile_7j,
        avg(prix_moyen_usd) over (
            partition by actif_id
            order by horodatage_reference
            rows between 29 preceding and current row
        ) as moyenne_mobile_30j,
        stddev_pop(prix_moyen_usd) over (
            partition by actif_id
            order by horodatage_reference
            rows between 6 preceding and current row
        ) as ecart_type_7j
    from journalier
)
select
    md5(actif_id || '-' || horodatage_reference::text) as cle_jour,
    actif_id,
    symbole,
    nom,
    horodatage_reference,
    prix_moyen_usd,
    prix_max_usd,
    prix_min_usd,
    volume_moyen_24h,
    market_cap_moyen,
    ratio_volume_market_cap,
    case
        when prix_moyen_jour_precedent is null or prix_moyen_jour_precedent = 0 then null
        else ((prix_moyen_usd - prix_moyen_jour_precedent) / prix_moyen_jour_precedent) * 100
    end as rendement_journalier_pct,
    moyenne_mobile_7j,
    moyenne_mobile_30j,
    case
        when moyenne_mobile_7j is null or moyenne_mobile_7j = 0 then null
        else (ecart_type_7j / moyenne_mobile_7j) * 100
    end as volatilite_7j
from avec_indicateurs

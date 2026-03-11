{{ config(materialized='incremental', unique_key='cle_horaire') }}

select
    md5(actif_id || '-' || horodatage_reference::text) as cle_horaire,
    actif_id,
    symbole,
    nom,
    horodatage_reference,
    prix_usd,
    market_cap,
    volume_24h,
    rendement_horaire_pct,
    variation_binance_24h_pct,
    volume_quote_binance,
    ratio_volume_market_cap
from {{ ref('int_prix_horaire_enrichi') }}
{% if is_incremental() %}
where horodatage_reference > (select coalesce(max(horodatage_reference), '1970-01-01') from {{ this }})
{% endif %}

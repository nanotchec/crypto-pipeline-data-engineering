with source_snapshot as (
    select
        id,
        actif_id,
        upper(symbole) as symbole,
        cast(prix_usd as numeric(20, 8)) as prix_usd,
        cast(volume_24h as numeric(24, 8)) as volume_24h,
        cast(market_cap as numeric(24, 2)) as market_cap,
        cast(variation_24h as numeric(12, 6)) as variation_24h,
        horodatage_source,
        horodatage_collecte,
        source_api,
        row_number() over (
            partition by actif_id, horodatage_source, source_api
            order by horodatage_collecte desc
        ) as rang_dedoublonnage
    from {{ source('brut', 'prix_marche_snapshot') }}
)
select
    id,
    actif_id,
    symbole,
    prix_usd,
    volume_24h,
    market_cap,
    variation_24h,
    horodatage_source,
    horodatage_collecte,
    source_api
from source_snapshot
where rang_dedoublonnage = 1

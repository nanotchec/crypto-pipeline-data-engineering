with source_horaire as (
    select
        id,
        actif_id,
        cast(prix_usd as numeric(20, 8)) as prix_usd,
        cast(market_cap as numeric(24, 2)) as market_cap,
        cast(volume_24h as numeric(24, 8)) as volume_24h,
        horodatage_source,
        date_charge,
        source_api,
        row_number() over (
            partition by actif_id, horodatage_source, source_api
            order by date_charge desc
        ) as rang_dedoublonnage
    from {{ source('brut', 'prix_historique_horaire') }}
)
select
    md5(actif_id || '-' || horodatage_source::text) as cle_horaire,
    actif_id,
    prix_usd,
    market_cap,
    volume_24h,
    horodatage_source,
    date_charge,
    source_api
from source_horaire
where rang_dedoublonnage = 1

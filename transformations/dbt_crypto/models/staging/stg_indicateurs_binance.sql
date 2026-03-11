with source_binance as (
    select
        id,
        actif_id,
        paire,
        cast(dernier_prix as numeric(20, 8)) as dernier_prix,
        cast(variation_24h_pct as numeric(12, 6)) as variation_24h_pct,
        cast(volume_base as numeric(24, 8)) as volume_base,
        cast(volume_quote as numeric(24, 8)) as volume_quote,
        cast(plus_haut_24h as numeric(20, 8)) as plus_haut_24h,
        cast(plus_bas_24h as numeric(20, 8)) as plus_bas_24h,
        horodatage_ouverture,
        horodatage_fermeture,
        date_collecte,
        source_api,
        row_number() over (partition by actif_id order by date_collecte desc) as rang_actuel
    from {{ source('brut', 'indicateurs_binance') }}
)
select *
from source_binance
where rang_actuel = 1

with base as (
    select
        h.actif_id,
        a.symbole,
        a.nom,
        h.horodatage_source as horodatage_reference,
        h.prix_usd,
        h.market_cap,
        h.volume_24h,
        lag(h.prix_usd) over (partition by h.actif_id order by h.horodatage_source) as prix_precedent,
        b.variation_24h_pct as variation_binance_24h_pct,
        b.volume_quote as volume_quote_binance,
        case
            when h.market_cap is null or h.market_cap = 0 then null
            else h.volume_24h / h.market_cap
        end as ratio_volume_market_cap
    from {{ ref('stg_prix_horaire') }} h
    inner join {{ ref('stg_actifs') }} a using (actif_id)
    left join {{ ref('stg_indicateurs_binance') }} b using (actif_id)
)
select
    actif_id,
    symbole,
    nom,
    horodatage_reference,
    prix_usd,
    market_cap,
    volume_24h,
    prix_precedent,
    case
        when prix_precedent is null or prix_precedent = 0 then null
        else ((prix_usd - prix_precedent) / prix_precedent) * 100
    end as rendement_horaire_pct,
    variation_binance_24h_pct,
    volume_quote_binance,
    ratio_volume_market_cap
from base

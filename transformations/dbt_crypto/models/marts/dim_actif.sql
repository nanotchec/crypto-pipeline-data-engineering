{{ config(materialized='table') }}

select
    a.actif_id,
    a.symbole,
    a.nom,
    a.categorie,
    a.rang_market_cap,
    a.offre_circulation,
    r.paire_binance,
    a.date_mise_a_jour
from {{ ref('stg_actifs') }} a
left join {{ ref('actifs_reference') }} r using (actif_id)

{{ config(materialized='table') }}

with date_max as (
    select max(date_reference) as date_reference
    from {{ ref('agg_performance_journaliere') }}
)
select
    p.date_reference,
    p.actif_id,
    p.symbole,
    p.nom,
    p.rendement_journalier_pct,
    p.rang_performance,
    v.volatilite_7j_pct
from {{ ref('agg_performance_journaliere') }} p
inner join date_max d on p.date_reference = d.date_reference
left join {{ ref('agg_volatilite') }} v using (actif_id, symbole, nom)
order by p.rang_performance

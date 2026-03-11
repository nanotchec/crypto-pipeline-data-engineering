{{ config(materialized='table') }}

with performances as (
    select
        actif_id,
        symbole,
        nom,
        horodatage_reference::date as date_reference,
        rendement_journalier_pct,
        rank() over (
            partition by horodatage_reference::date
            order by rendement_journalier_pct desc nulls last
        ) as rang_performance
    from {{ ref('fait_prix_journalier') }}
)
select *
from performances

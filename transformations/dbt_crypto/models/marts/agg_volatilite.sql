{{ config(materialized='table') }}

with base as (
    select
        actif_id,
        symbole,
        nom,
        horodatage_reference::date as date_reference,
        volatilite_7j
    from {{ ref('fait_prix_journalier') }}
),
derniere_valeur as (
    select
        *,
        row_number() over (partition by actif_id order by date_reference desc) as rang_recent
    from base
)
select
    actif_id,
    symbole,
    nom,
    date_reference,
    volatilite_7j as volatilite_7j_pct
from derniere_valeur
where rang_recent = 1

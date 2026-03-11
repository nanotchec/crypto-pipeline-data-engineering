select
    actif_id,
    upper(symbole) as symbole,
    nom,
    categorie,
    rang_market_cap,
    offre_circulation,
    date_mise_a_jour
from {{ source('brut', 'actifs') }}

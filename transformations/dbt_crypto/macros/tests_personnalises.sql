{% test strictement_positif(model, column_name) %}
select *
from {{ model }}
where {{ column_name }} <= 0
{% endtest %}

{% test fraicheur_recente(model, column_name, heures_max=6) %}
select 1 as anomalie
where (
    select max({{ column_name }})
    from {{ model }}
) < now() - interval '{{ heures_max }} hour'
{% endtest %}

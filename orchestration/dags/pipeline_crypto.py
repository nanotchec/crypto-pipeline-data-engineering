"""DAG Airflow pour le pipeline analytique crypto."""

from __future__ import annotations

import json
from datetime import timedelta

from airflow.decorators import dag, task
from airflow.providers.docker.operators.docker import DockerOperator
from airflow.utils.dates import days_ago

from ingestion.chargeur import ChargeurPostgreSQL
from ingestion.configuration import obtenir_parametres
from ingestion.modeles import JeuDonneesExtraites
from ingestion.pipeline import charger_zone_brute, extraire_donnees, valider_donnees, verifier_sources

PARAMETRES = obtenir_parametres()
REPERTOIRE_DBT = "/opt/airflow/transformations/dbt_crypto"
IMAGE_DBT = "crypto_pipeline_data_engineering-dbt:latest"
RESEAU_DOCKER = "crypto_pipeline_data_engineering_default"


@dag(
    dag_id="pipeline_analytique_crypto",
    description="Pipeline horaire de collecte, validation et transformation des donnees crypto.",
    schedule="@hourly",
    start_date=days_ago(1),
    catchup=False,
    max_active_runs=1,
    default_args={"owner": "data-engineering", "retries": 2, "retry_delay": timedelta(minutes=5)},
    tags=["crypto", "data-engineering", "portfolio"],
)
def construire_dag() -> None:
    @task(task_id="verifier_disponibilite_sources")
    def tache_verifier_sources() -> dict[str, bool]:
        etat = verifier_sources(PARAMETRES)
        if not all(etat.values()):
            raise RuntimeError(f"Au moins une source est indisponible: {etat}")
        return etat

    @task(task_id="extraire_donnees")
    def tache_extraire_donnees() -> str:
        jeu = extraire_donnees(PARAMETRES)
        return jeu.model_dump_json()

    @task(task_id="valider_donnees")
    def tache_valider_donnees(jeu_json: str) -> str:
        jeu = JeuDonneesExtraites.model_validate(json.loads(jeu_json))
        valider_donnees(jeu, PARAMETRES)
        return jeu.model_dump_json()

    @task(task_id="charger_zone_brute")
    def tache_charger_zone_brute(jeu_json: str) -> dict[str, int | str]:
        jeu = JeuDonneesExtraites.model_validate(json.loads(jeu_json))
        charger_zone_brute(jeu, PARAMETRES)
        return {
            "mode_execution": jeu.mode_execution,
            "nombre_actifs": len(jeu.actifs),
            "nombre_snapshots": len(jeu.snapshots),
            "nombre_points_horaires": len(jeu.historique_horaire),
        }

    executer_dbt_run = DockerOperator(
        task_id="executer_dbt_run",
        image=IMAGE_DBT,
        command="bash -lc 'cd /application/transformations/dbt_crypto && dbt seed --profiles-dir . && dbt run --profiles-dir .'",
        docker_url="unix://var/run/docker.sock",
        network_mode=RESEAU_DOCKER,
        auto_remove="success",
        mount_tmp_dir=False,
        environment={
            "POSTGRES_HOTE": PARAMETRES.postgres_hote,
            "POSTGRES_PORT": str(PARAMETRES.postgres_port),
            "POSTGRES_UTILISATEUR": PARAMETRES.postgres_utilisateur,
            "POSTGRES_MOTDEPASSE": PARAMETRES.postgres_motdepasse,
            "POSTGRES_BASE_ANALYTIQUE": PARAMETRES.postgres_base_analytique,
        },
    )

    executer_dbt_test = DockerOperator(
        task_id="executer_dbt_test",
        image=IMAGE_DBT,
        command="bash -lc 'cd /application/transformations/dbt_crypto && dbt test --profiles-dir .'",
        docker_url="unix://var/run/docker.sock",
        network_mode=RESEAU_DOCKER,
        auto_remove="success",
        mount_tmp_dir=False,
        environment={
            "POSTGRES_HOTE": PARAMETRES.postgres_hote,
            "POSTGRES_PORT": str(PARAMETRES.postgres_port),
            "POSTGRES_UTILISATEUR": PARAMETRES.postgres_utilisateur,
            "POSTGRES_MOTDEPASSE": PARAMETRES.postgres_motdepasse,
            "POSTGRES_BASE_ANALYTIQUE": PARAMETRES.postgres_base_analytique,
        },
    )

    @task(task_id="verifier_fraicheur_analytique")
    def tache_verifier_fraicheur() -> bool:
        if not ChargeurPostgreSQL(PARAMETRES).verifier_fraicheur_analytique():
            raise RuntimeError("La couche analytique n'est pas assez fraiche.")
        return True

    etat = tache_verifier_sources()
    jeu = tache_extraire_donnees()
    jeu_valide = tache_valider_donnees(jeu)
    charge = tache_charger_zone_brute(jeu_valide)

    etat >> jeu >> jeu_valide >> charge >> executer_dbt_run >> executer_dbt_test >> tache_verifier_fraicheur()


dag = construire_dag()

#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
docker compose exec airflow-scheduler airflow dags trigger pipeline_analytique_crypto

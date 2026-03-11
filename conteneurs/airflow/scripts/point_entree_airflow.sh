#!/usr/bin/env bash
set -euo pipefail

export PYTHONPATH="/opt/airflow:/opt/airflow/ingestion:/opt/airflow/api:/opt/airflow/visualisation:${PYTHONPATH:-}"

exec /entrypoint "$@"

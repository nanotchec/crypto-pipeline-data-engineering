FROM apache/airflow:2.10.5-python3.12

USER airflow

COPY conteneurs/airflow/requirements.txt /requirements.txt
RUN pip install --no-cache-dir -r /requirements.txt

ENV PYTHONPATH=/opt/airflow:/opt/airflow/ingestion:/opt/airflow/api:/opt/airflow/visualisation
COPY conteneurs/airflow/scripts/point_entree_airflow.sh /point_entree_airflow.sh

ENTRYPOINT ["/point_entree_airflow.sh"]

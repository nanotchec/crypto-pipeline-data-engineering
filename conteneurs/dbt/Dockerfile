FROM python:3.12-slim

WORKDIR /application

COPY conteneurs/dbt/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

COPY transformations /application/transformations

ENV DBT_PROFILES_DIR=/application/transformations/dbt_crypto

CMD ["dbt", "--version"]

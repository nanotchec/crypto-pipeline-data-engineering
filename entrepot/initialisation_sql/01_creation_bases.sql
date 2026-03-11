SELECT 'CREATE DATABASE airflow_metadonnees'
WHERE NOT EXISTS (
    SELECT 1 FROM pg_database WHERE datname = 'airflow_metadonnees'
)\gexec

SELECT 'CREATE DATABASE crypto_analytique'
WHERE NOT EXISTS (
    SELECT 1 FROM pg_database WHERE datname = 'crypto_analytique'
)\gexec

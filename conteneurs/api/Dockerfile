FROM python:3.12-slim

WORKDIR /application

COPY conteneurs/api/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

COPY ingestion /application/ingestion
COPY api /application/api

ENV PYTHONPATH=/application

CMD ["uvicorn", "api.application:application", "--host", "0.0.0.0", "--port", "8000"]

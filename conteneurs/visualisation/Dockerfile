FROM python:3.12-slim

WORKDIR /application

COPY conteneurs/visualisation/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

COPY visualisation /application/visualisation

ENV PYTHONPATH=/application

CMD ["streamlit", "run", "visualisation/application.py", "--server.port=8501", "--server.address=0.0.0.0"]

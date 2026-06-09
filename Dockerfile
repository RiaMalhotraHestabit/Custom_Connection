# Lock it down to your exact platform version match
FROM docker.getcollate.io/openmetadata/ingestion:1.9.17

# Use the recommended home directory of the system airflow user
WORKDIR /home/airflow
USER airflow

# Copy your local custom python code structures into the layer
COPY --chown=airflow:0 custom_databricks/ ./custom_databricks
COPY --chown=airflow:0 setup.py .

# Install your package using the explicit system path rule without dependency overrides
RUN pip install --no-deps .

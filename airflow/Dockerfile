FROM apache/airflow:2.10.2-python3.11

USER root
RUN apt-get update \
  && apt-get install -y --no-install-recommends git make \
  && apt-get clean \
  && rm -rf /var/lib/apt/lists/*

USER airflow
COPY pyproject.toml README.md /opt/airflow/project/
COPY src /opt/airflow/project/src
RUN pip install --no-cache-dir -e /opt/airflow/project

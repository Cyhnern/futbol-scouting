FROM python:3.12-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl ca-certificates g++ unixodbc-dev \
    && curl -fsSL https://packages.microsoft.com/config/debian/12/packages-microsoft-prod.deb -o /tmp/microsoft-prod.deb \
    && dpkg -i /tmp/microsoft-prod.deb \
    && apt-get update \
    && ACCEPT_EULA=Y apt-get install -y --no-install-recommends msodbcsql18 \
    && rm -rf /var/lib/apt/lists/* /tmp/microsoft-prod.deb
ARG APP_DIR=.
COPY ${APP_DIR}/requirements*.txt ./
RUN pip install --no-cache-dir -r requirements-docker.txt
COPY ${APP_DIR}/*.py ./
COPY ${APP_DIR}/templates ./templates
COPY ${APP_DIR}/static ./static
COPY ${APP_DIR}/tests ./tests
COPY DATABASE ./DATABASE
COPY QUERIES ./QUERIES
RUN useradd --create-home --uid 10001 scout
USER scout
EXPOSE 8000
ENTRYPOINT ["python", "docker_entrypoint.py"]

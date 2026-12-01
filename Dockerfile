# TwinTrack container image: the same commit as the ZIP, tagged twintrack:<major.minor.changelist> by both pipelines.
# Base image pinned by digest (python:3.13.18-slim-trixie, the base already reviewed in Assignment 8); the service uses
# only the Python standard library, so nothing is installed with pip.
FROM python:3.13.18-slim-trixie@sha256:e48f59cdba69a3cbd9ed2cf0f348d90d45a8d350d98134cf1070bc106ee9ed90
ARG APP_VERSION=development
ENV APP_VERSION=$APP_VERSION PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app/src PORT=8000
LABEL org.opencontainers.image.title="twintrack" org.opencontainers.image.version="$APP_VERSION"
WORKDIR /app
COPY src/ src/
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"
CMD ["python", "-m", "twintrack.api"]

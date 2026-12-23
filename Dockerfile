FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements-deploy.txt .
RUN python -m pip install --upgrade pip \
    && python -m pip install -r requirements-deploy.txt

COPY backend ./backend
COPY frontend ./frontend
COPY models ./models

RUN mkdir -p /app/database /app/uploads/original /app/uploads/annotated \
    && useradd --system --uid 10001 --create-home app \
    && chown -R app:app /app

USER app

EXPOSE 8000 8501

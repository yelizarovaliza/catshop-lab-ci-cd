FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# 1. requirements first: changes rarely, so this layer and the install below are reused
COPY requirements.txt .
RUN pip install -r requirements.txt

# 2. things that do not depend on the source
RUN useradd --create-home appuser \
    && mkdir -p /data \
    && chown appuser /data

# 3. the source last: it changes on almost every commit, and only this layer pays for it
COPY --chown=appuser app.py .
USER appuser

EXPOSE 8080
CMD ["python", "app.py"]
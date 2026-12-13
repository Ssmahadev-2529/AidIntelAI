FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    AIDINTEL_BASE_DIR=/app

COPY requirements-backend.txt /app/requirements-backend.txt
RUN pip install --no-cache-dir -r /app/requirements-backend.txt

COPY backend /app/backend
COPY ml /app/ml
COPY ingestion /app/ingestion
COPY data /app/data
COPY processed /app/processed
COPY output /app/output
COPY reports /app/reports
COPY *.md /app/

EXPOSE 8000

CMD ["sh", "-c", "uvicorn backend.app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]

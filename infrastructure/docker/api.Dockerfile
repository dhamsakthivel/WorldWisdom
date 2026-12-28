FROM python:3.12-slim
WORKDIR /app
COPY services/api/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY services/api /app/services/api
COPY services/content-ingestion /app/services/content-ingestion
COPY data /app/data
COPY assets /app/assets
ENV PYTHONPATH=/app/services/api:/app/services/content-ingestion
WORKDIR /app/services/api
EXPOSE 8000
CMD ["sh", "-c", "python scripts/bootstrap.py && uvicorn app.main:app --host 0.0.0.0 --port 8000"]

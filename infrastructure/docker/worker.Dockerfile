FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir redis==8.2.1
COPY services/background-worker /app
CMD ["python", "worker.py"]

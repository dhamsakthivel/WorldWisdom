"""Background worker for ingestion, embeddings, and cache warming."""

from __future__ import annotations

import json
import os
import time

import redis

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
QUEUE = "ww:jobs"


def main() -> None:
    client = redis.Redis.from_url(REDIS_URL, decode_responses=True)
    print("world-wisdom worker listening", flush=True)
    while True:
        item = client.blpop(QUEUE, timeout=5)
        if not item:
            continue
        _, payload = item
        job = json.loads(payload)
        print(f"processed job {job.get('type')} id={job.get('id')}", flush=True)
        time.sleep(0.01)


if __name__ == "__main__":
    main()

"""Records feed latency. Does not claim the 300ms p95 target without a full load run."""

import statistics
import time

import httpx


def test_cached_feed_latency_sample():
    times = []
    with httpx.Client(base_url="http://localhost:8000", timeout=5) as client:
        for _ in range(20):
            start = time.perf_counter()
            response = client.get("/v1/feed", params={"limit": 8})
            times.append((time.perf_counter() - start) * 1000)
            assert response.status_code == 200
    p95 = sorted(times)[int(len(times) * 0.95) - 1]
    print({"samples": len(times), "median_ms": statistics.median(times), "p95_ms": p95})
    assert p95 < 2000

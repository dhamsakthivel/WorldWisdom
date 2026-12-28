"""Asset-generation queue for visual wisdom cards."""

from __future__ import annotations

import json
import os
from pathlib import Path

from providers import image_provider, vision_provider

ROOT = Path(__file__).resolve().parents[2]
PILOT = ROOT / "data" / "visual-wisdom" / "pilot-kurals.json"
QUEUE_FILE = ROOT / "data" / "visual-wisdom" / "generation-queue.json"


def load_queue() -> list[dict]:
    if QUEUE_FILE.exists():
        return json.loads(QUEUE_FILE.read_text(encoding="utf-8"))
    return []


def save_queue(jobs: list[dict]) -> None:
    QUEUE_FILE.parent.mkdir(parents=True, exist_ok=True)
    QUEUE_FILE.write_text(json.dumps(jobs, ensure_ascii=False, indent=2), encoding="utf-8")


def enqueue_pilot() -> list[dict]:
    pilot = json.loads(PILOT.read_text(encoding="utf-8"))
    jobs = []
    for item in pilot["items"]:
        dest = ROOT / "apps" / "web" / "public" / item["visual_asset_url"].lstrip("/")
        jobs.append(
            {
                "id": f"visual.{item['id']}",
                "passage_id": item["id"],
                "prompt": item["image_generation_prompt"],
                "visual_concept": item["visual_concept"],
                "dest": str(dest),
                "status": "queued",
            }
        )
    save_queue(jobs)
    return jobs


def process_queue() -> list[dict]:
    jobs = load_queue() or enqueue_pilot()
    generator = image_provider()
    validator = vision_provider()
    for job in jobs:
        dest = Path(job["dest"])
        generated = generator.generate(job["prompt"], dest)
        job["generation"] = generated.__dict__
        checked = validator.validate(dest, job["visual_concept"])
        job["validation"] = checked.__dict__
        if generated.status in {"ready", "generated_unreviewed"} and dest.exists():
            job["status"] = "awaiting_review" if checked.status != "approved" else "approved"
        else:
            job["status"] = generated.status
    save_queue(jobs)
    return jobs


if __name__ == "__main__":
    action = os.getenv("VISUAL_QUEUE_ACTION", "process")
    result = enqueue_pilot() if action == "enqueue" else process_queue()
    print(json.dumps({"jobs": len(result), "statuses": sorted({job['status'] for job in result})}, indent=2))

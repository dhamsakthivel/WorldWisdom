from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PILOT_PATH = ROOT / "data" / "visual-wisdom" / "pilot-kurals.json"

CURATED_FALLBACKS = [
    "/assets/images/bg-monsoon-fields.jpg",
    "/assets/images/bg-banyan-grove.jpg",
    "/assets/images/bg-river-night.jpg",
    "/assets/images/bg-courtyard.jpg",
    "/assets/images/bg-temple-dawn.jpg",
    "/assets/images/bg-study-desk.jpg",
]


@lru_cache(maxsize=1)
def pilot_map() -> dict[str, dict]:
    if not PILOT_PATH.exists():
        return {}
    payload = json.loads(PILOT_PATH.read_text(encoding="utf-8"))
    return {item["id"]: item for item in payload.get("items", [])}


def localized(block: dict | None, lang: str) -> str | None:
    if not block:
        return None
    return block.get(lang) or block.get("en")


def apply_visual(card: dict, lang: str = "en") -> dict:
    item = pilot_map().get(card["id"])
    if not item:
        chapter = (card.get("chapter") or {}).get("number") or 1
        card.update(
            {
                "visual_status": "pending_review",
                "headline": None,
                "core_message": None,
                "practical_takeaway": None,
                "optional_modern_example": None,
                "visual_concept": None,
                "visual_format": "single",
                "visual_asset_url": CURATED_FALLBACKS[(chapter - 1) % len(CURATED_FALLBACKS)],
                "visual_asset_kind": "curated_fallback",
                "editorial_review_status": "pending_review",
                "simple_meaning": None,
                "practical_application": None,
            }
        )
        return card

    card.update(
        {
            "visual_status": "approved_pilot",
            "headline": localized(item.get("headline"), lang),
            "simple_meaning": {
                "body": localized(item.get("simple_meaning"), lang),
                "source_kind": "editorial",
                "provenance": "World Wisdom editorial explanation grounded in approved public-domain translations",
            },
            "core_message": localized(item.get("core_message"), lang),
            "practical_takeaway": localized(item.get("practical_takeaway"), lang),
            "practical_application": {"body": localized(item.get("practical_takeaway"), lang)},
            "optional_modern_example": localized(item.get("optional_modern_example"), lang),
            "visual_concept": item.get("visual_concept"),
            "image_generation_prompt": item.get("image_generation_prompt"),
            "visual_format": item.get("visual_format") or "single",
            "visual_asset_url": item.get("visual_asset_url"),
            "visual_asset_kind": "passage_specific",
            "visual_panels": item.get("visual_panels") or [],
            "scenario": item.get("scenario"),
            "related_passage_ids": item.get("related_passages") or [],
            "editorial_review_status": item.get("editorial_review_status"),
            "meaning_kind": item.get("meaning_kind"),
            "background_image": item.get("visual_asset_url"),
        }
    )
    return card

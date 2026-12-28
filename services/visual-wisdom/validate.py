"""Validate transformed visual-wisdom cards before publication."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

GENERIC_PHRASES = [
    "apply the teaching to your life today",
    "choose one small action today",
    "daily discipline rather than a quotation",
    "where does the teaching",
    "ancient wisdom. modern life",
]

WORD_LIMITS = {
    "en": {"headline": (4, 12), "simple_meaning": (12, 36), "modern": 40},
    "ta": {"headline": (3, 14), "simple_meaning": (8, 40), "modern": 48},
    "hi": {"headline": (3, 14), "simple_meaning": (8, 40), "modern": 48},
}


def words(text: str) -> list[str]:
    return [part for part in re.split(r"\s+", text.strip()) if part]


def load_pilot(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def validate_item(item: dict[str, Any], source: dict[str, Any] | None = None) -> list[str]:
    errors: list[str] = []
    passage_id = item.get("id", "<missing>")
    required = [
        "headline",
        "simple_meaning",
        "core_message",
        "practical_takeaway",
        "visual_concept",
        "image_generation_prompt",
        "visual_asset_url",
        "editorial_review_status",
    ]
    for field in required:
        if not item.get(field):
            errors.append(f"{passage_id}: missing {field}")

    if source:
        if source.get("id") != item.get("id"):
            errors.append(f"{passage_id}: source id mismatch")
        if not source.get("original_text"):
            errors.append(f"{passage_id}: original text missing from source")

    translations = []
    if source:
        translations = [source.get("pope", ""), source.get("drew", "")]

    for lang, limits in WORD_LIMITS.items():
        headline = (item.get("headline") or {}).get(lang, "")
        meaning = (item.get("simple_meaning") or {}).get(lang, "")
        core = (item.get("core_message") or {}).get(lang, "")
        takeaway = (item.get("practical_takeaway") or {}).get(lang, "")
        modern = (item.get("optional_modern_example") or {}).get(lang, "")
        if not headline or not meaning or not core:
            errors.append(f"{passage_id}: {lang} headline, meaning, and core message are required")
            continue
        h_count = len(words(headline))
        m_count = len(words(meaning))
        if not limits["headline"][0] <= h_count <= limits["headline"][1]:
            errors.append(f"{passage_id}: {lang} headline has {h_count} words")
        if not limits["simple_meaning"][0] <= m_count <= limits["simple_meaning"][1]:
            errors.append(f"{passage_id}: {lang} simple meaning has {m_count} words")
        if modern and len(words(modern)) > limits["modern"]:
            errors.append(f"{passage_id}: {lang} modern example exceeds {limits['modern']} words")
        blob = " ".join([headline, meaning, core, takeaway, modern]).lower()
        for phrase in GENERIC_PHRASES:
            if phrase in blob:
                errors.append(f"{passage_id}: generic phrase in {lang}: {phrase}")
        if lang == "en":
            for translation in translations:
                if translation and meaning.strip() == translation.strip():
                    errors.append(f"{passage_id}: simple meaning repeats a historical translation")
                if translation and translation.strip() and translation.strip() in meaning:
                    errors.append(f"{passage_id}: simple meaning contains a historical translation")

    if item.get("editorial_review_status") == "approved_pilot" and item.get("requires_human_review"):
        errors.append(f"{passage_id}: approved card still requires human review")
    if item.get("visual_format") not in {"single", "comparison", "sequence", "story", "scenario", "animation"}:
        errors.append(f"{passage_id}: unknown visual format")
    prompt = item.get("image_generation_prompt") or ""
    if "manuscript" not in prompt.lower() and "no manuscript" not in prompt.lower():
        # Prompts must explicitly refuse the old generic manuscript look.
        if "palm" in prompt.lower() or "manuscript" in prompt.lower():
            errors.append(f"{passage_id}: prompt still leans on manuscript decoration")
    if "no text" not in prompt.lower() and "no readable text" not in prompt.lower():
        errors.append(f"{passage_id}: image prompt must forbid on-image text")
    return errors


def validate_collection(pilot: dict[str, Any], sources: dict[str, dict[str, Any]] | None = None) -> list[str]:
    errors: list[str] = []
    items = pilot.get("items") or []
    if len(items) != 20:
        errors.append(f"pilot must contain 20 reviewed Kurals, found {len(items)}")
    ids = [item.get("id") for item in items]
    if len(ids) != len(set(ids)):
        errors.append("pilot contains duplicate passage ids")
    if "tk.0017" not in ids:
        errors.append("Thirukkural 17 is required as the first visual reference")
    for item in items:
        source = (sources or {}).get(item.get("id", ""))
        errors.extend(validate_item(item, source))
    return errors

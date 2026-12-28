from __future__ import annotations

import hashlib
import json
import unicodedata
from pathlib import Path
from typing import Any

BACKGROUNDS = [
    "/assets/images/bg-palm-leaf.jpg",
    "/assets/images/bg-temple-dawn.jpg",
    "/assets/images/bg-study-desk.jpg",
    "/assets/images/bg-banyan-grove.jpg",
    "/assets/images/bg-monsoon-fields.jpg",
    "/assets/images/bg-river-night.jpg",
    "/assets/images/bg-courtyard.jpg",
    "/assets/images/bg-bronze-time.jpg",
]

TOPIC_RULES = [
    ("topic.learning", ["learn", "learning", "knowledge", "study", "teach"]),
    ("topic.anger", ["anger", "wrath", "rage"]),
    ("topic.patience", ["patience", "patient", "forbear"]),
    ("topic.love", ["love", "affection"]),
    ("topic.friendship", ["friend", "friendship"]),
    ("topic.wealth", ["wealth", "riches", "poverty"]),
    ("topic.courage", ["courage", "fearless", "valour"]),
    ("topic.kindness", ["kind", "benevolen", "grace"]),
    ("topic.justice", ["justice", "just ", "equity"]),
    ("topic.speech", ["speech", "words", "speak"]),
    ("topic.leadership", ["king", "ruler", "minister", "leader"]),
    ("topic.self-discipline", ["self-control", "restraint", "conduct"]),
]


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text).strip()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def validate_kurals(kurals: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    numbers = [row["number"] for row in kurals]
    if numbers != list(range(1, 1331)):
        missing = [n for n in range(1, 1331) if n not in set(numbers)]
        extra = [n for n in numbers if n < 1 or n > 1330]
        errors.append(f"kural sequence invalid missing={missing[:10]} extra={extra[:10]}")
    if len(kurals) != 1330:
        errors.append(f"expected 1330 kurals, found {len(kurals)}")
    seen_text: dict[str, int] = {}
    for row in kurals:
        lines = row.get("lines_ta") or []
        if len(lines) != 2 or not all(nfc(x) for x in lines):
            errors.append(f"kural {row.get('number')} missing original lines")
            continue
        text = nfc("\n".join(lines))
        if text in seen_text:
            errors.append(f"duplicate text for kurals {seen_text[text]} and {row['number']}")
        seen_text[text] = row["number"]
        expected_chapter = ((row["number"] - 1) // 10) + 1
        if row.get("adhikaram_number") != expected_chapter:
            errors.append(f"kural {row['number']} chapter mismatch")
    return errors


def topics_for(text: str) -> list[str]:
    lowered = text.lower()
    found = [topic for topic, keys in TOPIC_RULES if any(key in lowered for key in keys)]
    return found or ["topic.purpose"]


def chapter_editorial(chapter_en: str, chapter_ta: str) -> dict[str, str]:
    title = chapter_en or chapter_ta
    return {
        "context": (
            f"This passage belongs to the Thirukkural chapter “{title}” "
            f"({chapter_ta}). The Kural is a classical Tamil work of 1,330 couplets "
            "in 133 chapters, arranged as virtue, wealth, and love. Each couplet is "
            "read here in its own chapter setting, not as a slogan detached from Tamil literary tradition."
        ),
        "relevance": (
            f"The chapter on {title.lower()} still asks a practical question: what would "
            "change today if this teaching were treated as a daily discipline rather than a quotation."
        ),
        "reflection": f"Where does the teaching of {title.lower()} meet a real choice in your life this week?",
        "action": f"Choose one small action today that honours the chapter on {title.lower()}, then notice what it costs and what it gives.",
        "expressions": (
            "Kural couplets are built as two tightly joined lines. Key Tamil words should be "
            "read in the original, because English cannot carry every shade of the verse."
        ),
    }


def build_package(source_dir: Path) -> dict[str, Any]:
    kurals = load_jsonl(source_dir / "kurals.jsonl")
    chapters = load_jsonl(source_dir / "adhikarams.jsonl")
    divisions = load_jsonl(source_dir / "divisions.jsonl")
    pope = {row["kural_id"]: row for row in load_jsonl(source_dir / "pope1886-en.jsonl")}
    drew = {row["kural_id"]: row for row in load_jsonl(source_dir / "drew-lazarus-en.jsonl")}
    errors = validate_kurals(kurals)
    if len(pope) != 1330 or len(drew) != 1330:
        errors.append("translation layers are incomplete")
    for row in kurals:
        kid = row["id"]
        if kid not in pope or not nfc(pope[kid].get("text", "")):
            errors.append(f"missing Pope translation for {kid}")
        if kid not in drew or not nfc(drew[kid].get("text", "")):
            errors.append(f"missing Drew/Lazarus translation for {kid}")
    if errors:
        raise ValueError("; ".join(errors[:20]))

    chapter_map = {row["number"]: row for row in chapters}
    paal = {row["number"]: row for row in divisions if row["level"] == "paal"}
    passages = []
    for row in kurals:
        lines = [nfc(line) for line in row["lines_ta"]]
        original = "\n".join(lines)
        chapter = chapter_map[row["adhikaram_number"]]
        pope_text = nfc(pope[row["id"]]["text"])
        drew_text = nfc(drew[row["id"]]["text"])
        editorial = chapter_editorial(chapter.get("name_en") or "", chapter["name_ta"])
        passages.append(
            {
                "id": f"tk.{row['number']:04d}",
                "stable_ref": f"Thirukkural {row['number']}",
                "ordinal": row["number"],
                "chapter_number": row["adhikaram_number"],
                "position": row["position"],
                "original_text": original,
                "original_lines": lines,
                "content_hash": sha256_text(original),
                "pope": pope_text,
                "drew": drew_text,
                "background_image": BACKGROUNDS[(row["number"] - 1) % len(BACKGROUNDS)],
                "topics": topics_for(f"{pope_text} {drew_text} {chapter.get('name_en','')}"),
                "editorial": editorial,
                "paal_ta": paal[row["paal_number"]]["name_ta"],
            }
        )
    source_blob = (source_dir / "kurals.jsonl").read_bytes() + (source_dir / "pope1886-en.jsonl").read_bytes()
    return {
        "work": {
            "id": "work.thirukkural",
            "slug": "thirukkural",
            "title": "Thirukkural",
            "title_original": "திருக்குறள்",
            "author": "Tiruvalluvar",
            "original_language": "ta",
            "tradition": "Tamil classical",
        },
        "chapters": [
            {
                "id": f"tk.ch.{row['number']:03d}",
                "number": row["number"],
                "stable_ref": f"Thirukkural chapter {row['number']}",
                "title_original": nfc(row["name_ta"]),
                "title_en": row.get("name_en"),
                "division_label": paal[row["paal_number"]]["name_ta"],
                "first_kural": row["first_kural"],
                "last_kural": row["last_kural"],
            }
            for row in chapters
        ],
        "passages": passages,
        "source_hash": hashlib.sha256(source_blob).hexdigest(),
        "counts": {"chapters": len(chapters), "passages": len(passages)},
    }

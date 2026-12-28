from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "services" / "content-ingestion"))

from ingestion.thirukkural import build_package, validate_kurals, load_jsonl


def test_thirukkural_package_is_complete():
    package = build_package(ROOT / "data" / "sample-content" / "thirukkural")
    assert package["counts"]["passages"] == 1330
    assert package["counts"]["chapters"] == 133
    assert package["passages"][0]["original_text"].startswith("அகர")
    assert "Primal Deity" in package["passages"][0]["pope"] or "first of letters" in package["passages"][0]["pope"]
    assert package["passages"][1329]["ordinal"] == 1330


def test_missing_passage_is_rejected():
    rows = load_jsonl(ROOT / "data" / "sample-content" / "thirukkural" / "kurals.jsonl")
    errors = validate_kurals(rows[:-1])
    assert errors

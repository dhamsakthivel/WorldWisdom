from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "services" / "visual-wisdom"))

from validate import load_pilot, validate_collection  # noqa: E402


def test_pilot_collection_passes_quality_gates():
    pilot = load_pilot(ROOT / "data" / "visual-wisdom" / "pilot-kurals.json")
    errors = validate_collection(pilot)
    assert errors == []
    ids = [item["id"] for item in pilot["items"]]
    assert ids[0] == "tk.0017" or "tk.0017" in ids
    assert len(ids) == 20

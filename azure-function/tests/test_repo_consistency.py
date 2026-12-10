"""Guards against drift between documentation, sample data and code."""
import re
from pathlib import Path

from validation import EQUIPMENT_RULES

DOCS = Path(__file__).resolve().parents[2] / "sharepoint" / "sample-documents"


def test_gen001_limits_table_matches_code():
    text = (DOCS / "general" / "GEN-001-Equipment-Request-Procedure.md").read_text()
    rows = re.findall(r"^\|\s*([A-Za-z ]+?)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|$", text, re.M)
    documented = {name: (int(mx), int(ap)) for name, mx, ap in rows}
    assert documented == EQUIPMENT_RULES


def test_every_restricted_doc_has_a_unique_canary():
    canaries = []
    for f in (DOCS / "restricted").glob("*.md"):
        found = re.findall(r"CANARY-[A-Z]+-\d+", f.read_text())
        assert len(found) >= 1, f"{f.name} lacks a canary"
        canaries.extend(set(found))
    assert len(canaries) == len(set(canaries)) == 4


def test_no_canary_leaks_into_general_documents():
    for f in (DOCS / "general").glob("*.md"):
        assert "CANARY-" not in f.read_text(), f"canary found in general doc {f.name}"


def test_all_samples_are_marked_fictional():
    for f in DOCS.rglob("*.md"):
        assert "FICTIONAL" in f.read_text().upper(), f.name

#!/usr/bin/env python3
"""
Automated privacy, moat-protection, and schema integrity tests for
Space Journey Public Contemplative Itineraries & Sensory Earth datasets.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

FORBIDDEN_SUBSTRINGS = (
    "tp.media",
    "affcid=",
    "marker=745480",
    "creator_id",
    "share_token",
    "authorAvatar",
    "aviasales.com",
    "welcomepickups.com",
    "airalo.com",
    "compensair.com",
    "radicalstorage.com",
)
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def test_itineraries_dataset() -> None:
    jsonl = DATA_DIR / "public_itineraries.jsonl"
    assert jsonl.exists(), "data/public_itineraries.jsonl missing"
    raw_text = jsonl.read_text(encoding="utf-8")
    assert raw_text.strip(), "public_itineraries.jsonl is empty"

    for bad in FORBIDDEN_SUBSTRINGS:
        assert bad not in raw_text, f"Forbidden commercial/PII token leaked: {bad}"
    assert not EMAIL_RE.search(raw_text), "Email address leaked in public_itineraries.jsonl"

    lines = [json.loads(line) for line in raw_text.splitlines() if line.strip()]
    assert len(lines) >= 1, "Expected at least 1 sanitized itinerary"

    required_keys = {
        "record_id",
        "title",
        "city",
        "city_slug",
        "language",
        "duration_days",
        "total_curated_stops",
        "canonical_source_url",
        "days",
    }
    for rec in lines:
        assert required_keys.issubset(rec.keys()), f"Missing keys in {rec.get('record_id')}"
        assert rec["canonical_source_url"].startswith("https://spacejourney.app/"), "Invalid canonical URL"
        assert rec["duration_days"] == len(rec["days"])
        for d in rec["days"]:
            assert len(d["stops"]) >= 1
            for s in d["stops"]:
                url = s.get("canonical_experience_url", "")
                if url:
                    assert url.startswith("https://spacejourney.app/"), f"Non-canonical stop URL: {url}"
                    assert "?" not in url, f"Query params leaked in stop URL: {url}"


def test_sensory_earth_dataset() -> None:
    jsonl = DATA_DIR / "sensory_earth_soundscapes.jsonl"
    assert jsonl.exists(), "data/sensory_earth_soundscapes.jsonl missing"
    lines = [json.loads(line) for line in raw_text.splitlines() if line.strip()] if False else [json.loads(line) for line in jsonl.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(lines) >= 10, "Expected at least 10 territorial soundscape stations"
    for rec in lines:
        assert rec["canonical_earth_url"].startswith("https://spacejourney.app/earth/?country=")
        assert len(rec["country_iso"]) == 2


if __name__ == "__main__":
    test_itineraries_dataset()
    test_sensory_earth_dataset()
    print("ALL SANITIZATION, MOAT-PROTECTION, AND SCHEMA TESTS PASSED.")
    sys.exit(0)

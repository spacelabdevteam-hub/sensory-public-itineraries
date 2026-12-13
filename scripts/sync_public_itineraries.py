#!/usr/bin/env python3
"""
Space Journey — Public Contemplative Itineraries Open-Data Sync
Fetches publicly shared community itineraries from Space Journey's REST API,
strips all PII and commercial/affiliate links, validates schema integrity,
and writes deterministic JSONL + CSV snapshots for GitHub & Hugging Face.
"""

from __future__ import annotations

import csv
import hashlib
import html
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

API_URL = os.environ.get(
    "SJ_PUBLIC_ITINERARIES_API",
    "https://spacejourney.app/wp-json/sj/v1/itineraries/community",
)
ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

# Domains and card types excluded to protect business moat & keep dataset strictly editorial
BLOCKED_DOMAINS = (
    "tp.media",
    "aviasales.",
    "expedia.",
    "welcomepickups.",
    "airalo.",
    "saily.",
    "compensair.",
    "airhelp.",
    "radicalstorage.",
    "ektatraveling.",
    "booking.com",
    "airbnb.",
)
BLOCKED_CARD_TYPES = {"connectivity", "insurance", "storage"}
PREP_DAY_RE = re.compile(
    r"(preparativ|conectiv|connectivity|preparation|day\s*0|d[ií]a\s*0)",
    re.IGNORECASE,
)
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"\+?\d[\d\s\-()]{7,}\d")
AFFILIATE_PARAM_RE = re.compile(r"(affcid|marker|sub_id|trs|campaign_id)=", re.IGNORECASE)


def strip_pii(text: Any, max_len: int = 300) -> str:
    if not text:
        return ""
    s = html.unescape(str(text)).strip()
    s = EMAIL_RE.sub("[redacted]", s)
    s = PHONE_RE.sub("[redacted]", s)
    s = re.sub(r"\s+", " ", s)
    return s[:max_len]


def sanitize_canonical_url(url: Any) -> str:
    if not url:
        return ""
    u = str(url).strip()
    low = u.lower()
    if not low.startswith("https://spacejourney.app/"):
        return ""
    if any(dom in low for dom in BLOCKED_DOMAINS):
        return ""
    if AFFILIATE_PARAM_RE.search(u):
        return ""
    # Strip query string to keep clean canonical URLs
    return u.split("?", 1)[0]


def is_commercial_card(card: dict[str, Any]) -> bool:
    ctype = str(card.get("cardType") or card.get("card_type") or "").strip().lower()
    if ctype in BLOCKED_CARD_TYPES:
        return True
    url = str(card.get("url") or "").lower()
    if any(dom in url for dom in BLOCKED_DOMAINS) or AFFILIATE_PARAM_RE.search(url):
        return True
    title = str(card.get("title") or "").lower()
    commercial_markers = (
        "(aviasales)",
        "(welcome pickups)",
        "(airalo)",
        "(saily)",
        "(compensair)",
        "(airhelp)",
        "(radical storage)",
        "(expedia)",
        "esim",
    )
    return any(m in title for m in commercial_markers)


def detect_language(itinerary: dict[str, Any]) -> str:
    blob = " ".join(
        [
            str(itinerary.get("title") or ""),
            str(itinerary.get("summary") or ""),
            json.dumps(itinerary.get("days") or [], ensure_ascii=False)[:400],
        ]
    ).lower()
    if "/pt-br/" in blob or "expedição" in blob or "maravilhas" in blob or "dia 1" in blob:
        return "pt"
    if "/en/" in blob or "day 1" in blob or "contemplative journey" in blob:
        return "en"
    return "es"


def city_slug(city: str) -> str:
    s = city.strip().lower()
    replacements = {
        "roma": "rome",
        "parís": "paris",
        "londres": "london",
        "ciudad de méxico": "mexico-city",
        "cdmx": "mexico-city",
        "nueva york": "new-york",
        "bogotá": "bogota",
    }
    if s in replacements:
        return replacements[s]
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s or "global"


def sanitize_itinerary(raw: dict[str, Any]) -> dict[str, Any] | None:
    if not raw.get("is_community", True):
        return None

    title = strip_pii(raw.get("title"), 180)
    city = strip_pii(raw.get("city"), 80)
    if not title or not city:
        return None

    raw_days = raw.get("days") or []
    clean_days: list[dict[str, Any]] = []
    day_index = 0

    for d in raw_days:
        if not isinstance(d, dict):
            continue
        day_title = strip_pii(d.get("title"), 140)
        if PREP_DAY_RE.search(day_title):
            continue

        cards = d.get("cards") or []
        clean_cards: list[dict[str, Any]] = []
        for c in cards:
            if not isinstance(c, dict) or is_commercial_card(c):
                continue
            ctitle = strip_pii(c.get("title"), 180)
            if not ctitle:
                continue
            ctype = str(c.get("cardType") or c.get("card_type") or "activity").strip().lower()
            if ctype not in {"activity", "food", "accommodation", "transport", "other"}:
                ctype = "activity"
            tmode = str(c.get("timeMode") or c.get("time_of_day") or "morning").strip().lower()
            if tmode not in {"morning", "afternoon", "night"}:
                tmode = "morning"
            clean_cards.append(
                {
                    "title": ctitle,
                    "category": ctype,
                    "time_of_day": tmode,
                    "canonical_experience_url": sanitize_canonical_url(c.get("url")),
                }
            )

        if clean_cards:
            day_index += 1
            clean_days.append(
                {
                    "day_number": day_index,
                    "day_title": day_title or f"Day {day_index}",
                    "stops": clean_cards,
                }
            )

    if not clean_days:
        return None

    lang = detect_language(raw)
    total_stops = sum(len(d["stops"]) for d in clean_days)
    stable_seed = f"{city.lower()}|{title.lower()}|{len(clean_days)}|{total_stops}"
    record_id = "sj-route-" + hashlib.sha256(stable_seed.encode("utf-8")).hexdigest()[:12]

    sis_raw = raw.get("sisScore")
    decibels_raw = raw.get("avgDecibels")
    try:
        sis_score = round(float(sis_raw), 2) if sis_raw is not None else None
    except (ValueError, TypeError):
        sis_score = None
    try:
        avg_db = round(float(decibels_raw), 1) if decibels_raw is not None else None
    except (ValueError, TypeError):
        avg_db = None

    planner_base = {
        "es": "https://spacejourney.app/planificador-de-viajes/",
        "en": "https://spacejourney.app/en/itinerary-planner/",
        "pt": "https://spacejourney.app/pt-br/planejador-de-viagens/",
    }[lang]

    return {
        "record_id": record_id,
        "title": title,
        "city": city,
        "city_slug": city_slug(city),
        "language": lang,
        "duration_days": len(clean_days),
        "total_curated_stops": total_stops,
        "sis_score": sis_score,
        "avg_acoustic_db": avg_db,
        "summary": strip_pii(raw.get("summary"), 320),
        "canonical_source_url": planner_base,
        "license": "CC-BY-4.0",
        "standard_reference": "https://doi.org/10.5281/zenodo.22756473",
        "days": clean_days,
    }


def fetch_raw_itineraries(url: str) -> list[dict[str, Any]]:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "SpaceJourney-OpenDataSync/1.0 (+https://spacejourney.app)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        return payload.get("itineraries") or payload.get("items") or []
    return []


def write_outputs(records: list[dict[str, Any]]) -> dict[str, Any]:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    # Deterministic sort by record_id to prevent noisy diffs
    records = sorted(records, key=lambda r: r["record_id"])

    jsonl_path = DATA_DIR / "public_itineraries.jsonl"
    with jsonl_path.open("w", encoding="utf-8", newline="\n") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    csv_path = DATA_DIR / "public_itineraries.csv"
    fieldnames = [
        "record_id",
        "title",
        "city",
        "city_slug",
        "language",
        "duration_days",
        "total_curated_stops",
        "sis_score",
        "avg_acoustic_db",
        "summary",
        "canonical_source_url",
        "stops_json",
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for rec in records:
            writer.writerow(
                {
                    "record_id": rec["record_id"],
                    "title": rec["title"],
                    "city": rec["city"],
                    "city_slug": rec["city_slug"],
                    "language": rec["language"],
                    "duration_days": rec["duration_days"],
                    "total_curated_stops": rec["total_curated_stops"],
                    "sis_score": rec["sis_score"],
                    "avg_acoustic_db": rec["avg_acoustic_db"],
                    "summary": rec["summary"],
                    "canonical_source_url": rec["canonical_source_url"],
                    "stops_json": json.dumps(rec["days"], ensure_ascii=False),
                }
            )

    content_hash = hashlib.sha256(jsonl_path.read_bytes()).hexdigest()[:16]
    manifest_path = DATA_DIR / "itineraries_manifest.json"
    prev_hash = None
    if manifest_path.exists():
        try:
            prev_hash = json.loads(manifest_path.read_text(encoding="utf-8")).get("content_sha256")
        except Exception:
            prev_hash = None

    manifest = {
        "dataset": "spacejourney/sensory-public-itineraries",
        "source_endpoint": API_URL,
        "record_count": len(records),
        "cities": sorted({r["city"] for r in records}),
        "languages": sorted({r["language"] for r in records}),
        "content_sha256": content_hash,
        "updated_at_utc": (
            json.loads(manifest_path.read_text(encoding="utf-8")).get("updated_at_utc")
            if prev_hash == content_hash and manifest_path.exists()
            else datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        ),
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest


def main() -> int:
    raw_items = fetch_raw_itineraries(API_URL)
    seen: set[str] = set()
    cleaned: list[dict[str, Any]] = []
    for item in raw_items:
        rec = sanitize_itinerary(item)
        if rec and rec["record_id"] not in seen:
            seen.add(rec["record_id"])
            cleaned.append(rec)

    if not cleaned:
        print("ERROR: No valid public itineraries found after sanitization.", file=sys.stderr)
        return 1

    manifest = write_outputs(cleaned)
    print(json.dumps(manifest, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

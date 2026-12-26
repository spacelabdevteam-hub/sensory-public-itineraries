#!/usr/bin/env python3
"""
Space Journey — Public Contemplative Itineraries Open-Data Sync (v2.3 Hygiene + Official Route URLs)
Fetches publicly shared itineraries from Space Journey's REST API
(auto-preferring /sj/v1/itineraries/open-index when live, falling back to /community),
strips all PII and commercial/affiliate links, enriches semantic AEO metadata
(multi-destination array, narrative_overview, interests, pacing_profile, official /ruta/ URLs),
and writes deterministic JSONL + CSV snapshots for GitHub & Hugging Face.
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

OPEN_INDEX_API = os.environ.get(
    "SJ_OPEN_INDEX_API",
    "https://spacejourney.app/wp-json/sj/v1/itineraries/open-index",
)
COMMUNITY_API = os.environ.get(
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
SAFE_TOKEN_RE = re.compile(r"^[A-Za-z0-9_-]{4,80}$")

# Canonical destination lexicon for accurate multi-destination extraction
TEST_TITLE_RE = re.compile(
    r"(prueba\s+desde\s+node|smoke\s*test|debug\s+route|qa\s+test|lorem\s+ipsum)",
    re.IGNORECASE,
)

EXCLUDED_TEST_TOKENS = {
    "sj-paris-3d",
    "sj-londres-3d",
    "sj-cdmx-3d",
    "sj-1a0c9447",
    "sj-92cce74b",
    "sj-6b83cf51",
    "sj-4abf6c3f",
    "sj-6327ccd9",
}

PLACEHOLDER_STOP_RE = re.compile(
    r"(templo\s+o\s+parque\s+en\s+|santuario\s+de\s+luz\s+y\s+belleza\s+matutina|\ufffd)",
    re.IGNORECASE,
)

# Stop titles that contain another city's name as a local landmark (avoid false multi-destination tags)
FALSE_FRIEND_PHRASES = (
    "huerto roma",
    "colonia roma",
    "roma norte",
    "roma sur",
    "kyoto garden",
    "little venice",
)

KNOWN_DESTINATIONS: dict[str, tuple[str, ...]] = {
    "Rome": ("roma", "rome", "vatican", "coliseo", "coliseu", "panteón", "trevi", "borghese", "sant'angelo"),
    "Paris": ("parís", "paris", "sainte-chapelle", "sena", "seine", "orsay", "garnier", "eiffel", "catacumbas"),
    "London": ("londres", "london", "westminster", "kensington", "churchill", "cutty sark", "tower of london", "primrose hill"),
    "Mexico City": ("cdmx", "ciudad de méxico", "ciudad de m\ufffdxico", "ciudad de mexico", "mexico city", "templo mayor", "xochimilco", "coyoacán", "teotihuacán", "pujol"),
    "Madrid": ("madrid", "museo del prado", "real jardín botánico", "parque del retiro"),
    "Kyoto": ("kyoto", "kioto", "ryoan-ji", "arashiyama", "fushimi"),
    "New York": ("nueva york", "new york", "nyc", "manhattan", "brooklyn", "central park"),
    "Miami": ("miami", "wynwood", "vizcaya", "everglades"),
    "Cairo": ("el cairo", "cairo", "guiza", "giza", "keops"),
    "Bogotá": ("bogotá", "bogota", "monserrate", "candelaria"),
    "Villa de Leyva": ("villa de leyva",),
    "Barichara": ("barichara",),
    "Coffee Triangle": ("coffee triangle", "eje cafetero", "salento", "cocora"),
    "Medellín": ("medellín", "medellin", "comuna 13"),
    "Cartagena": ("cartagena", "getsemaní", "getsemani"),
    "Amsterdam": ("ámsterdam", "amsterdam"),
    "Berlin": ("berlín", "berlin"),
    "Vienna": ("viena", "vienna"),
    "Buenos Aires": ("buenos aires",),
    "Barcelona": ("barcelona", "sagrada familia", "gòtic", "gaudí"),
    "Lisbon": ("lisboa", "lisbon", "alfama", "belém"),
    "Florence": ("florencia", "florence", "uffizi"),
    "Venice": ("venecia", "venice", "san marco"),
    "Tokyo": ("tokio", "tokyo", "shibuya", "asakusa"),
    "Sydney": ("sídney", "sydney"),
    "Shenzhen": ("shenzhen",),
    "Dortmund": ("dortmund",),
    "Moscow": ("moscú", "moscow"),
    "Norway": ("noruega", "norway", "oslo", "bergen"),
}

INTEREST_KEYWORDS: dict[str, tuple[str, ...]] = {
    "museums-and-art": ("museo", "museum", "museu", "galleria", "galería", "orsay", "sixtina", "sistina", "borghese", "frida", "arte"),
    "historic-heritage": ("coliseo", "coliseu", "foro romano", "fórum romano", "templo", "abbey", "abadia", "tower of london", "pirámides", "catacumbas", "palace", "palácio", "castel", "war rooms"),
    "sacred-and-contemplative": ("silencio", "silêncio", "zen", "garden", "jardín", "jardim", "botánico", "ryoan-ji", "panteón", "chapelle", "sagrado", "mística"),
    "gastronomy": ("cocina", "cena", "pujol", "quintonil", "gastronom", "food", "café", "wine", "mercado"),
    "panoramic-and-golden-hour": ("amanecer", "ocaso", "atardecer", "mirador", "horizonte", "sunrise", "sunset", "globo", "eiffel", "primrose"),
    "architecture-and-culture": ("opéra", "opera", "garnier", "cutty sark", "sena", "chinampas", "xochimilco", "coyoacán"),
}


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
    explicit = str(itinerary.get("lang") or itinerary.get("language") or "").strip().lower()
    if explicit.startswith("pt"):
        return "pt"
    if explicit.startswith("en"):
        return "en"
    if explicit.startswith("es"):
        return "es"
    blob = " ".join(
        [
            str(itinerary.get("title") or ""),
            str(itinerary.get("summary") or ""),
            json.dumps(itinerary.get("days") or [], ensure_ascii=False)[:400],
        ]
    ).lower()
    if "/pt-br/" in blob or "expedição" in blob or "maravilhas" in blob or "dia 1" in blob:
        return "pt"
    if "/en/" in blob or "day 1" in blob or "contemplative" in blob:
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


def extract_destinations(primary_city: str, title: str, clean_days: list[dict[str, Any]]) -> list[str]:
    found: list[str] = []
    primary_clean = primary_city.replace("\ufffd", "é").strip()
    primary_low = primary_clean.lower()

    primary_canonical = None
    for canon, aliases in KNOWN_DESTINATIONS.items():
        if primary_low == canon.lower() or any(a == primary_low for a in aliases):
            primary_canonical = canon
            break
    if primary_canonical:
        found.append(primary_canonical)

    corpus = " ".join(
        [primary_clean, title]
        + [d["day_title"] for d in clean_days]
        + [s["title"] for d in clean_days for s in d["stops"]]
    ).lower()
    for phrase in FALSE_FRIEND_PHRASES:
        corpus = corpus.replace(phrase, " ")

    for canon, aliases in KNOWN_DESTINATIONS.items():
        if canon in found:
            continue
        if any(re.search(r"\b" + re.escape(alias) + r"\b", corpus) for alias in aliases):
            found.append(canon)

    if not found:
        found.append(primary_clean)
    return found


def extract_interests(title: str, clean_days: list[dict[str, Any]]) -> list[str]:
    corpus = " ".join(
        [title]
        + [d["day_title"] for d in clean_days]
        + [s["title"] for d in clean_days for s in d["stops"]]
    ).lower()
    tags = ["contemplative-travel", "slow-travel"]
    for tag, keywords in INTEREST_KEYWORDS.items():
        if any(k in corpus for k in keywords):
            tags.append(tag)
    return sorted(set(tags))


def infer_pacing(duration_days: int, total_stops: int) -> str:
    ratio = total_stops / max(1, duration_days)
    if ratio <= 2.0:
        return "slow-immersion"
    if ratio <= 3.5:
        return "contemplative-balanced"
    return "rich-exploration"


def build_narrative_overview(
    destinations: list[str],
    duration_days: int,
    clean_days: list[dict[str, Any]],
    interests: list[str],
    pacing: str,
    lang: str,
) -> str:
    dest_str = ", ".join(destinations)
    sample_stops = [s["title"] for d in clean_days for s in d["stops"]][:4]
    stops_str = "; ".join(sample_stops)
    theme_labels = [t.replace("-", " ") for t in interests if t not in {"contemplative-travel", "slow-travel"}][:3]
    themes_str = ", ".join(theme_labels) if theme_labels else "cultural heritage and quiet pauses"

    if lang == "es":
        return (
            f"Itinerario contemplativo de {duration_days} día(s) en {dest_str} con ritmo {pacing}. "
            f"Incluye paradas curadas como {stops_str}. "
            f"Enfocado en {themes_str}, priorizando franjas de menor saturación y pausas serenas."
        )
    if lang == "pt":
        return (
            f"Roteiro contemplativo de {duration_days} dia(s) em {dest_str} com ritmo {pacing}. "
            f"Inclui paradas curadas como {stops_str}. "
            f"Focado em {themes_str}, priorizando horários de menor lotação e pausas serenas."
        )
    return (
        f"{duration_days}-day contemplative itinerary covering {dest_str} at a {pacing} pace. "
        f"Features curated stops including {stops_str}. "
        f"Designed around {themes_str}, prioritizing lower-density time windows and restorative pauses."
    )


def sanitize_itinerary(raw: dict[str, Any]) -> dict[str, Any] | None:
    if raw.get("is_community") is False:
        return None

    raw_token_check = str(raw.get("share_token") or "").strip()
    if raw_token_check in EXCLUDED_TEST_TOKENS:
        return None

    raw_blob_check = str(raw.get("title") or "") + " " + json.dumps(raw.get("days") or [], ensure_ascii=False)
    if PLACEHOLDER_STOP_RE.search(raw_blob_check):
        return None

    title = strip_pii(raw.get("title"), 180)
    city = strip_pii(raw.get("city") or raw.get("destination"), 80)
    if not title or not city or TEST_TITLE_RE.search(title):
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
    destinations = extract_destinations(city, title, clean_days)
    interests = extract_interests(title, clean_days)
    pacing = infer_pacing(len(clean_days), total_stops)
    narrative = build_narrative_overview(destinations, len(clean_days), clean_days, interests, pacing, lang)

    stable_seed = f"{city.lower()}|{title.lower()}|{len(clean_days)}|{total_stops}"
    record_id = "sj-route-" + hashlib.sha256(stable_seed.encode("utf-8")).hexdigest()[:12]

    sis_raw = raw.get("sisScore")
    decibels_raw = raw.get("avgDecibels")
    try:
        sis_val = round(float(sis_raw), 2) if sis_raw is not None else None
    except (ValueError, TypeError):
        sis_val = None
    try:
        db_val = round(float(decibels_raw), 1) if decibels_raw is not None else None
    except (ValueError, TypeError):
        db_val = None
    # Strip legacy WP endpoint constant fallback (9.2 / 38.0) when no real measurement exists
    if sis_val == 9.2 and db_val == 38.0:
        sis_score, avg_db = None, None
    else:
        sis_score = sis_val if (sis_val is not None and sis_val > 0) else None
        avg_db = db_val if (db_val is not None and db_val > 0) else None

    route_base = {
        "es": "https://spacejourney.app/ruta/",
        "en": "https://spacejourney.app/en/my-travel-route/",
        "pt": "https://spacejourney.app/pt-br/minha-rota-de-viagem/",
    }[lang]
    planner_base = {
        "es": "https://spacejourney.app/planificador-de-viajes/",
        "en": "https://spacejourney.app/en/itinerary-planner/",
        "pt": "https://spacejourney.app/pt-br/planejador-de-viagens/",
    }[lang]

    raw_token = str(raw.get("share_token") or "").strip()
    if raw_token and SAFE_TOKEN_RE.match(raw_token):
        public_itinerary_url = f"{route_base}?trip={raw_token}"
    else:
        public_itinerary_url = planner_base

    source_channel = str(raw.get("source") or "community").strip().lower()
    if source_channel not in {"community", "sync_trip", "editorial"}:
        source_channel = "community"

    return {
        "record_id": record_id,
        "schema_org_type": "TouristTrip",
        "source_channel": source_channel,
        "title": title,
        "primary_destination": destinations[0],
        "destinations": destinations,
        "is_multi_destination": len(destinations) > 1,
        "city_slug": city_slug(destinations[0]),
        "language": lang,
        "duration_days": len(clean_days),
        "total_curated_stops": total_stops,
        "pacing_profile": pacing,
        "interests": interests,
        "sis_score": sis_score,
        "avg_acoustic_db": avg_db,
        "narrative_overview": narrative,
        "summary": strip_pii(raw.get("summary"), 320) or narrative[:320],
        "public_itinerary_url": public_itinerary_url,
        "canonical_source_url": planner_base,
        "license": "CC-BY-4.0",
        "standard_reference": "https://doi.org/10.5281/zenodo.22756473",
        "days": clean_days,
    }


def fetch_raw_itineraries() -> tuple[str, list[dict[str, Any]]]:
    for candidate_url in (OPEN_INDEX_API, COMMUNITY_API):
        for attempt in range(1, 4):
            try:
                req = urllib.request.Request(
                    candidate_url,
                    headers={
                        "User-Agent": "Mozilla/5.0 (compatible; SpaceJourneyOpenData/2.3; +https://spacejourney.app)",
                        "Accept": "application/json",
                        "Accept-Encoding": "gzip",
                    },
                )
                with urllib.request.urlopen(req, timeout=45) as resp:
                    raw_bytes = resp.read()
                    if resp.headers.get("Content-Encoding", "").lower() == "gzip" or raw_bytes[:2] == b"\x1f\x8b":
                        raw_bytes = gzip.decompress(raw_bytes)
                    payload = json.loads(raw_bytes.decode("utf-8"))
                if isinstance(payload, list) and payload:
                    return candidate_url, payload
                if isinstance(payload, dict):
                    items = payload.get("itineraries") or payload.get("items") or []
                    if items:
                        return candidate_url, items
            except Exception as exc:
                print(f"[warn] {candidate_url} attempt {attempt} failed: {exc}", file=sys.stderr)
                if attempt < 3:
                    time.sleep(3 * attempt)
    return COMMUNITY_API, []


def write_outputs(source_url: str, records: list[dict[str, Any]]) -> dict[str, Any]:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    records = sorted(records, key=lambda r: r["record_id"])

    jsonl_path = DATA_DIR / "public_itineraries.jsonl"
    with jsonl_path.open("w", encoding="utf-8", newline="\n") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    csv_path = DATA_DIR / "public_itineraries.csv"
    fieldnames = [
        "record_id",
        "schema_org_type",
        "source_channel",
        "title",
        "primary_destination",
        "destinations",
        "is_multi_destination",
        "city_slug",
        "language",
        "duration_days",
        "total_curated_stops",
        "pacing_profile",
        "interests",
        "sis_score",
        "avg_acoustic_db",
        "narrative_overview",
        "public_itinerary_url",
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
                    "schema_org_type": rec["schema_org_type"],
                    "source_channel": rec["source_channel"],
                    "title": rec["title"],
                    "primary_destination": rec["primary_destination"],
                    "destinations": ", ".join(rec["destinations"]),
                    "is_multi_destination": rec["is_multi_destination"],
                    "city_slug": rec["city_slug"],
                    "language": rec["language"],
                    "duration_days": rec["duration_days"],
                    "total_curated_stops": rec["total_curated_stops"],
                    "pacing_profile": rec["pacing_profile"],
                    "interests": ", ".join(rec["interests"]),
                    "sis_score": rec["sis_score"],
                    "avg_acoustic_db": rec["avg_acoustic_db"],
                    "narrative_overview": rec["narrative_overview"],
                    "public_itinerary_url": rec["public_itinerary_url"],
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

    all_dests = sorted({d for r in records for d in r["destinations"]})
    manifest = {
        "dataset": "spacejourney/sensory-public-itineraries",
        "schema_version": "2.0.0",
        "source_endpoint": source_url,
        "record_count": len(records),
        "destinations": all_dests,
        "multi_destination_count": sum(1 for r in records if r["is_multi_destination"]),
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
    source_url, raw_items = fetch_raw_itineraries()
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

    manifest = write_outputs(source_url, cleaned)
    print(json.dumps(manifest, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

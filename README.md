---
license: cc-by-4.0
task_categories:
  - text-generation
  - tabular-classification
language:
  - es
  - en
  - pt
  - de
  - tr
  - it
  - zh
tags:
  - contemplative-tourism
  - slow-travel
  - sensory-impact-score
  - solarpunk
  - urban-wellbeing
  - soundscapes
  - travel-itineraries
pretty_name: Space Journey — Public Contemplative Itineraries & Sensory Earth Soundscapes
configs:
  - config_name: public_itineraries
    data_files:
      - split: train
        path: data/public_itineraries.jsonl
  - config_name: sensory_earth_soundscapes
    data_files:
      - split: train
        path: data/sensory_earth_soundscapes.jsonl
---

# Space Journey — Public Contemplative Itineraries & Sensory Earth Soundscapes

[![Live Itinerary Planner](https://img.shields.io/badge/Live%20Planner-spacejourney.app-10B981?style=flat-square)](https://spacejourney.app/en/itinerary-planner/)
[![Sensory Earth 3D](https://img.shields.io/badge/Sensory%20Earth-3D%20Portal-059669?style=flat-square)](https://spacejourney.app/earth/)
[![Zenodo DOI](https://img.shields.io/badge/Zenodo%20DOI-10.5281%2Fzenodo.22756472-E8C57D?style=flat-square)](https://doi.org/10.5281/zenodo.22756472)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg?style=flat-square)](https://creativecommons.org/licenses/by/4.0/)

Open-access, privacy-sanitized dataset of **public contemplative travel itineraries** and **Sensory Earth territorial soundscapes** published by **[Space Journey](https://spacejourney.app)**, automatically synchronized on a weekly cadence.

## What Is Inside

1. **`data/public_itineraries.jsonl` & `.csv` (`public_itineraries`):**
   - Anonymized, publicly shared multi-day contemplative routes (Spanish, English, Portuguese).
   - Structured day-by-day human pacing (`morning`, `afternoon`, `night`), curated stops, Sensory Impact Score (SIS) benchmarks, acoustic reference levels, and canonical links to Space Journey experiences.
   - Zero PII, zero private user identifiers, and zero commercial/affiliate URLs (enforced by automated tests on every weekly sync).
2. **`data/sensory_earth_soundscapes.jsonl` & `.csv` (`sensory_earth_soundscapes`):**
   - Curated global territorial radio & acoustic atmosphere directory powering [Sensory Earth](https://spacejourney.app/earth/) across 227 countries and territories in 7 interface languages (Spanish, English, Portuguese, German, Turkish, Italian, Chinese), tagged by country ISO code and sensory vibe (`calm`, `pulse`, `roots`).

## Quick Load (Python / Hugging Face Datasets)

```python
from datasets import load_dataset

itineraries = load_dataset("spacejourney/sensory-public-itineraries", "public_itineraries")
soundscapes = load_dataset("spacejourney/sensory-public-itineraries", "sensory_earth_soundscapes")
```

## Live Interactive Tools (Space Journey)

- **Sensory Itinerary Planner:** [English](https://spacejourney.app/en/itinerary-planner/) · [Español](https://spacejourney.app/planificador-de-viajes/) · [Português](https://spacejourney.app/pt-br/planejador-de-viagens/)
- **Sensory Earth (3D Audio & Atmosphere Globe — Free, 7 Languages):** [Global](https://spacejourney.app/earth/) · [ES](https://spacejourney.app/earth/?lang=es) · [EN](https://spacejourney.app/earth/?lang=en) · [PT-BR](https://spacejourney.app/earth/?lang=pt) · [DE](https://spacejourney.app/earth/?lang=de) · [TR](https://spacejourney.app/earth/?lang=tr) · [IT](https://spacejourney.app/earth/?lang=it) · [ZH](https://spacejourney.app/earth/?lang=zh)
- **Space Journey Ultra (90-Day Complimentary Access · No Card):** [Español](https://spacejourney.app/invitacion-ultra/) · [English](https://spacejourney.app/en/ultra-invitation/) · [Português](https://spacejourney.app/pt-br/convite-ultra/) — plus 276 open-access experience guides (98% Libre/Secreta across 6 cities in ES, EN, PT-BR).
- **Sensory Impact Score (SIS) Open Standard:** [https://spacejourney.app/standards/sensory-impact-score/](https://spacejourney.app/standards/sensory-impact-score/)
- **Open MCP Interoperability:** Vendor-agnostic endpoint (`https://space-journey-engine.spacelab-mcp.workers.dev/mcp`) usable from local Python/`stdio`, OpenWebUI, Ollama, and hosted directories ([Claude](https://claude.ai/directory/space-journey-contemplative-travel-sensory-havens), [ChatGPT](https://chatgpt.com/plugins/plugin_asdk_app_6ae814b9ec6c81919fcabd2a5a369e93)).

## Automated Weekly Cadence

This repository runs `.github/workflows/weekly-sync.yml` every Sunday at 15:00 UTC:
1. Fetches publicly shared community itineraries from `spacejourney.app`.
2. Strips any personal identifiers and commercial/affiliate links.
3. Validates schema and privacy guarantees via `tests/test_pipeline.py`.
4. Commits deterministic updates to GitHub and mirrors the validated dataset to Hugging Face Hub.

## Citation

```bibtex
@dataset{spacejourney_public_itineraries_2026,
  author       = {Space Journey Research Lab and Duque Romero, Daniel Adolfo},
  title        = {Space Journey: Public Contemplative Itineraries and Sensory Earth Soundscapes},
  year         = {2026},
  publisher    = {Hugging Face and GitHub},
  url          = {https://spacejourney.app},
  note         = {Aligned with Sensory Impact Score (SIS) Concept DOI: 10.5281/zenodo.22756472}
}
```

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
[![Roma Atlas 3D](https://img.shields.io/badge/Roma%20Atlas-3D%20Tour-E8C57D?style=flat-square)](https://spacejourney.app/play/roma-atlas/)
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

## Live Interactive Tools & Country Soundscape Guides (Space Journey)

- **Sensory Earth (3D Audio & Atmosphere Globe — Free, 7 Languages):** [Global](https://spacejourney.app/earth/) · [ES](https://spacejourney.app/earth/?lang=es) · [EN](https://spacejourney.app/earth/?lang=en) · [PT-BR](https://spacejourney.app/earth/?lang=pt) · [DE](https://spacejourney.app/earth/?lang=de) · [TR](https://spacejourney.app/earth/?lang=tr) · [IT](https://spacejourney.app/earth/?lang=it) · [ZH](https://spacejourney.app/earth/?lang=zh)
- **Country Soundscape & Cultural Heritage Pages (38 Live Pages, Wikidata-Grounded):**
  - **Trilingual Flagships (ES · EN · PT-BR):** [Italy](https://spacejourney.app/earth/en/italy/) ([ES](https://spacejourney.app/earth/italia/) · [PT](https://spacejourney.app/earth/pt-br/italia/)) · [Colombia](https://spacejourney.app/earth/en/colombia/) ([ES](https://spacejourney.app/earth/colombia/) · [PT](https://spacejourney.app/earth/pt-br/colombia/)) · [Spain](https://spacejourney.app/earth/en/spain/) ([ES](https://spacejourney.app/earth/espana/) · [PT](https://spacejourney.app/earth/pt-br/espanha/)) · [Mexico](https://spacejourney.app/earth/en/mexico/) ([ES](https://spacejourney.app/earth/mexico/) · [PT](https://spacejourney.app/earth/pt-br/mexico/)) · [Brazil](https://spacejourney.app/earth/en/brazil/) ([ES](https://spacejourney.app/earth/brasil/) · [PT](https://spacejourney.app/earth/pt-br/brasil/)) · [United States](https://spacejourney.app/earth/en/united-states/) ([ES](https://spacejourney.app/earth/estados-unidos/) · [PT](https://spacejourney.app/earth/pt-br/estados-unidos/))
  - **Expanded Spanish Editions (20 Countries):** Argentina, Bolivia, Cabo Verde, Canadá, Chile, China, Corea del Sur, Costa Rica, Cuba, Ecuador, Egipto, Francia, Guatemala, India, Marruecos, Perú, Portugal, Puerto Rico, Tailandia, Venezuela — full XML index at [`sitemap-paises.xml`](https://spacejourney.app/earth/sitemap-paises.xml).
- **The Sensory Atlas: Rome 3D (Interactive 3-Chapter Journey):** [spacejourney.app/play/roma-atlas/](https://spacejourney.app/play/roma-atlas/) — Colosseum, Roman Forum & Pantheon in 3D with 51 trilingual narrations (`ES/EN/PT`) and 9 original Solarpunk watercolors.
- **Sensory Itinerary Planner:** [English](https://spacejourney.app/en/itinerary-planner/) · [Español](https://spacejourney.app/planificador-de-viajes/) · [Português](https://spacejourney.app/pt-br/planejador-de-viagens/)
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

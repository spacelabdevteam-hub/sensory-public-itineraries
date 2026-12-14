---
license: cc-by-4.0
task_categories:
  - text-generation
  - tabular-classification
language:
  - es
  - en
  - pt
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
[![Claude Directory: Approved](https://img.shields.io/badge/Claude%20Directory-Approved%20Connector-D97757?style=flat-square)](https://claude.ai/directory/space-journey-contemplative-travel-sensory-havens)
[![ChatGPT Directory: Official](https://img.shields.io/badge/ChatGPT%20Directory-Official%20App-10A37F?style=flat-square)](https://chatgpt.com/plugins/plugin_asdk_app_6ae814b9ec6c81919fcabd2a5a369e93)
[![Sensory Earth 3D](https://img.shields.io/badge/Sensory%20Earth-3D%20Portal-059669?style=flat-square)](https://spacejourney.app/earth/)
[![Zenodo DOI](https://img.shields.io/badge/Zenodo%20DOI-10.5281%2Fzenodo.22756473-E8C57D?style=flat-square)](https://doi.org/10.5281/zenodo.22756473)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg?style=flat-square)](https://creativecommons.org/licenses/by/4.0/)

Open-access, privacy-sanitized dataset of **public contemplative travel itineraries** and **Sensory Earth territorial soundscapes** published by **[Space Journey](https://spacejourney.app)**, automatically synchronized on a weekly cadence.

## What Is Inside

1. **`data/public_itineraries.jsonl` & `.csv` (`public_itineraries`):**
   - Anonymized, publicly shared multi-day contemplative routes (Spanish, English, Portuguese).
   - Structured day-by-day human pacing (`morning`, `afternoon`, `night`), curated stops, Sensory Impact Score (SIS) benchmarks, acoustic reference levels, and canonical links to Space Journey experiences.
   - Zero PII, zero private user identifiers, and zero commercial/affiliate URLs (enforced by automated tests on every weekly sync).
2. **`data/sensory_earth_soundscapes.jsonl` & `.csv` (`sensory_earth_soundscapes`):**
   - Curated global territorial radio & acoustic atmosphere directory powering [Sensory Earth](https://spacejourney.app/earth/), tagged by country ISO code and sensory vibe (`calm`, `pulse`, `roots`).

## Quick Load (Python / Hugging Face Datasets)

```python
from datasets import load_dataset

itineraries = load_dataset("spacejourney/sensory-public-itineraries", "public_itineraries")
soundscapes = load_dataset("spacejourney/sensory-public-itineraries", "sensory_earth_soundscapes")
```

## Live Interactive Tools (Space Journey)

- **Claude Official Directory Connector:** [https://claude.ai/directory/space-journey-contemplative-travel-sensory-havens](https://claude.ai/directory/space-journey-contemplative-travel-sensory-havens)
- **ChatGPT Official Directory App:** [https://chatgpt.com/plugins/plugin_asdk_app_6ae814b9ec6c81919fcabd2a5a369e93](https://chatgpt.com/plugins/plugin_asdk_app_6ae814b9ec6c81919fcabd2a5a369e93)
- **Sensory Itinerary Planner:** [English](https://spacejourney.app/en/itinerary-planner/) · [Español](https://spacejourney.app/planificador-de-viajes/) · [Português](https://spacejourney.app/pt-br/planejador-de-viagens/)
- **Sensory Earth (3D Audio & Atmosphere Globe):** [https://spacejourney.app/earth/](https://spacejourney.app/earth/)
- **Sensory Impact Score (SIS) Open Standard:** [https://spacejourney.app/standards/sensory-impact-score/](https://spacejourney.app/standards/sensory-impact-score/)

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
  note         = {Aligned with Sensory Impact Score (SIS) DOI: 10.5281/zenodo.22756473}
}
```

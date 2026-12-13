#!/usr/bin/env python3
"""
Push validated Space Journey open-data snapshots to Hugging Face Hub.
Uses HF_TOKEN environment variable (in GitHub Actions) or local cached HF login.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from huggingface_hub import HfApi

REPO_ID = os.environ.get("HF_DATASET_REPO", "spacejourney/sensory-public-itineraries")
ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    token = (
        os.environ.get("HF_TOKEN")
        or os.environ.get("HUGGINGFACE_TOKEN")
        or os.environ.get("HUGGING_FACE_HUB_TOKEN")
        or None
    )
    api = HfApi(token=token)
    me = api.whoami()
    print(f"Authenticated on Hugging Face as: {me.get('name')}")

    api.create_repo(repo_id=REPO_ID, repo_type="dataset", exist_ok=True, private=False)

    api.upload_folder(
        folder_path=str(ROOT / "data"),
        path_in_repo="data",
        repo_id=REPO_ID,
        repo_type="dataset",
        commit_message="Automated weekly sync: public contemplative itineraries & Sensory Earth soundscapes",
    )
    api.upload_file(
        path_or_fileobj=str(ROOT / "README.md"),
        path_in_repo="README.md",
        repo_id=REPO_ID,
        repo_type="dataset",
        commit_message="Update dataset card README",
    )
    print(f"Successfully synced dataset to https://huggingface.co/datasets/{REPO_ID}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Download Kaggle datasets and competitions with the official Kaggle API.

Credentials come from KAGGLE_USERNAME / KAGGLE_KEY (CI secrets) or ~/.kaggle/kaggle.json.
Datasets are never committed to the repository (see .gitignore).
"""

from __future__ import annotations

import zipfile
from pathlib import Path


def download(
    slug: str, dest: Path, competition: bool = False
) -> Path:  # pragma: no cover - network
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
    except ImportError as exc:
        raise RuntimeError("install the data extras first: uv sync --group data") from exc
    api = KaggleApi()
    api.authenticate()
    dest.mkdir(parents=True, exist_ok=True)
    if competition:
        api.competition_download_files(slug, path=str(dest), quiet=False)
        for archive in dest.glob("*.zip"):
            with zipfile.ZipFile(archive) as zf:
                zf.extractall(dest)
    else:
        api.dataset_download_files(slug, path=str(dest), unzip=True, quiet=False)
    return dest

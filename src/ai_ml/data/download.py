# src/ai_ml/data/download.py
import shutil
from pathlib import Path

import kagglehub


def download():
    path = Path(kagglehub.dataset_download("tmdb/tmdb-movie-metadata"))
    print("Path to dataset files:", path)

    raw = Path("data/raw")
    raw.mkdir(parents=True, exist_ok=True)

    for name in ["tmdb_5000_movies.csv", "tmdb_5000_credits.csv"]:
        shutil.copy(path / name, raw / name)
        print("Saved", raw / name)


if __name__ == "__main__":
    download()
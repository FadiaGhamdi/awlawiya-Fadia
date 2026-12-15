import os
from pathlib import Path
from dataclasses import dataclass

DEFAULT = Path(__file__).resolve().parents[1] / "model" / "delivery.json"


@dataclass(frozen=True)
class Settings:
    threshold: float
    path: Path


def read_settings() -> Settings:
    msg = "PRIORITY_THRESHOLD must be a number between 0 and 1 inclusive"
    try:
        threshold = float(os.getenv("PRIORITY_THRESHOLD", "0.70"))
    except ValueError as exc:
        raise ValueError(msg) from exc
    if not 0 <= threshold <= 1:
        raise ValueError(msg)
    return Settings(threshold, Path(os.getenv("MODEL_PATH", str(DEFAULT))))

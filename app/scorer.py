import math
from pathlib import Path
from pydantic import BaseModel, ConfigDict, Field
from typing import Literal


def features(hours: float, attempts: int, alternative: bool) -> tuple[float, ...]:
    return (1.0, hours / 24, float(attempts), float(not alternative))


def logistic(x: float) -> float:
    return 1 / (1 + math.exp(-max(-60, min(60, x))))


class DeliveryModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)
    version: str = Field(pattern=r"^[A-Za-z0-9_.-]+$")
    schema_id: Literal["bias-days-attempts-noalt-v1"]
    weights: tuple[float, float, float, float]

    def score(self, hours: float, attempts: int, alternative: bool) -> float:
        x = features(hours, attempts, alternative)
        return logistic(sum(a * b for a, b in zip(self.weights, x, strict=True)))


def load(path: Path) -> DeliveryModel:
    return DeliveryModel.model_validate_json(path.read_bytes())

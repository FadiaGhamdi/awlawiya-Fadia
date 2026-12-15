"""Keep the shift policy independent from model training."""

from typing import Literal


def decide(score: float, threshold: float) -> Literal["high", "normal"]:
    if not 0 <= threshold <= 1 or not 0 <= score <= 1:
        raise ValueError("Score and threshold must be between 0 and 1")
    return "high" if score >= threshold else "normal"

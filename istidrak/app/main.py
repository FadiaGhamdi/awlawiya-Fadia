from contextlib import asynccontextmanager
from collections.abc import AsyncIterator
from typing import Literal
import logging
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from app.config import read_settings
from app.policy import decide
from app.scorer import DeliveryModel, load


class Report(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", allow_inf_nan=False)
    delay_hours: float = Field(ge=0, le=168)
    failed_delivery_attempts: int = Field(ge=0, le=10)
    alternative_available: bool


class Result(BaseModel):
    priority: Literal["normal", "high"]
    score: float = Field(ge=0, le=1)
    model_version: str
    threshold_used: float = Field(ge=0, le=1)


def create_app() -> FastAPI:
    config = read_settings()
    current: DeliveryModel | None = None

    @asynccontextmanager
    async def startup(_: FastAPI) -> AsyncIterator[None]:
        nonlocal current
        try:
            current = load(config.path)
        except (OSError, ValueError):
            logging.getLogger(__name__).warning("Model unavailable at %s", config.path)
        try:
            yield
        finally:
            current = None

    service = FastAPI(title="Istidrak", lifespan=startup)

    def require_model() -> DeliveryModel:
        if current is None:
            raise HTTPException(503, "Delivery model unavailable")
        return current

    @service.get("/health")
    def health() -> dict[str, str]:
        return {"status": "alive"}

    @service.get("/ready", responses={503: {"description": "Unavailable"}})
    def ready() -> dict[str, str]:
        return {"status": "ready", "model_version": require_model().version}

    @service.post("/v1/predict", responses={503: {"description": "Unavailable"}})
    def triage(report: Report) -> Result:
        model = require_model()
        score = model.score(
            report.delay_hours, report.failed_delivery_attempts, report.alternative_available
        )
        return Result(
            priority=decide(score, config.threshold),
            score=score,
            model_version=model.version,
            threshold_used=config.threshold,
        )

    return service


app = create_app()

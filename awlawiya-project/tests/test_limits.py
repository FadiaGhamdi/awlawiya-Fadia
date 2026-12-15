"""Check request boundaries and invalid model weights."""

import json

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.model_adapter import load_model
from app.settings import DEFAULT_MODEL


@pytest.mark.parametrize(
    "hours, count, expected", [(0, 0, 200), (720, 30, 200), (721, 0, 422), (1, 31, 422)]
)
def test_limits(hours, count, expected):
    ticket = {"hours_open": hours, "followups": count, "service_interrupted": False}
    with TestClient(create_app()) as client:
        assert client.post("/v1/predict", json=ticket).status_code == expected


@pytest.mark.parametrize("weights", [[1, 2], [True, 1, 2], [1001, 1, 2]])
def test_invalid_weights(tmp_path, weights):
    data = json.loads(DEFAULT_MODEL.read_text())
    data["weights"] = weights
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError):
        load_model(path)

import pytest
from fastapi.testclient import TestClient
from app.main import create_app
from app.policy import decide
from app.config import DEFAULT
from app.scorer import load

sample = {"delay_hours": 24.0, "failed_delivery_attempts": 2, "alternative_available": False}
url = "/v1/predict"


@pytest.fixture(autouse=True)
def clean(monkeypatch):
    for k in ["PRIORITY_THRESHOLD", "MODEL_PATH"]:
        monkeypatch.delenv(k, raising=False)


@pytest.mark.parametrize(
    "score,cut,expected",
    [
        (0.6, 0.7, "normal"),
        (0.6, 0.5, "high"),
        (0.7, 0.7, "high"),
        (0, 0, "high"),
        (1, 1, "high"),
    ],
)
def test_rule(score, cut, expected):
    assert decide(score, cut) == expected


@pytest.mark.parametrize("value", ["1.20", "-0.01", "abc", "nan", "inf", ""])
def test_bad_config(monkeypatch, value):
    monkeypatch.setenv("PRIORITY_THRESHOLD", value)
    with pytest.raises(ValueError, match="PRIORITY_THRESHOLD"):
        create_app()


def test_same_report(monkeypatch):
    results = []
    for cut, expected in [(0.7, "normal"), (0.5, "high")]:
        if cut != 0.7:
            monkeypatch.setenv("PRIORITY_THRESHOLD", str(cut))
        with TestClient(create_app()) as client:
            assert client.get("/health").status_code == 200
            ready = client.get("/ready")
            assert ready.status_code == 200
            r = client.post(url, json=sample)
            assert r.status_code == 200
            body = r.json()
            assert set(body) == {"priority", "score", "model_version", "threshold_used"}
            assert body["model_version"] == ready.json()["model_version"]
            assert body["threshold_used"] == cut
            assert body["priority"] == expected
            results.append(body["score"])
    assert 0.5 <= results[0] == results[1] < 0.7


@pytest.mark.parametrize(
    "change",
    [
        {"failed_delivery_attempts": 1.5},
        {"failed_delivery_attempts": True},
        {"failed_delivery_attempts": -1},
        {"failed_delivery_attempts": 11},
        {"delay_hours": -1},
        {"delay_hours": 169},
        {"delay_hours": "12"},
        {"alternative_available": 0},
        {"priority_label": "high"},
    ],
)
def test_invalid(change):
    with TestClient(create_app()) as client:
        assert client.post(url, json=sample | change).status_code == 422


@pytest.mark.parametrize("hours,attempts", [(0, 0), (168, 10), (4.25, 3)])
def test_bounds(hours, attempts):
    with TestClient(create_app()) as client:
        assert (
            client.post(
                url, json=sample | dict(delay_hours=hours, failed_delivery_attempts=attempts)
            ).status_code
            == 200
        )


@pytest.mark.parametrize("bad", [None, "{}", '{"weights":[0]}', "broken"])
def test_unavailable(tmp_path, bad, monkeypatch):
    p = tmp_path / "missing.json"
    if bad is not None:
        p.write_text(bad)
    monkeypatch.setenv("MODEL_PATH", str(p))
    with TestClient(create_app()) as c:
        assert c.get("/health").status_code == 200
        assert c.get("/ready").status_code == 503
        r = c.post(url, json=sample)
        assert r.status_code == 503 and "priority" not in r.json()
        assert c.post(url, json={}).status_code == 422


def test_saved_model():
    m = load(DEFAULT)
    assert m.score(24, 2, False) == pytest.approx(0.59241204, abs=1e-6)
    assert (
        0
        < m.score(1, 0, True)
        < m.score(24, 2, True)
        < m.score(24, 2, False)
        < m.score(72, 4, False)
        < 1
    )

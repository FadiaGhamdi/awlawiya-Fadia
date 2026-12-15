"""Test an actual HTTP endpoint with one fixed report."""

import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError

report = {"delay_hours": 24, "failed_delivery_attempts": 2, "alternative_available": False}


def probe(base, cut):
    def call(path, body=None):
        request = Request(
            base + path,
            data=json.dumps(body).encode() if body is not None else None,
            headers={"Content-Type": "application/json"},
        )
        try:
            with urlopen(request, timeout=5) as r:
                return r.status, json.load(r)
        except HTTPError as e:
            return e.code, json.load(e)

    status, ready = call("/ready")
    assert status == 200 and ready["status"] == "ready"
    code, result = call("/v1/predict", report)
    assert code == 200 and result["threshold_used"] == cut
    assert result["model_version"] == ready["model_version"]
    assert 0.5 <= result["score"] < 0.7
    assert result["priority"] == ("high" if result["score"] >= cut else "normal")
    error, _ = call("/v1/predict", report | {"failed_delivery_attempts": 2.5})
    assert error == 422
    return dict(request=report, ready=status, predict=code, invalid=error, response=result)

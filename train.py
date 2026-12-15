"""Recreate a fictional queue and fit a small logistic regression on the training file only."""

import csv
import random
import json
import hashlib
from pathlib import Path
from collections import Counter
from app.scorer import features, logistic, load
from app.policy import decide

fields = ["delay_hours", "failed_delivery_attempts", "alternative_available", "priority_label"]


def generate():
    rng = random.Random(204)
    rows = {}
    while len(rows) < 1000:
        h = round(min(168, rng.expovariate(1 / 31)), 2)
        n = min(10, int(rng.expovariate(1 / 2.3)))
        alt = rng.random() < 0.55
        risk = logistic(-3.4 + 0.045 * h + 0.76 * n + 1.15 * (not alt))
        rows[h, n, alt] = "high" if rng.random() < risk else "normal"
    items = list(rows.items())
    rng.shuffle(items)
    for name, part in [("train", items[:800]), ("test", items[800:])]:
        with open(f"data/{name}.csv", "w", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(fields)
            for (h, n, a), y in part:
                writer.writerow([h, n, str(a).lower(), y])


def read(name):
    with open(f"data/{name}.csv") as f:
        return [
            (
                (
                    float(r["delay_hours"]),
                    int(r["failed_delivery_attempts"]),
                    r["alternative_available"] == "true",
                ),
                r["priority_label"],
            )
            for r in csv.DictReader(f)
        ]


def main():
    for d in ["data", "model", "evidence"]:
        Path(d).mkdir(exist_ok=True)
    generate()
    training = read("train")
    xy = [(features(*x), int(y == "high")) for x, y in training]
    w = [0.0] * 4
    for _ in range(900):
        g = [0.0] * 4
        for x, y in xy:
            error = logistic(sum(a * b for a, b in zip(x, w, strict=True))) - y
            for j in range(4):
                g[j] += error * x[j]
        w = [a - 0.45 * b / len(xy) for a, b in zip(w, g, strict=True)]
    w = [round(a, 10) for a in w]
    version = "delivery-v1-" + hashlib.sha256(json.dumps(w).encode()).hexdigest()[:8]
    path = Path("model/delivery.json")
    path.write_text(
        json.dumps(
            dict(weights=w, version=version, schema_id="bias-days-attempts-noalt-v1"), indent=2
        )
        + "\n"
    )
    model = load(path)
    test = read("test")
    assert not {x for x, _ in training} & {x for x, _ in test}
    out = {
        "version": version,
        "training": dict(Counter(y for _, y in training)),
        "evaluation": dict(Counter(y for _, y in test)),
        "matrix_order": ["normal", "high"],
    }
    for threshold in (0.7, 0.5):
        matrix = [[0, 0], [0, 0]]
        for x, y in test:
            score = model.score(*x)
            label = decide(score, threshold)
            matrix[int(y == "high")][int(label == "high")] += 1
            if y == "high" and label == "normal" and threshold == 0.7:
                out.setdefault(
                    "example_miss", dict(inputs=x, score=score, actual=y, predicted=label)
                )
        out[str(threshold)] = matrix
    report = json.dumps(out, indent=2) + "\n"
    Path("evidence/evaluation.json").write_text(report)
    print(report)


if __name__ == "__main__":
    main()

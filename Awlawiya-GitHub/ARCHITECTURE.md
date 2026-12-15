# How a ticket becomes a priority

```mermaid
flowchart TD
    A[Ticket] --> B{Valid fields?}
    B -->|No| C[HTTP 422]
    B -->|Yes| D{Model loaded?}
    D -->|No| E[HTTP 503]
    D -->|Yes| F[Compute score]
    F --> G{Score at least 0.5?}
    G -->|Yes| H[High]
    G -->|No| I[Normal]
```

## Startup

[Settings](awlawiya-project/app/settings.py) resolves MODEL_PATH. [The model adapter](awlawiya-project/app/model_adapter.py) verifies the feature order, version and numeric parameters in [priority.json](awlawiya-project/model/priority.json). A loading error leaves the process alive so you can inspect it. Correct the file or path and restart the service to load the model again.

## Request handling

[FastAPI](awlawiya-project/app/main.py) validates the ticket and returns a versioned response. The adapter multiplies each feature by its coefficient, adds the intercept, bounds the result to ±60 and applies the sigmoid function. The [domain layer](awlawiya-project/app/domain.py) compares the raw score to 0.5 before rounding to six decimal places. It accepts any predictor implementing the same interface, so tests can supply exact boundary scores.

## Verification

| Question | Evidence |
| --- | --- |
| Does exactly 0.5 count as high? | tests/test_core.py |
| Does the API reject malformed tickets? | tests/test_api.py |
| What happens when a model file is broken? | tests/test_behavior.py |
| Are the field limits and weights checked? | tests/test_limits.py |
| Can another process reach both predictions? | scripts/smoke.py |

Compose runs the API and a short-lived smoke client from the same image. No database is required. The service does not store ticket history. Use synthetic requests only. This local demo has no authentication layer.

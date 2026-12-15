# Request flow

```mermaid
flowchart TD
    A[Report] --> B{Valid fields?}
    B -->|No| C[422]
    B -->|Yes| D{Model ready?}
    D -->|No| E[503]
    D -->|Yes| F[Logistic score]
    G[Startup settings] --> H[Load model JSON]
    H --> D
    G --> I[Compare score with cutoff]
    F --> I
    I --> J[200 with priority and evidence]
```

- **Startup** · app/config.py reads MODEL_PATH and PRIORITY_THRESHOLD. Invalid policy prevents startup. Missing model files allow health checks but block predictions. Recreate the service when the environment changes.
- **Transport** · app/main.py validates input and handles the model lifecycle, status codes and response schema.
- **Inference** · app/scorer.py loads versioned coefficients and applies a bounded sigmoid to the intercept and weighted features. No database or network call is required.
- **Decision** · app/policy.py compares the unrounded score with the active cutoff.
- **Release** · scripts/verify.py checks the ID of each running container image and includes the tested Git SHA in both rows. CI passes an image archive between runners. A pull request run can use a temporary merge SHA. Use a passing branch push run for the exact submitted branch commit.

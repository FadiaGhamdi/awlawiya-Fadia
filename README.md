# Istidrak | استدراك

**Which delivery report should an operations agent read first?** A parcel is a day late. Two delivery attempts have failed and there is no alternative. Under the regular policy this report waits in the normal queue. During early intervention the same report goes to the front. What changed was the shift policy.

Istidrak recommends a review queue. An operations agent makes the final decision. A supervisor selects the cutoff and an integration engineer can verify which policy the service actually used. Missing an urgent case can delay a recovery attempt. Flagging too many cases can crowd out the most urgent work.

[Colab notebook](Istidrak_FadiaGhamdi.ipynb) · [Architecture](ARCHITECTURE.md) · [Evaluation](evidence/evaluation.json) · [Local HTTP results](evidence/local-http.json) · [Review and submission](REVIEW.md) · [Windows Git guide](PUSH.md) · [SDAIA Academy on GitHub](https://github.com/SDAIAAcademy)


## Start with one report

Open the notebook in Google Colab, save a Drive copy and run from the first cell. Change the report in **Try a different delivery**. The notebook regenerates the service in a temporary directory and exports its code. The checked-in Python files are what CI runs. Download your edited notebook and copy the generated files into the branch if you make changes in Colab.

For Windows, open PowerShell at the repository root. Use Python 3.12. The saved model is ready for inference.

```powershell
py -3.12 -m venv .venv
$python = ".\.venv\Scripts\python.exe"
& $python -m pip install -r requirements-dev.txt
& $python -m pytest -q
& $python -m uvicorn app.main:app --host 127.0.0.1 --port 8091
```

In a second PowerShell window, send the example or use [the local API docs](http://127.0.0.1:8091/docs).

```powershell
Invoke-RestMethod http://127.0.0.1:8091/ready
$body = '{"delay_hours":24,"failed_delivery_attempts":2,"alternative_available":false}'
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8091/v1/predict -ContentType 'application/json' -Body $body
```

With default settings, the response is

```json
{
  "priority": "normal",
  "score": 0.5924120439976971,
  "model_version": "delivery-v1-c76e866e",
  "threshold_used": 0.7
}
```

| Route | Expected behavior |
| --- | --- |
| GET /health | 200 if the API can answer |
| GET /ready | 200 with model version, or 503 if the model is missing or malformed |
| POST /v1/predict | 200 for a valid report with a loaded model, 422 for invalid input, 503 for valid input without a model |

Send exactly three fields. Delay is a number from 0 through 168 hours, including fractions. Attempts must be an integer from 0 through 10. Availability must be a JSON boolean. A fractional attempt count such as 1.5 yields 422. The training label is never an input. Missing models never produce a fallback prediction.

## How we built the queue

[train.py](train.py) uses Python's random generator with seed 204. It samples delay from a capped exponential distribution with mean parameter 31 hours, failed attempts from a floored exponential with mean parameter 2.3, and an alternative with probability 0.55. The generator retains 1,000 distinct input triples. It samples a high label with probability sigmoid(−3.4 + 0.045 × hours + 0.76 × attempts + 1.15 × no alternative). These are fictional assumptions. There are no identifiers or post-triage outcomes.

After shuffling, the first 800 rows train a logistic regression by 900 full-batch gradient updates. The remaining 200 are evaluated separately. The label generator uses hours while the fitted model scales hours to days. The model version includes a hash of the fitted weights.

| Split | Normal | High | Total |
| --- | ---: | ---: | ---: |
| [Train](data/train.csv) | 462 | 338 | 800 |
| [Test](data/test.csv) | 115 | 85 | 200 |
| All | 577 | 423 | 1,000 |

### What the threshold costs

Each pair of rows is a confusion matrix. Rows show the reference queue and columns show the prediction.

| Threshold | Actual | Predicted normal | Predicted high |
| --- | --- | ---: | ---: |
| 0.70 | Normal | 107 | 8 |
| 0.70 | High | 41 | 44 |
| 0.50 | Normal | 97 | 18 |
| 0.50 | High | 23 | 62 |

Lowering the threshold sent 80 reports to early review instead of 52. The team caught 18 more urgent reports and reviewed 10 more routine reports. An example miss had 3.78 hours of delay, two failed attempts and no alternative. Its short delay kept the score near 0.347 despite the two failed attempts. The random label was high. Even the lower threshold missed it.

These results describe the synthetic generator. They cannot establish operational accuracy or the best cutoff for an actual delivery company. Validate with representative, authorized data before operational use.

## Repeat the checks

Stop Uvicorn with Ctrl+C. In the original PowerShell session at the branch root, the following commands regenerate the CSVs, model and evaluation, check code quality, run tests and record two local HTTP responses.

```powershell
& $python train.py
& $python -m ruff check app tests scripts train.py
& $python -m ruff format --check app tests scripts train.py
& $python -m mypy app
& $python -m pytest -q
& $python scripts/local.py
```

### Docker Compose and the final challenge

From a Git checkout with Docker Desktop running, use the same directory and Python variable. The container loads `/srv/model/delivery.json`. Configuration examples are in [.env.example](.env.example). For local Python leave MODEL_PATH unset. The image includes the fitted model and starts without training.

```powershell
docker compose build api
& $python scripts/verify.py
Get-Content .\evidence\compose.json
```

The verifier starts the same image twice using `--no-build --force-recreate`, waits for readiness, checks the running image ID and sends the identical report twice. It shuts down this Compose service afterward. If Docker is unavailable, use the GitHub workflow in [PUSH.md](PUSH.md).

| Setting | Local HTTP score | threshold_used | Queue |
| --- | ---: | ---: | --- |
| Regular | 0.592412 | 0.70 | normal |
| Early | 0.592412 | 0.50 | high |

**Why might the queue stay the same?** Check the returned threshold before interpreting the label. If it still reads 0.70, check the environment passed to Compose and recreate the container. If it reads 0.50 and the score is below 0.50 or at least 0.70, the label correctly stays the same. Only scores in [0.50, 0.70) switch. Equality counts as high. The unit tests use a controlled score of 0.60. The HTTP check uses the fitted model. An empty, nonnumeric, nonfinite or out-of-range threshold stops startup with a clear configuration error.

### Trial release and sources

[Istidrak trial](.github/workflows/istidrak.yml) checks Python quality and reproducibility, builds once, tests Compose and archives the image. A second runner loads the archive, compares image IDs and repeats both HTTP checks. Download the evidence while artifacts are available. The included local results have no Docker image ID. Complete the [review record](REVIEW.md) with real links after GitHub runs.

Based on Meaad Saad Al-Marri’s *Istidrak Challenge Guide*, English pages 10–18. The previous Awlawiya workshop informed the workflow. This project uses its own generated data, fitted model and delivery policy. OpenAI ChatGPT provided substantial assistance with design, implementation, documentation, tests and local verification. Review and adapt this work yourself, follow the instructor’s AI rules and retain the disclosure. No external dataset or third-party lab code is bundled.

Technical references · [FastAPI testing](https://fastapi.tiangolo.com/tutorial/testing/) · [Compose interpolation](https://docs.docker.com/compose/how-tos/environment-variables/variable-interpolation/) · [Workflow artifacts](https://docs.github.com/en/actions/using-workflows/storing-workflow-data-as-artifacts)

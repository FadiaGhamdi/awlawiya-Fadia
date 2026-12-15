# Awlawiya · Support ticket priority API

A support ticket has been open for 60 hours. The customer has followed up seven times and the service is still down. How should the queue handle it?

Awlawiya scores each ticket and returns **high** or **normal** priority. This workshop project uses a fixed logistic model with synthetic data to practice building, testing and packaging an API. Its scores have not been validated for real support decisions.

[Explore the notebook](Awlawiya_FadiaGhamdi.ipynb) · [Architecture](ARCHITECTURE.md) · [Review record](awlawiya-project/REVIEW.md) · [Original workshop](https://github.com/almiyead-rgb/awlawiya-ai-software-workshop) · [SDAIA Academy on GitHub](https://github.com/SDAIAAcademy)

## Start in Colab

1. Open [Google Colab](https://colab.research.google.com/) and upload `Awlawiya_FadiaGhamdi.ipynb`. Save a copy in Drive.
2. Choose **Runtime → Run all**. Setup creates a fresh temporary folder. The notebook installs the pinned packages there and runs the tests. No token or GPU is needed.
3. Find **Try your own ticket**. Set the age to 20 hours and follow-ups to zero. Switch `service_interrupted` from `False` to `True` and rerun the cell. The priority changes from normal to high.
4. Keep your edits inside the marked file cells. Download the notebook before ending the session. The last code cell also creates a ZIP of the service alone.

## Run the API on Windows

From the repository root in PowerShell, use Python 3.12 and a virtual environment.

```powershell
cd awlawiya-project
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open [Swagger UI](http://127.0.0.1:8000/docs), expand **POST /v1/predict**, select **Try it out** and submit this ticket.

```json
{"hours_open": 60, "followups": 7, "service_interrupted": true}
```

The service returns the label, score and model version.

```json
{"priority": "high", "score": 0.999781, "model_version": "synthetic-lr-v1"}
```

| Field | Accepted input |
| --- | --- |
| `hours_open` | Number from 0 through 720 |
| `followups` | Integer from 0 through 30 |
| `service_interrupted` | JSON boolean, either `true` or `false` |

All fields are required. Sending `"7"` as a string or including extra fields returns HTTP 422. A valid request returns 503 if the model failed to load. Check [health](http://127.0.0.1:8000/health) for a live process and [readiness](http://127.0.0.1:8000/ready) for a loaded model.

## Try Docker Compose

Stop the local server with Ctrl+C to free port 8000. Start Docker Desktop and run these commands inside `awlawiya-project`.

```powershell
docker compose build api
docker compose up -d --wait api
docker compose ps
docker compose run --rm --no-deps smoke
```

Look for both labels and the 422 check. The smoke container calls the API over the Compose network. Your browser uses the published loopback port. If the service stays unhealthy, run `docker compose logs api` and check the model path. The defaults work without an environment file. Set `API_PORT` in a local `.env` to change the host port. The example model path is for Docker only.

When you finish, run `docker compose down`.

## Keep Colab and GitHub in sync

This edition includes both the editable notebook and the generated service. The workflow uses the checked-in service after checking it against the marked notebook cells. It does not execute arbitrary notebook code.

Start with a clean checkout of [workshop/Fadia](https://github.com/FadiaGhamdi/awlawiya-Fadia/tree/workshop/Fadia). Run `git pull --ff-only` before editing. For the first import, extract the ZIP into the repository root, including the hidden `.github` folder. Compare existing files before replacing them. Save any local work first.

For later updates, save the edited notebook at `Awlawiya_FadiaGhamdi.ipynb`. From the repository root, run `python tools/sync.py`. If the notebook has the intended changes, run `python tools/sync.py --write` to replace the corresponding project files. This can overwrite direct edits, including the review record. Keep those edits in the notebook too.

```powershell
git status --short
git add README.md ARCHITECTURE.md .gitignore .github/workflows/awlawiya.yml Awlawiya_FadiaGhamdi.ipynb tools/sync.py
git add awlawiya-project/app/*.py awlawiya-project/model/priority.json awlawiya-project/tests/*.py awlawiya-project/scripts/smoke.py
git add awlawiya-project/Dockerfile awlawiya-project/.dockerignore awlawiya-project/.env.example awlawiya-project/compose.yaml awlawiya-project/requirements*.txt awlawiya-project/pyproject.toml awlawiya-project/REVIEW.md
git diff --cached --stat
```

Review the staged list for secrets, dependency folders and caches. Git ignores new cache files, but previously tracked files stay tracked. Once the list looks right, commit and push.

```powershell
git commit -m "Document Awlawiya and add Docker, tests and release checks"
git push origin workshop/Fadia
```

## Verify a release

Open **Actions → Awlawiya checks** and match the run to your commit. Pushes to main and workshop/Fadia and pull requests run the tests, formatting, type checks and Docker checks.

Publication is optional. Once the workflow is on the default branch, an authorized maintainer can select **Run workflow**, choose the reviewed branch and enable publication. This requires permission to write GitHub Packages. The workflow transfers the tested image, pushes it to GitHub Container Registry and pulls its digest on a fresh runner for a second HTTP check. This staging container lasts only for the job.

Record the run links, reviewer feedback and digest in the [review record](awlawiya-project/REVIEW.md). Check the reviewer can access the package before submission.

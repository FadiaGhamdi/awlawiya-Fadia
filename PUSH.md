# Contributing to Istidrak

Open PowerShell at the repository root. The project lives on istidrak/Fadia.
Use a fresh feature branch for each change.

```powershell
git switch istidrak/Fadia
git pull --ff-only origin istidrak/Fadia
git switch -c feature/triage-update
```

Edit the source files, run the checks in README.md and review git status.
Stage the specific changed paths before committing.

```powershell
git --no-pager diff --cached --stat
git commit -m "Update delivery triage"
git push -u origin feature/triage-update
```

Open a pull request with base istidrak/Fadia and compare feature/triage-update.
Keep workshop/Fadia separate. Verify both Istidrak trial jobs and complete REVIEW.md.

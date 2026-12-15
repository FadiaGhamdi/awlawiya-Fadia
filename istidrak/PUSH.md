# Publish Istidrak from Windows PowerShell

This package adds only `istidrak/` and `.github/workflows/istidrak.yml` to your existing repository. It leaves the Awlawiya README and notebook alone. Keep the original zip in Downloads. Each block assumes the previous block succeeded. If Git reports an error, stop before the next step.

## 1. Start with a clean copy

Use a new folder to avoid accidentally staging earlier experiments or dependencies. Git Credential Manager may open your browser. Sign in to the account that owns the repository.

```powershell
$zip = Join-Path $HOME 'Downloads\Istidrak-GitHub.zip'
if (!(Test-Path $zip)) { throw 'Check your ZIP filename and Downloads folder' }
$dir = Join-Path $HOME ('Documents\Istidrak-' + (Get-Date -Format yyyyMMdd-HHmmss))
git clone --branch workshop/Fadia https://github.com/FadiaGhamdi/awlawiya-Fadia.git "$dir"
if ($LASTEXITCODE -ne 0) { throw 'Clone failed' }
Set-Location $dir
git branch -r
```

## 2. Create or resume the challenge branch

```powershell
git show-ref --verify --quiet refs/remotes/origin/istidrak/Fadia
if ($LASTEXITCODE -eq 0) {
    git switch --track origin/istidrak/Fadia
} else {
    git switch -c istidrak/Fadia
}
git status -sb
```

The first line should start with `## istidrak/Fadia`. If you have already uploaded files to this branch, compare them with the package before replacing anything.

## 3. Import only the new files

```powershell
if ((git branch --show-current) -ne 'istidrak/Fadia') { throw 'Wrong branch' }
if ((Test-Path .\istidrak) -or (Test-Path .\.github\workflows\istidrak.yml)) { throw 'Istidrak already exists. Compare files before replacing them.' }
Expand-Archive -LiteralPath $zip -DestinationPath $dir
Test-Path .\istidrak\README.md
Test-Path .\.github\workflows\istidrak.yml
git status --short
```

Both checks should return True. If Expand-Archive reports a directory conflict, extract to a temporary folder and copy only the new istidrak directory and workflow into their matching locations. Do not stage the ZIP itself.

## 4. Review, commit and push

```powershell
git add -- istidrak .github/workflows/istidrak.yml
git --no-pager diff --cached --name-status
```

Look for the app, synthetic CSVs, fitted model, Docker files, notebook, tests, documentation and workflow. Stop if you see unexpected deletions or credentials. Complete your own review and any edits, then stage the same paths again.

```powershell
git commit -m "Build Istidrak delivery triage and verify shift thresholds"
if ($LASTEXITCODE -ne 0) { throw 'Check the commit message from Git' }
git push -u origin istidrak/Fadia
git rev-parse HEAD
git ls-remote origin refs/heads/istidrak/Fadia
```

Compare the two hashes. They should match. A rejected push needs investigation. Avoid force-pushing. A workflow permission error requires a GitHub sign-in authorized to update workflows.

## 5. Open the review and collect evidence

1. Open [Compare](https://github.com/FadiaGhamdi/awlawiya-Fadia/compare/workshop/Fadia...istidrak/Fadia) and confirm base workshop/Fadia and compare istidrak/Fadia. Create a pull request. Keep it open if the two branches must stay separate.
2. In **Files changed**, comment on a specific line you reviewed. Reply with the action you took. Record your own observations and disclose AI help.
3. Open [Actions](https://github.com/FadiaGhamdi/awlawiya-Fadia/actions). Select **Istidrak trial** and verify that both check and verify pass. Use the push run for the matching HEAD commit. If an inherited Awlawiya workflow runs too, inspect it separately.
4. Download **istidrak-evidence** and inspect compose.json. Compare score, threshold_used, priority, model version and image ID. Keep the run link, PR link and tested SHA in the PR description using REVIEW.md. The image archive expires after seven days.
5. Send the instructor a single [project folder link](https://github.com/FadiaGhamdi/awlawiya-Fadia/tree/istidrak/Fadia/istidrak) if a branch is accepted. Give private reviewers access. The root README still belongs to Awlawiya.

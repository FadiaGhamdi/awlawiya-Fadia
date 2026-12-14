# Awlawiya | Software Engineering Practices for AI Systems

Your model returns a score in a notebook. What happens when someone sends it incomplete data? And how can a teammate check that the version you released still gives the right answers?

Over three days, you’ll build a small prediction service using synthetic support data. You’ll give the model a FastAPI endpoint, run it with Docker Compose, and use GitHub Actions to check the exact image you publish. Each day builds on the same project, so your final release is also your workshop submission.


## Before you start

You’ll need basic Python skills and free Google and GitHub accounts. You can work through the labs at your own pace. The standard workshop route requires no GPU, paid plan, billing setup, model API key, or personal access token.

**Keep one working copy in Google Drive for all three days.** Save a snapshot to GitHub whenever you reach a checkpoint. GitHub Actions will test that snapshot, so you can keep working in Drive while the checks run.

### Set up your workspace

1. **Start with the full workshop template.** On the [workshop repository](https://github.com/almiyead-rgb/awlawiya-ai-software-workshop), choose **Use this template → Create a new repository**. If that option is unavailable, ask your instructor for the complete starter package. An empty repository is missing the workflows that run the checks.
2. **Create your own branch.** In your private repository, branch from `main` and name it `workshop/<your-id>`. Enable GitHub Actions if needed. Ask your instructor how to give reviewers private access. Keep your commits in your own repository and get permission before publishing any workshop materials.
3. **Make your working copy.** Open the [starter notebook](https://colab.research.google.com/github/almiyead-rgb/awlawiya-ai-software-workshop/blob/ba4b857fe74eb5804fcf0a3395bdb7262a77b053/notebooks/Awlawiya.ipynb#scrollTo=start) in Colab and choose **File → Save a copy in Drive**. If Colab can’t open a private repository, upload [the notebook file](https://github.com/almiyead-rgb/awlawiya-ai-software-workshop/blob/main/notebooks/Awlawiya.ipynb) from the starter package. Run the **Setup** cell in your Drive copy.

### Try your first save

Add a Markdown cell with a short note such as *Day 1 setup check*. Choose **File → Save a copy in GitHub** and authorize the official Colab integration if your account allows it.

| Field | What to enter |
| --- | --- |
| Repository | Your copy of the full workshop template |
| Branch | `workshop/<your-id>` |
| File path | `notebooks/Awlawiya.ipynb` |
| Commit message | `Check Day 1 setup` |

Open your branch on GitHub and find the latest commit in **History**. Then open **Actions** and compare the commit ID (SHA) with the one on the Day 1 run. A green check on that same commit means the workshop checks ran successfully on your saved work.

**If Colab can’t save to GitHub**, choose **File → Download → Download .ipynb**. On GitHub, switch to your workshop branch, open the `notebooks` folder, and upload the downloaded file as `Awlawiya.ipynb`. Commit the replacement and check **Actions** again. Keep editing your original Drive copy.

[Detailed setup guide](https://github.com/almiyead-rgb/awlawiya-ai-software-workshop/blob/main/STUDENT_GUIDE.md) · [Troubleshooting](https://github.com/almiyead-rgb/awlawiya-ai-software-workshop/blob/main/TROUBLESHOOTING.md)

## Daily labs

The links below open the relevant sections of the public starter. Follow along in your Drive copy so your earlier work stays with you.

### Day 1 · Build and test the API

Decide what a valid request looks like and what the caller should receive. Then send one valid request and one with invalid data. Both responses tell you something important about your API.

[D1.A · API contract] · [D1.B · Service structure and settings] · [D1.C · Tests and first commit]
**Checkpoint** — A valid request returns a score, invalid input returns HTTP `422`, and the Day 1 check passes on GitHub.

### Day 2 · Run the service with Docker Compose

Package the service in a container and start it with Compose. Once the service is ready, send requests through the mapped port to see how it behaves over HTTP.

[D2.A · Dockerfile] · [D2.B · Compose readiness] · [D2.C · Test the running service]

**Checkpoint** — Your HTTP tests cover both prediction classes and confirm that invalid input still returns `422`. Verify the live port mapping and the image title.

### Day 3 · Review and verify the release

Investigate a failing check, fix the regression, and review the change. After you publish the image, a fresh GitHub Actions runner pulls it by digest. The digest identifies the exact image you released.

[D3.A · Diagnose and fix a regression] · [D3.B · Code review] · [D3.C · Release and staging]

**Checkpoint** — The staging checks pass on a fresh runner using the published image digest.

## How to pick up where you left off

1. Reopen your Drive copy and run **Setup**.
2. Run the cells that write project files, up to and including the current day’s work.
3. Update the `STAGE` marker when you reach the next checkpoint. It tells the workflow which files and checks apply.
4. Press **Ctrl+S** to save to Drive. To trigger the workshop checks, save to GitHub using the same branch and file path as before.


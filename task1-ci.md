# Task 1: Continuous integration (CI)

[![CI](https://github.com/Abdiweli26/ssl-cert-checker/actions/workflows/ci.yml/badge.svg)](https://github.com/Abdiweli26/ssl-cert-checker/actions/workflows/ci.yml)

## Goal

Build a basic CI pipeline that checks the code automatically on every push and pull request, so a broken change is caught before it reaches `main`.

## How the pipeline works

The workflow lives in [`.github/workflows/ci.yml`](../.github/workflows/ci.yml) and runs on GitHub Actions.

### When it runs

| Event | Branch | Why |
|---|---|---|
| `push` | `main` | checks every change that lands on the main branch |
| `pull_request` | into `main` | checks a change **before** it is merged |

### What it does

The job runs on a fresh `ubuntu-24.04` virtual machine. The runner is pinned rather than `ubuntu-latest`, because `ubuntu-latest` now points to Ubuntu 26.04, which has no Python 3.9 build. The steps run in order:

| # | Step | Command | What it checks |
|---|---|---|---|
| 1 | Check out code | `actions/checkout@v7` | copies the repo onto the runner |
| 2 | Set up Python | `actions/setup-python@v7` (Python 3.9) | installs Python |
| 3 | Install dependencies | `pip install -r requirements.txt` | installs pytest and ruff |
| 4 | Lint | `ruff check` | code style and common mistakes |
| 5 | Test | `pytest -v` | the 16 unit tests in `test_ssl_check.py` |
| 6 | Docker build check | `docker build -t ssl-cert-checker .` | the Dockerfile still builds (the image is not pushed) |

If any step fails, the job stops and the remaining steps are skipped (fail fast).

## Proof it works

To prove the pipeline catches a real problem, I opened a pull request that deliberately broke the app: I changed `WARNING_DAYS` from `30` to `20` in `ssl_check.py`.

### 1. CI fails on the pull request

The check failed on the pull request before anything reached `main`.

![Pull request with the failing CI check](images/task1-pr-failed.png)

### 2. The log shows exactly what broke

The boundary test expects 30 days to be a `Warning`. With the threshold at 20, the app returned `OK`, so the test failed: `assert 'OK' == 'Warning'` (1 failed, 15 passed). The Docker build step was skipped because an earlier step failed.

![Failing test in the GitHub Actions log](images/task1-test-failure.png)

### 3. Fixed and green

After restoring `WARNING_DAYS = 30` on the same branch, the pull request re-ran CI and passed.

![Pull request with the passing CI check](images/task1-pr-passed.png)

### 4. Green on `main` after merging

Merging the pull request triggered the workflow on `main`, which also passed.

![Passing CI run on main](images/task1-main-passed.png)

## Design decisions

- **Tests never touch the internet.** They only cover the pure functions (`clean_hostname`, `get_status`, `days_until`) and the "no URL" path of `main`. Tests that depend on real websites fail at random, and a flaky pipeline is worse than none.
- **Boundary tests.** `get_status` is tested at 31 days (`OK`) and 30 days (`Warning`), which pins the warning threshold exactly. This is the test that caught the deliberate change above.
- **Same lint rules everywhere.** `ruff.toml` is committed to the repo, so ruff behaves the same on my Mac and on the runner.
- **Build, don't push.** CI only checks that the Docker image builds. Pushing the image is the CD step (Task 2).
- **Fail fast.** Steps run from cheapest to most expensive (lint, then tests, then Docker build), so most problems are reported within seconds.

## Running the same checks locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

ruff check .
pytest -v
docker build -t ssl-cert-checker:dev .
```

## Problems and fixes

Every error hit while building the pipeline, with its cause and fix, is in [troubleshooting.md](../troubleshooting.md).

## Possible improvements

- Branch protection on `main`, so a pull request cannot be merged while CI is failing
- Upgrade from Python 3.9 (end-of-life) to 3.12 everywhere: locally, in CI and in the Docker image. This also allows going back to `ubuntu-latest`.
- Pin GitHub Actions to commit SHAs for extra supply-chain security
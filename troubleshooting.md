# Problems and fixes

| # | Problem | Cause | Fix |
|---|---|---|---|
| 1 | `module 'ssl' has no attribute 'create_default_context'` | Script was named `ssl.py`, which hid Python's built-in `ssl` module | Renamed it to `ssl_check.py` |
| 2 | `docker build`: `open Dockerfile: no such file or directory` | Hidden character in the file name | Deleted and recreated `Dockerfile` |
| 3 | File named `dockerfile` (lowercase) | Works on a Mac, but Linux runners are case-sensitive | Renamed it to `Dockerfile` |
| 4 | ruff `UP017`: use `datetime.UTC` | `datetime.UTC` needs Python 3.11+, the project uses 3.9 | Did not apply the fix (see 9) |
| 5 | Workflow typo `actions/set-up-python` | Wrong action name | Changed to `actions/setup-python@v7` and quoted the version (`"3.9"`) |
| 6 | `No event triggers defined in "on"` | An old, unfinished `ci.yml` was committed earlier | Committed and pushed the finished workflow |
| 7 | `Python '3.9' ... not found for Ubuntu 26.04` | `ubuntu-latest` is now 26.04, which has no Python 3.9 | Pinned `runs-on: ubuntu-24.04` |
| 8 | CI lint step fails with `UP017` | No ruff config in the repo, so ruff did not know the target is 3.9 | Added `ruff.toml` (see 9) |
| 9 | `cannot import name 'UTC' from 'datetime'` | `ruff check --fix` switched the code to `datetime.UTC`, which 3.9 lacks | Put back `timezone.utc` and added `ruff.toml` with `target-version = "py39"` and `ignore = ["UP017"]` |

**Lessons:** never name a file after a Python module; Linux cares about upper and lower case; keep the same Python version locally, in CI and in Docker; run `ruff check .` and `pytest -v` before every push.
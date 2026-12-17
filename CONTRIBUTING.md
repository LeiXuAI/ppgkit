# Contributing

## Setup

```bash
pip install -e ".[dev]"
pytest -q
ruff check .
```

## Ground rules

- **Every behavioural claim has a test.** If you add a feature or fix a bug, add a test that
  fails without it. The accelerometer noise-floor check came from exactly such a failure.
- **Results need the protocol.** Follow [docs/evaluation.md](docs/evaluation.md): baseline in
  the same table, coverage next to MAE, subject-level intervals, no tuning on test subjects.
- **No data in the repository.** Datasets are git-ignored. Do not attach real physiological
  recordings to issues or pull requests.
- **No clinical claims** in code, docs or commit messages.

## Pull requests

1. Open an issue or comment on an existing one.
2. Keep changes small and focused; update `CHANGELOG.md` under "Unreleased".
3. CI must pass (tests and lint).

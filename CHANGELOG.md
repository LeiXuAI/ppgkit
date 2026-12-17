# Changelog

## Unreleased

- Per-beat morphology module (`beat_features`, `features_table`, `mean_beat`).
- Beat detector threshold now relative to each window's beat amplitude. The fixed threshold counted
  diastolic peaks as beats at rest (84 found vs 75 expected); regression test added.
- Analysis notebook, executed in CI.

## 0.1.0

- Streaming `HeartRateEngine` with accelerometer-based motion suppression, peak tracking,
  confidence gating, hold and smoothing.
- Accelerometer noise-floor check: sensor noise is no longer treated as motion (regression test).
- Evaluation harness with subject-level bootstrap intervals, coverage and a naive baseline.
- `ppgkit` CLI: `demo`, `run`, `eval`.
- Dataset loaders for PPG-DaLiA, WESAD and MIMIC (unverified against local copies).
- Synthetic session generator with shared motion artifact, for tests only.

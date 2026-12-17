# Changelog

## Unreleased

## 0.1.0

- Streaming `HeartRateEngine` with accelerometer-based motion suppression, peak tracking,
  confidence gating, hold and smoothing.
- Accelerometer noise-floor check: sensor noise is no longer treated as motion (regression test).
- Evaluation harness with subject-level bootstrap intervals, coverage and a naive baseline.
- `ppgkit` CLI: `demo`, `run`, `eval`.
- Dataset loaders for PPG-DaLiA, WESAD and MIMIC (unverified against local copies).
- Synthetic session generator with shared motion artifact, for tests only.

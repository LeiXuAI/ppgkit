# Architecture

## Overview

`HeartRateEngine` is a small streaming pipeline. State is limited to a sample buffer, the
last tracked heart rate and a smoothed value, so it is cheap to run on a phone or embedded
host and easy to reset between sessions.

```
push(ppg, acc) ─► buffers ─► every step_s with win_s of data:
    1. window of PPG (win_s) and the aligned accelerometer window
    2. band-pass 0.5-8 Hz, periodogram (zero-padded to 8192 points)
    3. accelerometer: magnitude, remove mean, periodogram, find peaks
    4. suppress PPG bins within ±0.15 Hz of up to 3 accelerometer peaks and their 2x harmonic
       (skipped if no peak stands 30x above the accelerometer noise floor, or if suppression
       would remove more than 95% of in-band power)
    5. pick the strongest PPG peak within ±12 bpm of the previous estimate
       (whole 40-200 bpm band if there is no previous estimate)
    6. confidence = share of in-band power within ±0.1 Hz of that peak
    7. gate: confidence >= conf_min -> fresh value, smoothed; otherwise hold, then nan
```

## Modules

| Module | Responsibility |
|---|---|
| `config.py` | `EngineConfig`, validated, immutable |
| `engine.py` | `HeartRateEngine`, `Estimate`, buffering and state machine |
| `hr.py` | spectra, motion mask, peak tracking, baseline estimators |
| `filters.py` | band-pass, beat detection (prominence relative to the window), template-correlation signal quality |
| `morphology.py` | per-beat foot, peak, notch, diastolic peak and derived features; ensemble-average beat |
| `metrics.py` | MAE, Bland-Altman, bootstrap intervals |
| `evaluate.py` | `Session`, per-subject and dataset evaluation, Markdown report |
| `datasets.py` | loaders for PPG-DaLiA, WESAD and MIMIC (check against your local copy) |
| `synthetic.py` | synthetic PPG and sessions with motion, for tests only |
| `cli.py` | `ppgkit demo | run | eval` |

## Decisions

- **Classical first.** A spectral tracker is transparent, cheap and a fair baseline. A learned
  model should have to beat it on the same protocol before it replaces it.
- **Reject instead of guess.** A `nan` with a status is more useful downstream than a wrong
  number. Coverage is reported with error so rejection cannot hide poor accuracy.
- **Noise-floor check on the accelerometer.** Without it, sensor noise produced spurious
  peaks and the engine got worse than the naive baseline on still recordings. A regression
  test covers this.
- **Immutable config, no global state.** One engine per sensor stream; `reset()` between sessions.
- **Signal quality is reported, not used for gating.** On motion-corrupted windows the
  time-domain index is unreliable, so the gate uses spectral confidence. `sqi` stays in the
  output for downstream use.

## Extension points

- Replace `track_peak` with a learned estimator behind the same `Estimate` output.
- Add outputs (HRV from beat detection on cleaned windows) as new fields on `Estimate`.
- An embedded build would re-implement steps 2-6 with fixed-point FFT; the tests define the
  expected behaviour.

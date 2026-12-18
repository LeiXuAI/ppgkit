# PPGKit

Motion-aware heart-rate estimation from wrist PPG, with a streaming engine, confidence
gating and a reproducible evaluation harness.

**Status: alpha (0.1.0).** Research software. It is not a medical device and must not be used
for diagnosis or treatment decisions. See the [model card](docs/model_card.md).

## What it does

- **Streaming engine.** Push PPG (and optionally accelerometer) samples in chunks of any
  size; get a heart-rate estimate every 2 s over an 8 s window.
- **Motion handling.** Removes spectral bins that coincide with accelerometer peaks and their
  second harmonic, so arm-swing cadence is not mistaken for heart rate. A noise-floor check
  stops sensor noise from being treated as motion.
- **Honest outputs.** Every estimate carries a confidence, a status (`ok`, `held`,
  `low_confidence`) and a motion flag. When the signal is unusable the engine returns `nan`
  instead of a guess.
- **Evaluation harness.** Subject-level results with bootstrap intervals, a naive baseline in
  every report, and coverage reported next to error. See [evaluation protocol](docs/evaluation.md).
- **Morphology.** Per-beat foot, systolic peak, dicrotic notch and diastolic peak, with derived
  features (rise time, width, notch ratio, reflection index).
- **CLI and Python API.** Run it on a CSV, evaluate on a dataset, or embed it.

## Install

```bash
git clone <your-repo-url> && cd ppgkit
pip install -e ".[dev]"
pytest -q
```

Python 3.10 or newer. Core dependencies are NumPy and SciPy only.

## Quick start

Python:

```python
from ppgkit import EngineConfig, HeartRateEngine

engine = HeartRateEngine(EngineConfig(fs=64.0, acc_fs=32.0))
for ppg_chunk, acc_chunk in stream():          # your sensor loop
    for est in engine.push(ppg_chunk, acc_chunk):
        print(est.t_s, est.hr_bpm, est.confidence, est.status)
```

A runnable version is in [`examples/streaming_demo.py`](examples/streaming_demo.py).

Command line:

```bash
ppgkit demo                                   # synthetic pipeline check
ppgkit run recording.csv --fs 64 --acc-cols 1 2 3 --out hr.csv
ppgkit eval --dataset ppg_dalia --root data/ppg_dalia --out report.md
```

`recording.csv` has the PPG in column 0 and, optionally, 3-axis accelerometer data in the
columns you name, all at the same sampling rate. Output columns:
`t_s, hr_bpm, confidence, sqi, motion_level, motion, status`.

## Notebook

[`notebooks/01_ppg_analysis.ipynb`](notebooks/01_ppg_analysis.ipynb) walks through PPG analysis
on a rest segment and a walking segment: spectrum and motion, beat detection and signal
quality, per-beat morphology (foot, systolic peak, dicrotic notch, diastolic peak), and the
engine against the naive baseline. It runs on synthetic data by default and on PPG-DaLiA when
you point it at the data:

```bash
pip install -e ".[notebook]"
jupyter lab notebooks/01_ppg_analysis.ipynb
PPGKIT_DATA=ppg_dalia PPGKIT_DALIA_ROOT=/path/to/ppg_dalia PPGKIT_SUBJECT=1 jupyter lab
```

## Example analysis

All figures below come from **synthetic** one-minute segments (rest and walking at 1.8 steps/s),
produced by the [notebook](notebooks/01_ppg_analysis.ipynb). They show what the toolkit
computes, not accuracy on real people.

**Raw and band-passed PPG, and the spectrum.** At rest the spectral peak sits on the heart rate
(72 bpm). While walking, arm swing adds a stronger peak at the 108 per minute step cadence, which
is why a naive spectral estimate fails.

![PPG signals and spectra at rest and while walking](docs/images/01_signals_and_spectrum.png)

**Beat detection and signal quality.** Beats are marked on the filtered signal, with a quality
index for each 8 s window.

![Detected beats and signal quality](docs/images/02_beats_and_quality.png)

**Pulse-wave morphology.** The mean beat with foot, systolic peak, dicrotic notch and diastolic
peak marked. While walking, the beat shape is much less consistent, shown by the wide band.

![Mean beat with morphology landmarks](docs/images/03_mean_beat_morphology.png)

**Heart-rate tracking.** The engine follows the reference while the naive baseline locks onto the
motion cadence during walking.

![Heart-rate tracking against reference and baseline](docs/images/05_hr_tracking.png)

More: [morphology features per beat](docs/images/04_morphology_per_beat.png) and
[Bland-Altman agreement](docs/images/06_bland_altman.png).

## How it works

```
PPG ──► band-pass 0.5-8 Hz ──► spectrum ─┐
                                          ├─► remove accelerometer peaks ──► tracked peak ──► gate ──► smooth ──► Estimate
ACC ──► magnitude, detrend ──► spectrum ─┘      (only if clearly above noise)   (±12 bpm)    (confidence)
```

Details and design decisions: [architecture](docs/architecture.md).

## Results

Current numbers come from **synthetic data only**. They check that the pipeline works; they
say nothing about accuracy on real people. `ppgkit demo` prints this table (6 synthetic
subjects, 150 s each, ramped heart rate, motion on 4 of them):

| Method | MAE (bpm) | 95% CI | Coverage |
|---|---|---|---|
| Naive spectral baseline | 17.41 | [4.48, 30.34] | 100% |
| PPGKit engine | 0.78 | [0.13, 1.68] | 100% |

Real-data results (PPG-DaLiA, WESAD, cross-dataset) are **not yet reported**. The harness is
ready (`ppgkit eval --dataset ppg_dalia`); numbers will be added only once reproduced.

## Known limitations

- **Cadence lock.** If true heart rate equals the motion cadence (common in running), the
  suppression removes the true peak. Subjects 4 and 5 in the synthetic demo show this. Tracking
  helps but cannot fully recover.
- **Wrist PPG, 64 Hz, healthy-adult range (40-200 bpm).** Other sites and sampling rates are untested.
- **Heart rate only.** No HRV, SpO2 or blood pressure yet. Morphology features are research
  outputs and are not validated against physiological ground truth.
- **Signal quality index.** Template correlation can score periodic motion as clean; the engine
  gates on spectral confidence instead.
- **No real-data validation yet.** See Results.

## Repository layout

```
src/ppgkit/       engine, config, spectral and motion handling, metrics, evaluation, CLI
tests/            unit and behaviour tests (run in CI)
notebooks/        PPG analysis notebook (executed in CI)
examples/         streaming demo
experiments/      research scripts (baseline, quantization and ONNX export)
docs/             architecture, evaluation protocol, model card, roadmap, datasets, learning plan
scripts/          helper to create the GitHub issues and milestones
```

## Roadmap

See [docs/roadmap.md](docs/roadmap.md): real-data validation, HRV outputs, learned model
alongside the classical engine, and an exportable embedded build.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Changes are recorded in [CHANGELOG.md](CHANGELOG.md).
A license has not been chosen yet; add a `LICENSE` file before publishing.

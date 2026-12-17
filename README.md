# Wearable PPG roadmap

A 12-week, public-data learning project for wearable physiological-signal algorithm roles
(PPG-first, with ECG as reference). No physical device is needed: everything runs on public
datasets and emulated deployment constraints.

Datasets: PPG-DaLiA, WESAD, MIMIC (waveform database). See `docs/datasets.md`.

Each phase ends with a deliverable. Tick the boxes as you go.

## Phase 1, weeks 1-3: PPG fundamentals and motion robustness

- [ ] Read about the PPG waveform: foot, systolic peak, dicrotic notch, diastolic peak
- [ ] Implement band-pass filtering, beat detection and a signal quality index (`src/ppgkit`)
- [ ] Heart rate and HRV baseline on PPG-DaLiA (`experiments/01_hr_baseline.py`)
- [ ] Add accelerometer-referenced motion artifact suppression
- [ ] Train a small neural HR model and compare against the baseline

Deliverable: HR and HRV estimator with error reported for rest versus motion.

## Phase 2, weeks 4-6: cardiovascular and sleep-related outputs

- [ ] Pulse arrival time from paired ECG and PPG on MIMIC
- [ ] Pulse wave features (second derivative, notch timing) and what they do and do not tell you
- [ ] HRV time, frequency and nonlinear measures
- [ ] Short note on why cuff-less blood pressure estimation generalizes poorly across people

Deliverable: pulse arrival time analysis with a limits section. Ties to the ECG/PPG JEPA work.

## Phase 3, weeks 7-9: efficiency and emulated on-device inference

- [ ] Post-training and quantization-aware quantization in PyTorch
- [ ] Export to ONNX, run under ONNX Runtime (single thread, capped memory)
- [ ] Report model size, latency per window and accuracy change (`experiments/03_quantize_export.py`)
- [ ] Optional: run on a Raspberry Pi class board if you can borrow one

Deliverable: quantized HR model with a size / latency / accuracy table.

## Phase 4, weeks 10-11: validation

- [ ] Leave-one-subject-out evaluation
- [ ] Bland-Altman plots and confidence intervals (`src/ppgkit/metrics.py`)
- [ ] Cross-dataset test: train on PPG-DaLiA, test on WESAD, then MIMIC
- [ ] Sensor-realism augmentation: motion, baseline wander, amplitude drift, dropped samples

Deliverable: all earlier results rerun subject-independently with honest error bars.

## Phase 5, week 12: packaging

- [ ] Clean README with a results table
- [ ] Reproducible scripts and fixed seeds
- [ ] One-page summary to link from the CV

## Ongoing, one hour a week

- [ ] Read recent work on PPG foundation models, wearable multimodal LLMs and JEPA-style signal pretraining
- [ ] Keep the two multimodal physiological-signal papers moving

## Quick start

```bash
pip install -r requirements.txt
pytest -q
python experiments/01_hr_baseline.py            # runs on synthetic PPG
python experiments/01_hr_baseline.py --dataset ppg_dalia --root data/ppg_dalia
```

## Results

Fill this in as phases finish. Do not report numbers you have not reproduced.

| Experiment | Dataset | Split | MAE (bpm) | Notes |
|---|---|---|---|---|
| Classical HR baseline | | | | |
| Neural HR model | | | | |
| Quantized model | | | | |
| Cross-dataset | | | | |

## Creating the GitHub issues

After `gh auth login`, run `bash scripts/create_issues.sh` to create one issue per task,
grouped by milestone.

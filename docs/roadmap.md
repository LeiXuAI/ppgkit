# Product roadmap

## v0.1 (current): classical engine

- [x] Streaming engine with motion suppression, tracking, confidence gating and hold
- [x] Evaluation harness with subject-level intervals and a baseline in every report
- [x] CLI, tests, CI, container image
- [ ] First real-data report on PPG-DaLiA, including failures

## v0.2: validated on real data

- [ ] PPG-DaLiA subject-level results and Bland-Altman plots
- [ ] Cross-dataset results (WESAD, then MIMIC); report the drop
- [ ] Sensor-realism augmentation suite (motion, baseline wander, amplitude drift, dropped samples)
- [ ] Model card updated with real results and subgroup breakdowns where data allows
- [ ] Choose and add a license

## v0.3: more outputs

- [ ] Beat detection on cleaned windows, and HRV (time and frequency domain)
- [ ] Pulse arrival time from paired ECG and PPG (MIMIC) as a research module
- [ ] Per-output confidence

## v0.4: learned estimator and edge

- [ ] Small neural estimator behind the same `Estimate` interface, compared on the same protocol
- [ ] Quantized ONNX export with size, latency and accuracy table (see `experiments/03_quantize_export.py`)
- [ ] Streaming-friendly reference implementation notes for fixed-point targets

## Not planned

- Clinical claims, arrhythmia diagnosis or blood-pressure estimation without a separate,
  properly validated effort.

## Study plan

The skills plan behind this project is in [learning_plan.md](learning_plan.md).

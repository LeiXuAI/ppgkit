# Model card: PPGKit heart-rate engine v0.1

## Summary

A classical, non-learned estimator of heart rate from wrist PPG, with optional accelerometer
input for motion suppression. Outputs a heart rate, a confidence and a status per 8 s window.

## Intended use

- Research and prototyping of wearable heart-rate algorithms.
- A transparent baseline for comparing learned models under a fixed evaluation protocol.
- Education.

## Out of scope

- Diagnosis, screening or monitoring of any medical condition, including arrhythmia
  detection.
- Safety-relevant decisions (alarms, treatment, dosing).
- Use as a regulated medical device. Any such use needs its own validation and regulatory
  work, which this project has not done.

## Inputs and outputs

| | |
|---|---|
| Input | Wrist PPG at a fixed rate (default 64 Hz); optional accelerometer at any fixed rate |
| Output | `hr_bpm` (40-200 or `nan`), `confidence` in [0, 1], `status`, `sqi`, `motion` flag |
| Latency | One output every 2 s after the first 8 s |

## Evaluation status

- **Synthetic data:** pipeline tests only. They show the motion handling does what it was
  designed to do and say nothing about real accuracy.
- **Real data:** not yet evaluated. Planned: PPG-DaLiA, WESAD, then cross-dataset to MIMIC,
  under the [evaluation protocol](evaluation.md). This card will be updated with the results,
  including failures.

## Known failure modes

- Heart rate equal to motion cadence: the true peak can be suppressed.
- Long dropouts or sensor-off periods: output becomes `nan` after the hold time.
- Poor contact, strong ambient light, cold or low-perfusion skin: expected to reduce
  confidence; not yet measured.
- Skin tone, age, wrist size and tattoos can change optical signal quality. Not yet measured;
  subgroup results must be reported before any performance claim.

## Data and privacy

The package does not collect or transmit data. Datasets are downloaded by the user under
their own licenses and are git-ignored. Physiological recordings are personal data; keep real
recordings out of the repository and out of issue reports.

## Ethical considerations

Heart-rate numbers shown to users can cause worry or false reassurance. Product use should show
the confidence and status, not just the number, and should not present results as clinical.

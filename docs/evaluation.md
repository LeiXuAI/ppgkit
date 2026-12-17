# Evaluation protocol

The same rules apply to every number reported for PPGKit.

## Windows and references

- 8 s windows, 2 s step, matching the PPG-DaLiA protocol. Estimate *k* is compared with
  reference *k*. Reference heart rate comes from the dataset's ECG-derived labels.
- The engine and the baseline see identical windows.

## Metrics

| Metric | Definition |
|---|---|
| MAE (bpm) | Mean absolute error over windows where the method returned a value |
| Coverage | Fraction of windows where the engine returned a finite value |
| Bland-Altman | Bias and 95% limits of agreement (`ppgkit.bland_altman`) |

MAE is never reported without coverage. The baseline always returns a value (100% coverage),
so an engine that rejects hard windows must be read with that in mind.

## Statistics

- One MAE per subject, then the mean across subjects. Windows from one subject are strongly
  correlated, so pooling windows would make the intervals too narrow.
- 95% intervals are percentile bootstrap over subjects (2000 resamples, seed 0).

## Splits

- Parameters are fixed in `EngineConfig` defaults and are **not** tuned on the evaluation
  subjects. If any parameter is tuned, report it with the data used to tune it and evaluate
  on subjects not used for tuning (leave-one-subject-out or a held-out set).
- For learned models: leave-one-subject-out, with the same subjects for every method.
- Cross-dataset: train or tune on PPG-DaLiA, test on WESAD, then MIMIC, and report the drop.

## Reporting checklist

- [ ] Dataset, subjects included and any excluded, with the reason
- [ ] Config used (print `EngineConfig`)
- [ ] Baseline in the same table
- [ ] MAE with coverage and subject-level interval
- [ ] Failure analysis: worst subjects and activities
- [ ] Commit hash and command used

## Running it

```bash
ppgkit eval --dataset synthetic --out reports/synthetic.md       # pipeline check
ppgkit eval --dataset ppg_dalia --root data/ppg_dalia --out reports/ppg_dalia.md
```

Synthetic results check the code, not the algorithm's accuracy on people.

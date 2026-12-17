# Datasets

Download each dataset yourself from its official source and respect its license and data-use
agreement. Do not commit data to this repository (`data/` is git-ignored).

| Dataset | Signals | Use in this roadmap |
|---|---|---|
| PPG-DaLiA | Wrist PPG, ECG reference, accelerometer, during daily activities | Motion-robust heart rate, main training set |
| WESAD | Wearable PPG, ECG, accelerometer, other channels, with stress and affect labels | Cross-dataset test, HRV and stress features |
| MIMIC (waveform database) | ICU ECG and PPG waveforms with clinical records | Paired ECG-PPG timing, pulse arrival time |

MIMIC requires credentialed access. Check the access requirements on PhysioNet before
starting phase 2.

Expected layout (adjust `src/ppgkit/datasets.py` if yours differs):

```
data/
  ppg_dalia/    # S1 ... S15
  wesad/        # S2 ... S17
  mimic/        # your selected records
```

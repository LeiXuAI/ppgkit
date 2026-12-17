"""Stream a synthetic wrist recording through the engine in 1-second chunks."""

import numpy as np

from ppgkit import EngineConfig, HeartRateEngine, synth_session

FS = 64.0

ppg, acc, ref = synth_session(duration_s=60, fs=FS, hr_start=70, hr_end=85, motion=0.6, seed=0)
engine = HeartRateEngine(EngineConfig(fs=FS, motion_thresh=0.2))

chunk = int(FS)  # one second of samples per call
estimates = []
for i in range(0, len(ppg), chunk):
    for e in engine.push(ppg[i : i + chunk], acc[i : i + chunk]):
        estimates.append(e)
        print(
            f"t={e.t_s:5.1f}s  hr={e.hr_bpm:6.1f} bpm  conf={e.confidence:.2f}  "
            f"motion={e.motion}  {e.status}"
        )

hr = np.array([e.hr_bpm for e in estimates])
print(f"\nmean absolute error vs synthetic truth: {np.nanmean(np.abs(hr - ref[: len(hr)])):.2f} bpm")

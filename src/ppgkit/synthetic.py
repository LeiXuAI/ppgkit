import numpy as np


def synth_ppg(duration_s=60.0, fs=64.0, hr_bpm=72.0, noise=0.05, motion=0.0, seed=0):
    """Synthetic PPG for testing the pipeline, not for reporting results.

    Each beat is a systolic Gaussian plus a smaller delayed diastolic Gaussian.
    `motion` adds a slow-walking-like sinusoidal artifact near 2 Hz.
    Returns (signal, true_beat_times_s).
    """
    rng = np.random.default_rng(seed)
    n = int(duration_s * fs)
    t = np.arange(n) / fs
    period = 60.0 / hr_bpm
    beat_times = np.arange(0.5, duration_s, period)
    x = np.zeros(n)
    for bt in beat_times:
        x += np.exp(-0.5 * ((t - bt) / 0.07) ** 2)
        x += 0.4 * np.exp(-0.5 * ((t - bt - 0.28) / 0.10) ** 2)
    x += motion * np.sin(2 * np.pi * 2.0 * t + rng.uniform(0, 2 * np.pi))
    x += noise * rng.standard_normal(n)
    return x, beat_times

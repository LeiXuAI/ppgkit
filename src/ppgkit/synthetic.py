from __future__ import annotations

import numpy as np


def _beat_shape(t, bt):
    return np.exp(-0.5 * ((t - bt) / 0.07) ** 2) + 0.4 * np.exp(-0.5 * ((t - bt - 0.28) / 0.10) ** 2)


def synth_ppg(duration_s=60.0, fs=64.0, hr_bpm=72.0, noise=0.05, motion=0.0, seed=0):
    """Synthetic PPG for testing the pipeline, not for reporting results.

    Each beat is a systolic Gaussian plus a smaller delayed diastolic Gaussian.
    `motion` adds a sinusoidal artifact near 2 Hz. Returns (signal, true_beat_times_s).
    """
    rng = np.random.default_rng(seed)
    n = int(duration_s * fs)
    t = np.arange(n) / fs
    period = 60.0 / hr_bpm
    beat_times = np.arange(0.5, duration_s, period)
    x = np.zeros(n)
    for bt in beat_times:
        x += _beat_shape(t, bt)
    x += motion * np.sin(2 * np.pi * 2.0 * t + rng.uniform(0, 2 * np.pi))
    x += noise * rng.standard_normal(n)
    return x, beat_times


def synth_session(
    duration_s=120.0,
    fs=64.0,
    hr_start=70.0,
    hr_end=70.0,
    motion=0.0,
    motion_hz=2.0,
    noise=0.05,
    seed=0,
    win_s=8.0,
    step_s=2.0,
):
    """Synthetic wrist session with a linear heart-rate ramp and shared motion artifact.

    Returns (ppg, acc, ref_hr): `acc` has shape (n, 3) at rate `fs`, and `ref_hr` holds
    the true mean heart rate for each win_s / step_s window. Motion appears in both the
    PPG (with a weaker second harmonic) and the accelerometer, as in real wrist data.
    For pipeline tests only, not for reporting performance.
    """
    rng = np.random.default_rng(seed)
    n = int(duration_s * fs)
    t = np.arange(n) / fs
    hr_t = hr_start + (hr_end - hr_start) * t / duration_s
    phase = np.cumsum(hr_t / 60.0) / fs + 0.3
    beat_idx = np.flatnonzero(np.diff(np.floor(phase)) > 0) + 1
    ppg = np.zeros(n)
    for b in beat_idx:
        ppg += _beat_shape(t, b / fs)
    phi = rng.uniform(0, 2 * np.pi)
    s = np.sin(2 * np.pi * motion_hz * t + phi)
    ppg += motion * (s + 0.3 * np.sin(4 * np.pi * motion_hz * t + phi))
    ppg += noise * rng.standard_normal(n)
    acc = np.stack([0.8 * s, 0.5 * s, 1.0 + 0.3 * s], axis=1) * (1.0 if motion > 0 else 0.0)
    acc[:, 2] += 1.0 if motion == 0 else 0.0
    acc += 0.02 * rng.standard_normal((n, 3))
    win, step = int(round(win_s * fs)), int(round(step_s * fs))
    ref = np.array([hr_t[s0 : s0 + win].mean() for s0 in range(0, n - win + 1, step)])
    return ppg, acc, ref

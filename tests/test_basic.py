import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ppgkit import (  # noqa: E402
    bland_altman,
    bootstrap_ci,
    detect_beats,
    hr_from_peaks,
    hr_from_spectrum,
    mae,
    signal_quality,
    synth_ppg,
)
from ppgkit.filters import bandpass  # noqa: E402


def test_hr_clean_signal():
    x, _ = synth_ppg(duration_s=30, hr_bpm=72, noise=0.02, seed=0)
    assert abs(hr_from_peaks(x[: 8 * 64], 64.0) - 72) < 3
    assert abs(hr_from_spectrum(x[: 8 * 64], 64.0) - 72) < 3


def test_beat_count():
    x, beats = synth_ppg(duration_s=30, hr_bpm=60, noise=0.02, seed=0)
    peaks = detect_beats(bandpass(x, 64.0), 64.0)
    assert abs(len(peaks) - len(beats)) <= 2


def test_sqi_drops_with_noise():
    clean, _ = synth_ppg(duration_s=30, noise=0.02, seed=0)
    noisy, _ = synth_ppg(duration_s=30, noise=0.8, seed=0)
    assert signal_quality(bandpass(clean, 64.0), 64.0) > signal_quality(bandpass(noisy, 64.0), 64.0)


def test_metrics():
    assert mae([1, 2, np.nan], [1, 4, 5]) == 1.0
    bias, lo, hi = bland_altman([2, 3, 4, 5], [1, 2, 3, 4])
    assert abs(bias - 1.0) < 1e-9 and lo <= bias <= hi
    lo, hi = bootstrap_ci(np.arange(100.0))
    assert lo < 49.5 < hi

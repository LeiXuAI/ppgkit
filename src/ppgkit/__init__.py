"""Small PPG toolkit for the wearable PPG roadmap."""

from .filters import bandpass, detect_beats, signal_quality
from .hr import hr_from_peaks, hr_from_spectrum, sliding_windows
from .metrics import bland_altman, bootstrap_ci, mae
from .synthetic import synth_ppg

__all__ = [
    "bandpass",
    "detect_beats",
    "signal_quality",
    "hr_from_peaks",
    "hr_from_spectrum",
    "sliding_windows",
    "bland_altman",
    "bootstrap_ci",
    "mae",
    "synth_ppg",
]

"""PPGKit: motion-aware heart-rate estimation from PPG, with an evaluation harness."""

from .config import EngineConfig
from .engine import Estimate, HeartRateEngine
from .evaluate import Session, evaluate_dataset, evaluate_session, render_markdown
from .filters import bandpass, detect_beats, signal_quality
from .hr import hr_from_peaks, hr_from_spectrum, sliding_windows
from .metrics import bland_altman, bootstrap_ci, mae
from .morphology import BeatFeatures, beat_features, features_table, mean_beat
from .synthetic import synth_ppg, synth_session

__version__ = "0.1.0"

__all__ = [
    "EngineConfig",
    "Estimate",
    "HeartRateEngine",
    "Session",
    "evaluate_dataset",
    "evaluate_session",
    "render_markdown",
    "bandpass",
    "detect_beats",
    "signal_quality",
    "hr_from_peaks",
    "hr_from_spectrum",
    "sliding_windows",
    "BeatFeatures",
    "beat_features",
    "features_table",
    "mean_beat",
    "bland_altman",
    "bootstrap_ci",
    "mae",
    "synth_ppg",
    "synth_session",
    "__version__",
]

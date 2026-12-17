"""Per-beat PPG morphology: foot, systolic peak, dicrotic notch, diastolic peak.

Features are computed on a band-passed signal. The notch and diastolic peak are often
missing at the wrist, so they are optional and reported as nan when not found.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.signal import find_peaks

from .filters import bandpass, detect_beats


@dataclass(frozen=True)
class BeatFeatures:
    """Sample indices are into the signal passed to :func:`beat_features`; -1 means not found."""

    foot: int
    peak: int
    notch: int
    diastolic: int
    amplitude: float  # systolic peak minus foot
    rise_time_s: float  # foot to systolic peak
    width50_s: float  # pulse width at half amplitude
    notch_ratio: float  # (notch - foot) / amplitude
    reflection_index: float  # (diastolic - foot) / amplitude
    peak_to_diastolic_s: float  # systolic peak to diastolic peak (stiffness-related timing)


def _width_at_half(x, foot_idx, peak_idx, amp):
    level = x[foot_idx] + 0.5 * amp
    lo = peak_idx
    while lo > 0 and x[lo] > level:
        lo -= 1
    hi = peak_idx
    while hi < len(x) - 1 and x[hi] > level:
        hi += 1
    return lo, hi


def beat_features(x, fs, peaks=None, filtered=False):
    """Extract per-beat features. Beats without a previous and a next beat are skipped.

    `peaks` are systolic peak indices; detected if omitted. Set `filtered=True` if `x` is
    already band-passed.
    """
    x = np.asarray(x, dtype=float)
    if not filtered:
        x = bandpass(x, fs)
    if peaks is None:
        peaks = detect_beats(x, fs)
    peaks = np.asarray(peaks, dtype=int)
    out: list[BeatFeatures] = []
    for i in range(1, len(peaks) - 1):
        p, prev, nxt = peaks[i], peaks[i - 1], peaks[i + 1]
        ibi_prev, ibi_next = p - prev, nxt - p
        f_lo = p - int(0.5 * ibi_prev)
        foot = f_lo + int(np.argmin(x[f_lo : p + 1]))
        amp = float(x[p] - x[foot])
        if amp <= 0:
            continue
        lo, hi = _width_at_half(x, foot, p, amp)

        notch = dia = -1
        seg_end = p + int(0.6 * ibi_next)
        seg = x[p : seg_end + 1]
        mins, _ = find_peaks(-seg)
        if len(mins):
            notch = p + int(mins[0])
            maxs, _ = find_peaks(x[notch : seg_end + 1])
            if len(maxs):
                dia = notch + int(maxs[0])
        out.append(
            BeatFeatures(
                foot=int(foot),
                peak=int(p),
                notch=notch,
                diastolic=dia,
                amplitude=amp,
                rise_time_s=float((p - foot) / fs),
                width50_s=float((hi - lo) / fs),
                notch_ratio=float((x[notch] - x[foot]) / amp) if notch >= 0 else float("nan"),
                reflection_index=float((x[dia] - x[foot]) / amp) if dia >= 0 else float("nan"),
                peak_to_diastolic_s=float((dia - p) / fs) if dia >= 0 else float("nan"),
            )
        )
    return out


def features_table(beats: list[BeatFeatures]) -> dict[str, np.ndarray]:
    """Column-wise arrays of the numeric features, for plotting or a DataFrame."""
    cols = ("amplitude", "rise_time_s", "width50_s", "notch_ratio", "reflection_index", "peak_to_diastolic_s")
    table = {c: np.array([getattr(b, c) for b in beats], dtype=float) for c in cols}
    table["peak"] = np.array([b.peak for b in beats], dtype=int)
    return table


def mean_beat(x, fs, peaks, pre_s=0.3, post_s=0.6, normalize=True, filtered=False):
    """Ensemble-average beat aligned on the systolic peak.

    Returns (t_s, mean, std, n_beats). With `normalize`, each beat is scaled to 0-1 between
    its minimum and maximum so shape, not amplitude, is averaged.
    """
    x = np.asarray(x, dtype=float)
    if not filtered:
        x = bandpass(x, fs)
    pre, post = int(pre_s * fs), int(post_s * fs)
    beats = []
    for p in np.asarray(peaks, dtype=int):
        if p - pre < 0 or p + post >= len(x):
            continue
        seg = x[p - pre : p + post + 1]
        if normalize:
            rng = seg.max() - seg.min()
            if rng <= 0:
                continue
            seg = (seg - seg.min()) / rng
        beats.append(seg)
    t = np.arange(-pre, post + 1) / fs
    if not beats:
        nan = np.full(t.shape, np.nan)
        return t, nan, nan, 0
    arr = np.stack(beats)
    return t, arr.mean(axis=0), arr.std(axis=0), len(beats)

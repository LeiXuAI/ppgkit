from __future__ import annotations

import numpy as np
from scipy.signal import find_peaks, welch

from .filters import bandpass, detect_beats

NFFT = 8192


def sliding_windows(x, fs, win_s=8.0, step_s=2.0):
    """Yield (start_index, window) pairs. Matches the 8 s / 2 s protocol of PPG-DaLiA."""
    win = int(round(win_s * fs))
    step = int(round(step_s * fs))
    for start in range(0, len(x) - win + 1, step):
        yield start, x[start : start + win]


def hr_from_peaks(window, fs):
    """Heart rate in bpm from the median inter-beat interval. Returns nan if unreliable."""
    f = bandpass(window, fs)
    peaks = detect_beats(f, fs)
    if len(peaks) < 3:
        return float("nan")
    ibi = np.diff(peaks) / fs
    return float(60.0 / np.median(ibi))


def hr_from_spectrum(window, fs, low_bpm=40.0, high_bpm=200.0):
    """Heart rate in bpm from the dominant spectral peak in the plausible HR band.

    This is the naive baseline: it has no motion handling.
    """
    f = bandpass(window, fs)
    nper = min(len(f), int(fs * 8))
    freqs, psd = welch(f, fs=fs, nperseg=nper, nfft=NFFT)
    band = (freqs >= low_bpm / 60.0) & (freqs <= high_bpm / 60.0)
    if not band.any():
        return float("nan")
    return float(60.0 * freqs[band][np.argmax(psd[band])])


def ppg_spectrum(window, fs, nfft=NFFT):
    """Band-passed periodogram of a PPG window. Returns (freqs_hz, psd)."""
    f = bandpass(window, fs)
    return welch(f, fs=fs, nperseg=len(f), nfft=nfft)


def motion_mask(
    freqs,
    acc_window,
    fs,
    ratio=0.2,
    bandwidth_hz=0.15,
    harmonics=(1, 2),
    search_hz=(0.5, 4.0),
    max_peaks=3,
    min_peak_to_median=30.0,
    nfft=NFFT,
):
    """Boolean mask over `freqs`, True where PPG bins coincide with accelerometer peaks.

    The accelerometer window must be sampled at `fs` (resample before calling). Nothing is
    masked unless the strongest accelerometer peak stands at least `min_peak_to_median`
    times above the median level of the search band, so sensor noise is not mistaken for
    motion.
    """
    a = np.asarray(acc_window, dtype=float)
    a = a - a.mean()
    mask = np.zeros(len(freqs), dtype=bool)
    if np.std(a) < 1e-12:
        return mask
    af, apsd = welch(a, fs=fs, nperseg=len(a), nfft=nfft)
    sel = (af >= search_hz[0]) & (af <= search_hz[1])
    if not sel.any() or apsd[sel].max() <= 0:
        return mask
    if apsd[sel].max() < min_peak_to_median * np.median(apsd[sel]):
        return mask
    masked_psd = np.where(sel, apsd, 0.0)
    peaks, _ = find_peaks(masked_psd, height=ratio * apsd[sel].max())
    peaks = peaks[np.argsort(masked_psd[peaks])[::-1][:max_peaks]]
    for p in peaks:
        for h in harmonics:
            mask |= np.abs(freqs - h * af[p]) <= bandwidth_hz
    return mask


def track_peak(
    freqs,
    psd,
    prev_hr=None,
    low_bpm=40.0,
    high_bpm=200.0,
    max_jump_bpm=None,
    peak_halfwidth_hz=0.1,
):
    """Pick the heart-rate peak and a spectral confidence in [0, 1].

    Confidence is the share of in-band power within `peak_halfwidth_hz` of the chosen
    peak. If `prev_hr` is given, the search is limited to +/- `max_jump_bpm` around it
    unless that range holds no power.
    """
    bpm = np.asarray(freqs) * 60.0
    band = (bpm >= low_bpm) & (bpm <= high_bpm)
    total = float(np.sum(psd[band])) if band.any() else 0.0
    if total <= 1e-18:
        return float("nan"), 0.0
    cand = band.copy()
    if prev_hr is not None and np.isfinite(prev_hr) and max_jump_bpm:
        near_prev = band & (np.abs(bpm - prev_hr) <= max_jump_bpm)
        if np.sum(psd[near_prev]) > 1e-18:
            cand = near_prev
    idx = np.flatnonzero(cand)[np.argmax(psd[cand])]
    f0 = freqs[idx]
    near = band & (np.abs(freqs - f0) <= peak_halfwidth_hz)
    conf = float(np.sum(psd[near]) / total)
    return float(bpm[idx]), min(conf, 1.0)

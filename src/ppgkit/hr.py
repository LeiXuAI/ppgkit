import numpy as np
from scipy.signal import welch

from .filters import bandpass, detect_beats


def sliding_windows(x, fs, win_s=8.0, step_s=2.0):
    """Yield (start_index, window) pairs. Matches the 8 s / 2 s protocol of PPG-DaLiA."""
    win = int(win_s * fs)
    step = int(step_s * fs)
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
    """Heart rate in bpm from the dominant spectral peak in the plausible HR band."""
    f = bandpass(window, fs)
    nper = min(len(f), int(fs * 8))
    freqs, psd = welch(f, fs=fs, nperseg=nper, nfft=8192)
    band = (freqs >= low_bpm / 60.0) & (freqs <= high_bpm / 60.0)
    if not band.any():
        return float("nan")
    return float(60.0 * freqs[band][np.argmax(psd[band])])

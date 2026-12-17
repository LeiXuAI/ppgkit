import numpy as np
from scipy.signal import butter, filtfilt, find_peaks, peak_prominences


def bandpass(x, fs, low=0.5, high=8.0, order=3):
    """Zero-phase Butterworth band-pass for PPG."""
    x = np.asarray(x, dtype=float)
    nyq = fs / 2.0
    b, a = butter(order, [low / nyq, min(high / nyq, 0.99)], btype="band")
    return filtfilt(b, a, x)


def detect_beats(x, fs, max_hr=200.0, rel_prominence=0.4):
    """Return sample indices of systolic peaks.

    Candidate peaks are separated by at least the spacing set by `max_hr`. A candidate is
    kept if its prominence is at least `rel_prominence` times the 90th-percentile prominence
    of all candidates, so the threshold follows the window's own beat amplitude and the
    smaller diastolic peak is not mistaken for a beat.
    """
    x = np.asarray(x, dtype=float)
    min_dist = max(int(fs * 60.0 / max_hr), 1)
    peaks, _ = find_peaks(x, distance=min_dist)
    if len(peaks) == 0:
        return peaks
    prom = peak_prominences(x, peaks)[0]
    ref = np.percentile(prom, 90)
    if ref <= 1e-12:
        return peaks[:0]
    return peaks[prom >= rel_prominence * ref]


def signal_quality(x, fs, peaks=None):
    """Template-correlation signal quality index in [0, 1].

    Compares each beat-centred segment with the mean beat. Higher is cleaner.
    Returns 0.0 when there are too few beats to judge.
    """
    x = np.asarray(x, dtype=float)
    if peaks is None:
        peaks = detect_beats(x, fs)
    if len(peaks) < 4:
        return 0.0
    half = int(0.4 * fs)
    segs = [x[p - half : p + half] for p in peaks if p - half >= 0 and p + half <= len(x)]
    if len(segs) < 3:
        return 0.0
    segs = np.stack(segs)
    template = segs.mean(axis=0)
    if np.std(template) < 1e-12:
        return 0.0
    corr = [np.corrcoef(s, template)[0, 1] for s in segs if np.std(s) > 1e-12]
    if not corr:
        return 0.0
    return float(np.clip(np.mean(corr), 0.0, 1.0))

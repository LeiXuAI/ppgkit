import numpy as np

from ppgkit import beat_features, features_table, mean_beat, synth_ppg
from ppgkit.filters import bandpass, detect_beats


def _clean():
    x, _ = synth_ppg(duration_s=60, hr_bpm=75, noise=0.01, seed=0)
    f = bandpass(x, 64.0)
    return f, detect_beats(f, 64.0)


def test_features_match_synthetic_ground_truth():
    f, peaks = _clean()
    beats = beat_features(f, 64.0, peaks, filtered=True)
    assert len(beats) >= 0.9 * (len(peaks) - 2)
    tab = features_table(beats)
    # Synthetic beat: diastolic Gaussian is centred 0.28 s after the systolic one.
    found = ~np.isnan(tab["peak_to_diastolic_s"])
    assert found.mean() > 0.9
    assert abs(np.nanmedian(tab["peak_to_diastolic_s"]) - 0.28) < 0.06
    assert 0.1 < np.median(tab["rise_time_s"]) < 0.4
    # Beats are identical apart from noise, so amplitude should be very consistent.
    assert np.std(tab["amplitude"]) / np.mean(tab["amplitude"]) < 0.1
    # The notch lies between foot level and peak, below the diastolic peak's neighbourhood.
    assert 0.0 < np.nanmedian(tab["notch_ratio"]) < 1.0


def test_indices_are_ordered_within_each_beat():
    f, peaks = _clean()
    for b in beat_features(f, 64.0, peaks, filtered=True):
        assert b.foot < b.peak
        if b.notch >= 0:
            assert b.peak < b.notch
        if b.diastolic >= 0:
            assert b.notch < b.diastolic


def test_noise_degrades_but_does_not_crash():
    x, _ = synth_ppg(duration_s=30, hr_bpm=75, noise=1.5, seed=1)
    beats = beat_features(x, 64.0)
    tab = features_table(beats)
    assert set(tab) >= {"amplitude", "rise_time_s", "peak"}


def test_mean_beat_shape():
    f, peaks = _clean()
    t, m, s, n = mean_beat(f, 64.0, peaks, filtered=True)
    assert n > 30 and m.shape == t.shape == s.shape
    assert abs(t[np.argmax(m)]) < 0.05  # normalised mean beat peaks at the alignment point
    assert np.nanmax(s) < 0.2  # identical beats, little spread


def test_diastolic_peaks_are_not_counted_as_beats():
    from ppgkit import synth_session

    ppg, _, ref = synth_session(duration_s=60, hr_start=72, hr_end=78, motion=0.0, noise=0.05, seed=11)
    peaks = detect_beats(bandpass(ppg, 64.0), 64.0)
    expected = 60 * ref.mean() / 60
    assert abs(len(peaks) - expected) <= 3

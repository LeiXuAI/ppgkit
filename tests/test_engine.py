import numpy as np
import pytest

from ppgkit import EngineConfig, HeartRateEngine, hr_from_spectrum, mae, sliding_windows, synth_session


def run(ppg, acc=None, chunk=None, **cfg):
    eng = HeartRateEngine(EngineConfig(fs=64.0, **cfg))
    if chunk is None:
        return eng.push(ppg, acc)
    out = []
    for i in range(0, len(ppg), chunk):
        a = None if acc is None else acc[i : i + chunk]
        out += eng.push(ppg[i : i + chunk], a)
    return out


def test_clean_signal_tracks_ramp():
    ppg, acc, ref = synth_session(duration_s=120, hr_start=65, hr_end=95, motion=0.0, seed=3)
    ests = run(ppg, acc)
    hr = np.array([e.hr_bpm for e in ests])
    assert len(ests) == len(ref)
    assert mae(hr, ref) < 3.0


def test_motion_with_accelerometer_beats_naive_baseline():
    ppg, acc, ref = synth_session(duration_s=150, hr_start=70, hr_end=80, motion=0.6, motion_hz=2.0, seed=1)
    ests = run(ppg, acc)
    hr = np.array([e.hr_bpm for e in ests])
    base = np.array([hr_from_spectrum(w, 64.0) for _, w in sliding_windows(ppg, 64.0)])
    assert mae(hr, ref) < 5.0
    assert mae(base, ref) > 20.0  # the naive estimator locks onto the 2 Hz artifact


def test_chunked_input_matches_single_push():
    ppg, acc, _ = synth_session(duration_s=60, motion=0.4, seed=2)
    a = run(ppg, acc)
    b = run(ppg, acc, chunk=100)
    assert len(a) == len(b)
    np.testing.assert_allclose([e.hr_bpm for e in a], [e.hr_bpm for e in b], equal_nan=True)


def test_no_output_before_first_window():
    ppg, acc, _ = synth_session(duration_s=7.0)
    assert run(ppg, acc) == []


def test_flat_signal_is_rejected_not_invented():
    ests = run(np.zeros(64 * 30))
    assert ests and all(np.isnan(e.hr_bpm) for e in ests)
    assert all(e.status == "low_confidence" for e in ests)


def test_dropout_is_held_then_released():
    ppg, acc, _ = synth_session(duration_s=60, hr_start=75, hr_end=75, motion=0.0, seed=4)
    ppg = ppg.copy()
    ppg[64 * 20 :] = 0.0  # sensor off from 20 s onward
    ests = run(ppg, acc, hold_s=4.0)
    statuses = [e.status for e in ests]
    assert "held" in statuses
    assert statuses[-1] == "low_confidence"
    assert np.isnan(ests[-1].hr_bpm)


def test_motion_flag_uses_threshold():
    ppg, acc, _ = synth_session(duration_s=40, motion=0.6, seed=5)
    flagged = run(ppg, acc, motion_thresh=0.1)
    unflagged = run(ppg, acc, motion_thresh=None)
    assert any(e.motion for e in flagged)
    assert not any(e.motion for e in unflagged)


def test_invalid_config():
    with pytest.raises(ValueError):
        EngineConfig(smooth_alpha=0.0)
    with pytest.raises(ValueError):
        EngineConfig(hr_min=100, hr_max=50)


def test_accelerometer_noise_is_not_treated_as_motion():
    ppg, acc, ref = synth_session(duration_s=150, hr_start=60, hr_end=75, motion=0.0, motion_hz=1.6, seed=0)
    with_acc = np.array([e.hr_bpm for e in run(ppg, acc)])
    without = np.array([e.hr_bpm for e in run(ppg)])
    assert mae(with_acc, ref) < 1.0
    assert abs(mae(with_acc, ref) - mae(without, ref)) < 0.5

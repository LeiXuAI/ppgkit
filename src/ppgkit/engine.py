from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .config import EngineConfig
from .filters import bandpass, signal_quality
from .hr import motion_mask, ppg_spectrum, track_peak

OK, HELD, LOW_CONFIDENCE = "ok", "held", "low_confidence"


@dataclass(frozen=True)
class Estimate:
    """One heart-rate output.

    status is "ok" (fresh estimate), "held" (previous value kept after a rejected
    window) or "low_confidence" (no usable value; hr_bpm is nan).
    """

    t_s: float
    hr_bpm: float
    confidence: float
    sqi: float
    motion_level: float
    motion: bool
    status: str


def _magnitude(acc):
    a = np.asarray(acc, dtype=float)
    if a.ndim == 1:
        return a
    return np.linalg.norm(a.reshape(len(a), -1), axis=1)


class HeartRateEngine:
    """Streaming, motion-aware heart-rate estimator.

    Push PPG (and optionally accelerometer) samples in chunks of any size. Every
    `step_s` seconds, once `win_s` seconds are buffered, an :class:`Estimate` is
    returned. PPG and accelerometer chunks must cover the same time span.
    """

    def __init__(self, config: EngineConfig | None = None):
        self.cfg = config or EngineConfig()
        self._afs = self.cfg.acc_fs or self.cfg.fs
        self._win = int(round(self.cfg.win_s * self.cfg.fs))
        self._step = int(round(self.cfg.step_s * self.cfg.fs))
        self.reset()

    def reset(self):
        self._ppg = np.empty(0)
        self._acc = np.empty(0)
        self._off = 0  # absolute index of _ppg[0]
        self._aoff = 0  # absolute index of _acc[0]
        self._n = 0
        self._next = self._win
        self._prev = float("nan")
        self._smooth = float("nan")
        self._lost_s = 0.0

    def push(self, ppg, acc=None):
        """Add samples and return the list of estimates that became available."""
        ppg = np.asarray(ppg, dtype=float).ravel()
        self._ppg = np.concatenate([self._ppg, ppg])
        self._n += ppg.size
        if acc is not None:
            mag = _magnitude(acc)
            self._acc = np.concatenate([self._acc, mag])
        out = []
        while self._next <= self._n:
            lo = self._next - self._win - self._off
            w = self._ppg[lo : self._next - self._off]
            out.append(self._estimate(w, self._acc_window(self._next), self._next / self.cfg.fs))
            self._next += self._step
        keep_from = self._next - self._win
        if keep_from > self._off:
            self._ppg = self._ppg[keep_from - self._off :]
            self._off = keep_from
        a_keep = int(round(keep_from * self._afs / self.cfg.fs))
        if a_keep > self._aoff and self._acc.size:
            self._acc = self._acc[a_keep - self._aoff :]
            self._aoff = a_keep
        return out

    def _acc_window(self, end):
        a_end = int(round(end * self._afs / self.cfg.fs))
        a_start = a_end - int(round(self.cfg.win_s * self._afs))
        if a_start < self._aoff or a_end - self._aoff > self._acc.size:
            return None
        seg = self._acc[a_start - self._aoff : a_end - self._aoff]
        if seg.size < 2:
            return None
        grid = np.linspace(0.0, 1.0, self._win)
        return np.interp(grid, np.linspace(0.0, 1.0, seg.size), seg)

    def _estimate(self, w, acc_w, t_end):
        cfg = self.cfg
        freqs, psd = ppg_spectrum(w, cfg.fs)
        band = (freqs * 60 >= cfg.hr_min) & (freqs * 60 <= cfg.hr_max)
        use = psd
        motion_level = 0.0
        if acc_w is not None:
            motion_level = float(np.std(acc_w))
            mask = motion_mask(
                freqs,
                acc_w,
                cfg.fs,
                cfg.acc_suppress_ratio,
                cfg.acc_bandwidth_hz,
                min_peak_to_median=cfg.acc_min_peak_to_median,
            )
            if mask.any():
                masked = np.where(mask, 0.0, psd)
                if masked[band].sum() >= 0.05 * psd[band].sum():
                    use = masked
        motion = bool(
            cfg.motion_thresh is not None and acc_w is not None and motion_level > cfg.motion_thresh
        )
        hr, conf = track_peak(freqs, use, self._prev, cfg.hr_min, cfg.hr_max, cfg.max_jump_bpm)
        sqi = signal_quality(bandpass(w, cfg.fs), cfg.fs)

        if np.isfinite(hr) and conf >= cfg.conf_min:
            self._lost_s = 0.0
            self._prev = hr
            a = cfg.smooth_alpha
            self._smooth = hr if not np.isfinite(self._smooth) else a * hr + (1 - a) * self._smooth
            return Estimate(t_end, self._smooth, conf, sqi, motion_level, motion, OK)

        self._lost_s += cfg.step_s
        if self._lost_s <= cfg.hold_s and np.isfinite(self._smooth):
            return Estimate(t_end, self._smooth, conf, sqi, motion_level, motion, HELD)
        self._prev = float("nan")
        self._smooth = float("nan")
        return Estimate(t_end, float("nan"), conf, sqi, motion_level, motion, LOW_CONFIDENCE)

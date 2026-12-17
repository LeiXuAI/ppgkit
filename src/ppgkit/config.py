from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class EngineConfig:
    """Settings for :class:`ppgkit.HeartRateEngine`.

    Units: seconds, Hz and beats per minute. Accelerometer values may be in any unit;
    only relative spectral content and ``motion_thresh`` depend on the scale.
    """

    fs: float = 64.0  # PPG sampling rate
    acc_fs: float | None = None  # accelerometer rate; None means same as fs
    win_s: float = 8.0  # analysis window
    step_s: float = 2.0  # output interval
    hr_min: float = 40.0
    hr_max: float = 200.0
    max_jump_bpm: float = 12.0  # tracking limit between consecutive outputs
    smooth_alpha: float = 0.6  # weight of the newest estimate (1.0 = no smoothing)
    conf_min: float = 0.2  # below this spectral confidence, an estimate is rejected
    hold_s: float = 6.0  # keep the last value this long after rejections, then report nan
    acc_suppress_ratio: float = 0.2  # accelerometer peaks above this fraction of the max are removed
    acc_bandwidth_hz: float = 0.15  # half-width of the removed band around each peak
    acc_min_peak_to_median: float = 30.0  # accelerometer peak must stand this far above its noise floor
    motion_thresh: float | None = None  # std of accelerometer magnitude that sets the motion flag

    def __post_init__(self):
        if self.fs <= 0 or self.win_s <= 0 or self.step_s <= 0:
            raise ValueError("fs, win_s and step_s must be positive")
        if not 0 < self.smooth_alpha <= 1:
            raise ValueError("smooth_alpha must be in (0, 1]")
        if self.hr_min >= self.hr_max:
            raise ValueError("hr_min must be below hr_max")

from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np

from .config import EngineConfig
from .engine import HeartRateEngine
from .hr import hr_from_spectrum, sliding_windows
from .metrics import bootstrap_ci, mae


@dataclass
class Session:
    """One recording with window-level reference heart rate (bpm)."""

    ppg: np.ndarray
    fs: float
    ref_hr: np.ndarray
    acc: np.ndarray | None = None
    acc_fs: float | None = None


def evaluate_session(sess: Session, cfg: EngineConfig | None = None) -> dict:
    """Run the engine and the naive spectral baseline on one session."""
    cfg = replace(cfg or EngineConfig(), fs=sess.fs, acc_fs=sess.acc_fs or sess.fs)
    ests = HeartRateEngine(cfg).push(sess.ppg, sess.acc)
    hr = np.array([e.hr_bpm for e in ests], dtype=float)
    ref = np.asarray(sess.ref_hr, dtype=float)
    n = min(len(hr), len(ref))
    if n == 0:
        return {"n_windows": 0, "coverage": float("nan"), "mae": float("nan"), "baseline_mae": float("nan")}
    base = np.array(
        [hr_from_spectrum(w, sess.fs) for _, w in sliding_windows(sess.ppg, sess.fs, cfg.win_s, cfg.step_s)]
    )
    return {
        "n_windows": int(n),
        "coverage": float(np.mean(np.isfinite(hr[:n]))),
        "mae": mae(hr[:n], ref[:n]),
        "baseline_mae": mae(base[:n], ref[:n]),
    }


def evaluate_dataset(sessions: dict[str, Session], cfg: EngineConfig | None = None) -> dict:
    """Per-subject results plus subject-level summary with bootstrap 95% intervals.

    Intervals are computed over subjects, not windows, because windows from one subject
    are strongly correlated.
    """
    per = {name: evaluate_session(s, cfg) for name, s in sessions.items()}
    maes = np.array([r["mae"] for r in per.values()])
    bases = np.array([r["baseline_mae"] for r in per.values()])
    covs = np.array([r["coverage"] for r in per.values()])
    return {
        "per_subject": per,
        "summary": {
            "n_subjects": len(per),
            "mae": float(np.nanmean(maes)) if len(maes) else float("nan"),
            "mae_ci": bootstrap_ci(maes) if len(maes) > 1 else (float("nan"), float("nan")),
            "baseline_mae": float(np.nanmean(bases)) if len(bases) else float("nan"),
            "baseline_ci": bootstrap_ci(bases) if len(bases) > 1 else (float("nan"), float("nan")),
            "coverage": float(np.nanmean(covs)) if len(covs) else float("nan"),
        },
    }


def render_markdown(result: dict, title: str = "Heart-rate evaluation") -> str:
    s = result["summary"]
    b, e = s["baseline_ci"], s["mae_ci"]
    lines = [
        f"# {title}",
        "",
        f"Subjects: {s['n_subjects']}. Intervals are 95% bootstrap over subjects.",
        "",
        "| Method | MAE (bpm) | 95% CI | Coverage |",
        "|---|---|---|---|",
        f"| Naive spectral baseline | {s['baseline_mae']:.2f} | [{b[0]:.2f}, {b[1]:.2f}] | 100% |",
        f"| PPGKit engine | {s['mae']:.2f} | [{e[0]:.2f}, {e[1]:.2f}] | {100 * s['coverage']:.0f}% |",
        "",
        "Engine MAE is computed on windows where it returns a value (coverage); "
        "the baseline always returns one.",
        "",
        "| Subject | Windows | Coverage | Engine MAE | Baseline MAE |",
        "|---|---|---|---|---|",
    ]
    for name, r in result["per_subject"].items():
        lines.append(
            f"| {name} | {r['n_windows']} | {100 * r['coverage']:.0f}% "
            f"| {r['mae']:.2f} | {r['baseline_mae']:.2f} |"
        )
    return "\n".join(lines) + "\n"

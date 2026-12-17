"""Phase 1 baseline: classical heart rate estimation from PPG.

Runs on synthetic PPG by default so the pipeline can be tested without data.
Use --dataset ppg_dalia --root data/ppg_dalia for the real experiment.
"""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ppgkit import bland_altman, hr_from_peaks, hr_from_spectrum, mae, sliding_windows, synth_ppg  # noqa: E402


def run_synthetic():
    rows = []
    for motion in (0.0, 0.6):
        x, _ = synth_ppg(duration_s=120, hr_bpm=75, motion=motion, seed=1)
        ref, p_peaks, p_spec = [], [], []
        for _, w in sliding_windows(x, 64.0):
            ref.append(75.0)
            p_peaks.append(hr_from_peaks(w, 64.0))
            p_spec.append(hr_from_spectrum(w, 64.0))
        rows.append((motion, mae(p_peaks, ref), mae(p_spec, ref), bland_altman(p_spec, ref)))
    print("motion | MAE peaks | MAE spectrum | Bland-Altman (spectrum)")
    for m, a, b, ba in rows:
        print(f"{m:>5.1f}  | {a:9.2f} | {b:12.2f} | bias {ba[0]:.2f}, LoA [{ba[1]:.2f}, {ba[2]:.2f}]")


def run_ppg_dalia(root, subjects):
    from ppgkit.datasets import load_ppg_dalia_subject

    for s in subjects:
        d = load_ppg_dalia_subject(root, s)
        preds = [hr_from_spectrum(w, d["fs_bvp"]) for _, w in sliding_windows(d["bvp"], d["fs_bvp"])]
        n = min(len(preds), len(d["hr"]))
        print(f"S{s}: MAE {mae(preds[:n], d['hr'][:n]):.2f} bpm over {n} windows")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default="synthetic", choices=["synthetic", "ppg_dalia"])
    ap.add_argument("--root", default="data/ppg_dalia")
    ap.add_argument("--subjects", type=int, nargs="*", default=list(range(1, 16)))
    args = ap.parse_args()
    if args.dataset == "synthetic":
        run_synthetic()
    else:
        run_ppg_dalia(args.root, args.subjects)

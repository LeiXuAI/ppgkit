from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

from . import __version__
from .config import EngineConfig
from .engine import HeartRateEngine
from .evaluate import Session, evaluate_dataset, render_markdown
from .synthetic import synth_session


def _synthetic_sessions(n=6):
    sessions = {}
    for i in range(n):
        motion = 0.0 if i % 3 == 0 else 0.6
        ppg, acc, ref = synth_session(
            duration_s=150,
            hr_start=60 + 5 * i,
            hr_end=75 + 5 * i,
            motion=motion,
            motion_hz=1.6 + 0.2 * (i % 4),
            seed=i,
        )
        sessions[f"synthetic-{i}"] = Session(ppg, 64.0, ref, acc, 64.0)
    return sessions


def _dalia_sessions(root, subjects):
    from .datasets import load_ppg_dalia_subject

    sessions = {}
    for s in subjects:
        d = load_ppg_dalia_subject(root, s)
        sessions[f"S{s}"] = Session(d["bvp"], d["fs_bvp"], d["hr"], d["acc"], d["fs_acc"])
    return sessions


def cmd_demo(_args):
    result = evaluate_dataset(_synthetic_sessions())
    print(render_markdown(result, "Synthetic demo (pipeline check, not a performance claim)"))
    return 0


def cmd_eval(args):
    if args.dataset == "synthetic":
        sessions = _synthetic_sessions()
    else:
        sessions = _dalia_sessions(args.root, args.subjects)
    result = evaluate_dataset(sessions)
    text = render_markdown(result, f"Heart-rate evaluation: {args.dataset}")
    if args.out:
        Path(args.out).write_text(text)
        print(f"wrote {args.out}")
    else:
        print(text)
    return 0


def _load_csv(path, delimiter):
    try:
        return np.loadtxt(path, delimiter=delimiter, ndmin=2)
    except ValueError:
        return np.loadtxt(path, delimiter=delimiter, ndmin=2, skiprows=1)


def cmd_run(args):
    data = _load_csv(args.input, args.delimiter)
    ppg = data[:, args.ppg_col]
    acc = data[:, args.acc_cols] if args.acc_cols else None
    cfg = EngineConfig(fs=args.fs, acc_fs=args.fs)
    out = sys.stdout if args.out is None else open(args.out, "w")
    try:
        print("t_s,hr_bpm,confidence,sqi,motion_level,motion,status", file=out)
        for e in HeartRateEngine(cfg).push(ppg, acc):
            print(
                f"{e.t_s:.1f},{e.hr_bpm:.2f},{e.confidence:.3f},{e.sqi:.3f},{e.motion_level:.4f},{int(e.motion)},{e.status}",
                file=out,
            )
    finally:
        if out is not sys.stdout:
            out.close()
    return 0


def build_parser():
    p = argparse.ArgumentParser(prog="ppgkit", description="Motion-aware heart-rate estimation from PPG.")
    p.add_argument("--version", action="version", version=f"ppgkit {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("demo", help="Run the synthetic pipeline check").set_defaults(func=cmd_demo)

    r = sub.add_parser("run", help="Estimate heart rate from a CSV file")
    r.add_argument("input")
    r.add_argument("--fs", type=float, required=True, help="Sampling rate of every column, in Hz")
    r.add_argument("--ppg-col", type=int, default=0)
    r.add_argument("--acc-cols", type=int, nargs="*", default=[], help="Accelerometer column indices")
    r.add_argument("--delimiter", default=",")
    r.add_argument("--out", help="Output CSV path (default: stdout)")
    r.set_defaults(func=cmd_run)

    e = sub.add_parser("eval", help="Evaluate on a dataset")
    e.add_argument("--dataset", choices=["synthetic", "ppg_dalia"], default="synthetic")
    e.add_argument("--root", default="data/ppg_dalia")
    e.add_argument("--subjects", type=int, nargs="*", default=list(range(1, 16)))
    e.add_argument("--out", help="Write the Markdown report to this path")
    e.set_defaults(func=cmd_eval)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())

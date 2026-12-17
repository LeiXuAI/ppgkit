"""Dataset loaders (stubs to adapt to your local copies).

Download the data yourself and respect each dataset's license. Check the file layout
against your copy before relying on these loaders.
"""

import pickle
from pathlib import Path

import numpy as np


def load_ppg_dalia_subject(root, subject):
    """Load one PPG-DaLiA subject from <root>/S<k>/S<k>.pkl.

    Returns a dict with wrist BVP (64 Hz), wrist ACC (32 Hz), the reference HR labels
    (one per 8 s window, 2 s shift) and the activity labels.
    """
    path = Path(root) / f"S{subject}" / f"S{subject}.pkl"
    with open(path, "rb") as f:
        d = pickle.load(f, encoding="latin1")
    wrist = d["signal"]["wrist"]
    return {
        "bvp": np.asarray(wrist["BVP"]).ravel(),
        "acc": np.asarray(wrist["ACC"]),
        "fs_bvp": 64.0,
        "fs_acc": 32.0,
        "hr": np.asarray(d["label"]).ravel(),
        "activity": np.asarray(d["activity"]).ravel(),
    }


def load_wesad_subject(root, subject):
    """Load one WESAD subject from <root>/S<k>/S<k>.pkl (wrist BVP 64 Hz)."""
    path = Path(root) / f"S{subject}" / f"S{subject}.pkl"
    with open(path, "rb") as f:
        d = pickle.load(f, encoding="latin1")
    wrist = d["signal"]["wrist"]
    return {
        "bvp": np.asarray(wrist["BVP"]).ravel(),
        "acc": np.asarray(wrist["ACC"]),
        "fs_bvp": 64.0,
        "labels": np.asarray(d["label"]).ravel(),
    }


def load_mimic_record(path):
    """Load a MIMIC waveform record with the `wfdb` package (pip install wfdb).

    Returns (signals, fs, channel_names). Pick records that contain both ECG and PPG
    channels (for example lead II and PLETH) for pulse arrival time work.
    """
    import wfdb

    rec = wfdb.rdrecord(str(path))
    return rec.p_signal, rec.fs, rec.sig_name

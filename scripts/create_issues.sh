#!/usr/bin/env bash
# Create milestones and one issue per roadmap task in the current repository.
# Prerequisites: gh auth login, and run from inside the cloned repository.
set -euo pipefail

mk() { gh api "repos/{owner}/{repo}/milestones" -f title="$1" -f description="$2" >/dev/null 2>&1 || true; }
issue() { gh issue create --title "$2" --milestone "$1" --body "$3" >/dev/null && echo "created: $2"; }

M1="Phase 1: PPG fundamentals and motion robustness"
M2="Phase 2: Cardiovascular outputs"
M3="Phase 3: Efficiency and emulated on-device inference"
M4="Phase 4: Validation"
M5="Phase 5: Packaging"
mk "$M1" "Weeks 1-3"; mk "$M2" "Weeks 4-6"; mk "$M3" "Weeks 7-9"; mk "$M4" "Weeks 10-11"; mk "$M5" "Week 12"

issue "$M1" "Read about PPG waveform morphology" "Foot, systolic peak, dicrotic notch, diastolic peak."
issue "$M1" "Filtering, beat detection and signal quality index" "Extend src/ppgkit; add tests."
issue "$M1" "Classical HR and HRV baseline on PPG-DaLiA" "experiments/01_hr_baseline.py; report rest vs motion."
issue "$M1" "Accelerometer-referenced motion artifact suppression" "Adaptive filter using the ACC channels."
issue "$M1" "Small neural HR model vs baseline" "Subject-independent split."
issue "$M2" "Pulse arrival time from ECG and PPG on MIMIC" "Check MIMIC access first."
issue "$M2" "Pulse wave features" "Second derivative, notch timing, and their limits."
issue "$M2" "HRV time, frequency and nonlinear measures" "Compare against reference."
issue "$M2" "Note: why cuff-less BP generalizes poorly" "Short write-up with references."
issue "$M3" "Quantization (post-training and QAT)" "PyTorch."
issue "$M3" "ONNX export and ONNX Runtime latency" "experiments/03_quantize_export.py; single thread."
issue "$M3" "Optional: run on a Raspberry Pi class board" "Only if a board is available."
issue "$M4" "Leave-one-subject-out evaluation" "Per-subject results."
issue "$M4" "Bland-Altman and confidence intervals" "Bootstrap over subjects."
issue "$M4" "Cross-dataset test" "Train PPG-DaLiA, test WESAD, then MIMIC."
issue "$M4" "Sensor-realism augmentation" "Motion, baseline wander, amplitude drift, dropped samples."
issue "$M5" "README results table and reproducibility" "Fixed seeds, scripts, environment."
issue "$M5" "One-page summary for the CV" "Link from the CV."

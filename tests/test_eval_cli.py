import numpy as np

from ppgkit import Session, evaluate_dataset, render_markdown, synth_session
from ppgkit.cli import main


def test_evaluate_dataset_reports_improvement_under_motion():
    sessions = {}
    for i in range(4):
        ppg, acc, ref = synth_session(
            duration_s=120, hr_start=65 + 5 * i, hr_end=75 + 5 * i, motion=0.6, seed=i
        )
        sessions[f"s{i}"] = Session(ppg, 64.0, ref, acc, 64.0)
    res = evaluate_dataset(sessions)
    s = res["summary"]
    assert s["n_subjects"] == 4
    assert s["mae"] < s["baseline_mae"]
    assert 0.0 < s["coverage"] <= 1.0
    text = render_markdown(res)
    assert "PPGKit engine" in text and "s3" in text


def test_cli_demo_and_eval(capsys, tmp_path):
    assert main(["demo"]) == 0
    assert "Synthetic demo" in capsys.readouterr().out
    out = tmp_path / "report.md"
    assert main(["eval", "--dataset", "synthetic", "--out", str(out)]) == 0
    assert out.read_text().startswith("# Heart-rate evaluation")


def test_cli_run_csv(tmp_path, capsys):
    ppg, acc, _ = synth_session(duration_s=30, hr_start=72, hr_end=72, motion=0.0, seed=7)
    path = tmp_path / "rec.csv"
    np.savetxt(path, np.column_stack([ppg, acc]), delimiter=",", header="ppg,ax,ay,az", comments="")
    assert main(["run", str(path), "--fs", "64", "--acc-cols", "1", "2", "3"]) == 0
    lines = capsys.readouterr().out.strip().splitlines()
    assert lines[0].startswith("t_s,hr_bpm")
    hrs = [float(row.split(",")[1]) for row in lines[1:]]
    assert len(hrs) >= 10 and abs(np.nanmedian(hrs) - 72) < 3

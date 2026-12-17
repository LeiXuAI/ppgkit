"""Phase 3: quantize a small HR model, export to ONNX, measure size and latency.

Requires torch (pip install torch). The model here is an untrained placeholder so the
export and measurement pipeline can be checked; replace it with your trained model and
report accuracy before and after quantization on held-out subjects.
"""

import time
from pathlib import Path

import numpy as np
import onnxruntime as ort
import torch
import torch.nn as nn

WIN = 512  # 8 s at 64 Hz


class TinyHR(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv1d(1, 16, 7, stride=2, padding=3), nn.ReLU(),
            nn.Conv1d(16, 32, 7, stride=2, padding=3), nn.ReLU(),
            nn.AdaptiveAvgPool1d(1), nn.Flatten(), nn.Linear(32, 1),
        )

    def forward(self, x):
        return self.net(x)


def latency_ms(path, n=200):
    so = ort.SessionOptions()
    so.intra_op_num_threads = 1
    sess = ort.InferenceSession(str(path), so, providers=["CPUExecutionProvider"])
    x = np.random.randn(1, 1, WIN).astype(np.float32)
    for _ in range(20):
        sess.run(None, {"ppg": x})
    t0 = time.perf_counter()
    for _ in range(n):
        sess.run(None, {"ppg": x})
    return 1000 * (time.perf_counter() - t0) / n


def main(out="results"):
    Path(out).mkdir(exist_ok=True)
    model = TinyHR().eval()
    fp32 = Path(out) / "tinyhr_fp32.onnx"
    dummy = torch.randn(1, 1, WIN)
    torch.onnx.export(model, dummy, str(fp32), input_names=["ppg"], output_names=["hr"], opset_version=17)

    from onnxruntime.quantization import QuantType, quantize_dynamic

    int8 = Path(out) / "tinyhr_int8.onnx"
    quantize_dynamic(str(fp32), str(int8), weight_type=QuantType.QInt8)

    for name, p in (("fp32", fp32), ("int8", int8)):
        print(f"{name}: {p.stat().st_size / 1024:.1f} KiB, {latency_ms(p):.3f} ms/window (1 thread)")


if __name__ == "__main__":
    main()

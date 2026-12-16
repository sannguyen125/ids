"""Kiểm tra môi trường dự án: đúng Python của .venv, đủ thư viện, GPU + CUDA chạy được.

Chạy:  .venv/bin/python scripts/check_env.py
Trả về mã thoát 0 nếu mọi thứ ổn, 1 nếu có lỗi (để dùng trong script khác).
"""
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
loi = []


def ok(msg):
    print(f"  [OK]  {msg}")


def fail(msg):
    print(f"  [LỖI] {msg}")
    loi.append(msg)


print("== Python")
if Path(sys.prefix).resolve() == (ROOT / ".venv").resolve():
    ok(f"đang dùng .venv của dự án, Python {sys.version.split()[0]}")
else:
    fail(f"không phải .venv của dự án (sys.prefix={sys.prefix})")

print("== Thư viện (so với requirements.txt)")
import importlib.metadata as md

for line in (ROOT / "requirements.txt").read_text().splitlines():
    line = line.split("#")[0].strip()
    if "==" not in line:
        continue
    name, want = line.split("==")
    try:
        have = md.version(name)
        (ok if have == want else fail)(f"{name} {have}" + ("" if have == want else f" (cần {want})"))
    except md.PackageNotFoundError:
        fail(f"{name} chưa cài")

print("== GPU / CUDA")
import torch

if not torch.cuda.is_available():
    fail("torch không thấy GPU")
else:
    p = torch.cuda.get_device_properties(0)
    ok(f"{p.name}, {p.total_memory / 2**30:.1f} GB, compute capability {p.major}.{p.minor}, CUDA {torch.version.cuda}")
    # Phép nhân ma trận thật trên GPU, so với CPU để chắc kết quả đúng
    a = torch.randn(512, 512, generator=torch.Generator().manual_seed(0))
    diff = (a.cuda() @ a.cuda()).cpu().sub(a @ a).abs().max().item()
    (ok if diff < 1e-2 else fail)(f"matmul GPU khớp CPU (sai lệch lớn nhất {diff:.1e})")

import numpy as np
import xgboost as xgb

try:
    X = np.random.default_rng(0).random((20000, 10), dtype=np.float32)
    y = (X[:, 0] > 0.5).astype(int)
    t = time.time()
    xgb.XGBClassifier(n_estimators=20, device="cuda", tree_method="hist").fit(X, y)
    ok(f"XGBoost train trên GPU ({time.time() - t:.1f}s)")
except Exception as e:  # noqa: BLE001
    fail(f"XGBoost GPU lỗi: {e}")

print("\nKẾT QUẢ:", "TẤT CẢ ỔN" if not loi else f"{len(loi)} lỗi")
sys.exit(1 if loi else 0)

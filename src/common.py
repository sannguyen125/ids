"""Cấu hình và hàm dùng chung cho toàn dự án.

- Đường dẫn, seed, thông tin 3 bộ dữ liệu.
- save_table / save_figure: lưu CSV/PNG kèm tệp .meta.json ghi commit git, seed,
  script tạo ra, thời điểm. Nhờ vậy mỗi con số trong RESULTS.md truy được nguồn gốc.
"""
from __future__ import annotations

import json
import os
import random
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROC = ROOT / "data" / "processed"
TABLES = ROOT / "results" / "tables"
FIGURES = ROOT / "results" / "figures"

SEED = 42  # seed duy nhất của cả dự án

# Thông tin 3 bộ dữ liệu. expected_* lấy từ lần kiểm tra ngày 16/12 (khớp bài báo gốc)
DATASETS = {
    "unsw": dict(name="NF-UNSW-NB15-v2", file="unsw/NF-UNSW-NB15-v2.csv",
                 expected_rows=2_390_275, expected_attacks=95_053),
    "cic2018": dict(name="NF-CSE-CIC-IDS2018-v2", file="cic2018/NF-CSE-CIC-IDS2018-v2.csv",
                    expected_rows=18_893_708, expected_attacks=2_258_141),
    "toniot": dict(name="NF-ToN-IoT-v2", file="toniot/NF-ToN-IoT-v2.csv",
                   expected_rows=16_940_496, expected_attacks=10_841_027),
}
LABEL, ATTACK = "Label", "Attack"
ID_COLS = ["IPV4_SRC_ADDR", "L4_SRC_PORT", "IPV4_DST_ADDR", "L4_DST_PORT"]  # định danh luồng
IP_COLS = ["IPV4_SRC_ADDR", "IPV4_DST_ADDR"]  # chuỗi, không đưa vào mô hình
# Cột phụ do 01_prepare thêm: KHÔNG BAO GIỜ được làm đặc trưng (seen_in_train tính từ tập train → rò rỉ)
AUX_COLS = [LABEL, ATTACK, "AttackGroup", "fhash", "seen_in_train"]


def feature_cols(df, drop_ports: bool = False) -> list[str]:
    """41 đặc trưng số (bỏ IP); drop_ports=True → 39 đặc trưng (bỏ cả port, dùng cho fhash)."""
    drop = set(AUX_COLS) | set(IP_COLS) | ({"L4_SRC_PORT", "L4_DST_PORT"} if drop_ports else set())
    cols = [c for c in df.columns if c not in drop]
    assert len(cols) == (39 if drop_ports else 41), cols
    return cols

# Gộp tên tấn công của 3 bộ về nhóm chung để so sánh khi chuyển mạng
ATTACK_GROUP = {
    "Benign": "Benign",
    # UNSW-NB15
    "Exploits": "Exploit", "Shellcode": "Exploit", "Fuzzers": "Fuzzing", "Generic": "Generic",
    "Reconnaissance": "Scan", "Analysis": "Scan", "DoS": "DoS", "Backdoor": "Backdoor/Bot", "Worms": "Malware",
    # CSE-CIC-IDS2018
    "DDOS attack-HOIC": "DDoS", "DDoS attacks-LOIC-HTTP": "DDoS", "DDOS attack-LOIC-UDP": "DDoS",
    "DoS attacks-Hulk": "DoS", "DoS attacks-GoldenEye": "DoS", "DoS attacks-SlowHTTPTest": "DoS",
    "DoS attacks-Slowloris": "DoS", "Bot": "Backdoor/Bot", "Infilteration": "Infiltration",
    "SSH-Bruteforce": "BruteForce", "FTP-BruteForce": "BruteForce",
    "Brute Force -Web": "Web", "Brute Force -XSS": "Web", "SQL Injection": "Web",
    # ToN-IoT
    "scanning": "Scan", "xss": "Web", "ddos": "DDoS", "password": "BruteForce", "dos": "DoS",
    "injection": "Web", "backdoor": "Backdoor/Bot", "mitm": "MITM", "ransomware": "Malware",
}


def set_seed(seed: int = SEED) -> None:
    """Cố định mọi nguồn ngẫu nhiên (Python, NumPy, PyTorch nếu có)."""
    random.seed(seed)
    np.random.seed(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)
    try:
        import torch
        torch.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)
    except ImportError:
        pass


def git_info() -> dict:
    """Commit hiện tại và việc cây làm việc có thay đổi chưa commit hay không."""
    def run(*args):
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    # dirty = code (src/, scripts/) có thay đổi hoặc tệp mới chưa commit → kết quả
    # không tái tạo được đúng từ commit ghi lại; cần commit rồi chạy lại.
    return {"commit": run("rev-parse", "--short", "HEAD") or "chưa-commit",
            "dirty": bool(run("status", "--porcelain", "--", "src", "scripts"))}


_GIT_AT_START = None  # trạng thái git lúc script bắt đầu chạy (code thật sự đã chạy), lấy ở lần lưu đầu tiên


def _write_meta(path: Path, extra: dict | None) -> None:
    meta = {"file": str(path.relative_to(ROOT)),
            "script": str(Path(sys.argv[0]).resolve().relative_to(ROOT)) if sys.argv[0] else "?",
            "args": sys.argv[1:], "seed": SEED,
            "created": datetime.now().isoformat(timespec="seconds"), **_GIT_AT_START, **(extra or {})}
    path.with_suffix(path.suffix + ".meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2))


def save_table(df, name: str, extra: dict | None = None, float_format: str = "%.10g") -> Path:
    """Lưu bảng vào results/tables/<name>.csv kèm <name>.csv.meta.json."""
    TABLES.mkdir(parents=True, exist_ok=True)
    path = TABLES / f"{name}.csv"
    df.to_csv(path, index=False, float_format=float_format)
    _write_meta(path, extra)
    return path


def save_figure(fig, name: str, extra: dict | None = None, dpi: int = 200) -> Path:
    """Lưu hình vào results/figures/<name>.png (dpi 200 đủ nét khi in)."""
    FIGURES.mkdir(parents=True, exist_ok=True)
    path = FIGURES / f"{name}.png"
    fig.savefig(path, dpi=dpi, bbox_inches="tight")
    _write_meta(path, extra)
    return path


# Màu cố định cho 3 mạng (bảng màu đã kiểm tra mù màu của skill dataviz) và kiểu hình chung
NET_COLORS = {"unsw": "#257de0", "cic2018": "#f47230", "toniot": "#00b894"}
SHORT = {"unsw": "UNSW", "cic2018": "CIC18", "toniot": "ToN"}


def plot_style() -> None:
    import matplotlib.pyplot as plt
    plt.rcParams.update({"figure.dpi": 100, "font.size": 9, "axes.edgecolor": "#c2c2c2",
                         "axes.labelcolor": "#666666", "xtick.color": "#666666", "ytick.color": "#666666",
                         "axes.spines.top": False, "axes.spines.right": False})


def load_split(key: str, split: str):
    """Đọc một tập đã chia (polars DataFrame)."""
    import polars as pl
    return pl.read_parquet(DATA_PROC / f"{key}_{split}.parquet")


# Ghi nhận commit ngay khi import (đầu mỗi lần chạy), không phải lúc lưu: nếu commit trong lúc đang chạy,
# meta vẫn ghi đúng phiên bản code đã chạy.
_GIT_AT_START = git_info()

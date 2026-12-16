"""Bước 1: lấy mẫu con rồi chia train/val/test (70/15/15) cho từng bộ dữ liệu.

Chạy: .venv/bin/python src/01_prepare.py
Ra:   data/processed/<bộ>_{train,val,test}.parquet
      results/tables/split_summary.csv, split_attacks.csv

- Lấy ~1 triệu dòng mỗi bộ, giữ tỉ lệ từng loại tấn công; loại hiếm giữ ít nhất 2000 dòng
  để đủ mẫu phân tích lỗi (DECISIONS D5).
- Chia phân tầng theo Attack (nên cũng phân tầng theo Label).
- Cột fhash: mã băm của 39 đặc trưng (bỏ IP, port). Hai dòng cùng fhash là trùng y hệt khi
  mô hình không dùng IP/port. seen_in_train = dòng val/test trùng với một dòng train (DECISIONS D10).
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import polars as pl
from sklearn.model_selection import train_test_split

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.common import (ATTACK, ATTACK_GROUP, DATA_PROC, DATA_RAW, DATASETS, LABEL, SEED,  # noqa: E402
                        feature_cols, save_table)

N_SAMPLE, MIN_PER_CLASS = 1_000_000, 2_000
SPLITS = {"train": 0.70, "val": 0.15, "test": 0.15}

DATA_PROC.mkdir(parents=True, exist_ok=True)
problems, summary, attacks = [], [], []

for key, d in DATASETS.items():
    print(f"== {d['name']}")
    df = pl.read_csv(DATA_RAW / d["file"])
    feats = feature_cols(df, drop_ports=True)
    # Ép mọi đặc trưng về Float64: polars đoán kiểu khác nhau giữa các bộ (vd FTP_COMMAND_RET_CODE),
    # làm fhash của cùng một giá trị khác nhau giữa các mạng
    df = df.with_columns(pl.col(feats).cast(pl.Float64))
    df = df.with_columns(pl.col(ATTACK).replace_strict(ATTACK_GROUP).alias("AttackGroup"),
                         pl.struct(feats).hash(seed=0).alias("fhash"))

    # 1) Lấy mẫu theo từng loại tấn công (duyệt theo tên đã sắp xếp để kết quả cố định)
    frac = N_SAMPLE / df.height
    raw_counts = dict(df[ATTACK].value_counts().iter_rows())
    want = {a: min(c, max(round(c * frac), MIN_PER_CLASS)) for a, c in raw_counts.items()}
    df = pl.concat([df.filter(pl.col(ATTACK) == a).sample(want[a], seed=SEED) for a in sorted(want)])
    df = df.sample(fraction=1.0, shuffle=True, seed=SEED)  # xáo để Parquet không xếp theo loại tấn công

    # 2) Chia 70 / 15 / 15: tách train trước, phần còn lại chia đôi thành val và test
    idx, y = np.arange(df.height), df[ATTACK].to_numpy()
    tr, rest = train_test_split(idx, test_size=0.30, stratify=y, random_state=SEED)
    va, te = train_test_split(rest, test_size=0.50, stratify=y[rest], random_state=SEED)
    parts = {"train": df[np.sort(tr)], "val": df[np.sort(va)], "test": df[np.sort(te)]}

    # 3) Đánh dấu dòng val/test trùng với train, ghi Parquet và thống kê
    train_hashes = parts["train"]["fhash"].unique().implode()
    for name, p in parts.items():
        p = p.with_columns(pl.col("fhash").is_in(train_hashes).alias("seen_in_train"))
        if name == "train":  # với train: dòng có bản sao khác trong train
            p = p.with_columns(pl.col("fhash").is_duplicated().alias("seen_in_train"))
        path = DATA_PROC / f"{key}_{name}.parquet"
        p.write_parquet(path)
        summary.append(dict(dataset=d["name"], split=name, rows=p.height, share=p.height / df.height,
                            attacks=int(p[LABEL].sum()), attack_rate=p[LABEL].mean(),
                            n_attack_types=p[ATTACK].n_unique() - 1, seen_in_train=p["seen_in_train"].mean(),
                            parquet_sha1=hashlib.sha1(path.read_bytes()).hexdigest()[:12]))
        if abs(p.height / df.height - SPLITS[name]) > 0.001:
            problems.append(f"{key}/{name}: tỉ lệ {p.height / df.height:.4f} lệch {SPLITS[name]}")
        if abs(p[LABEL].mean() - df[LABEL].mean()) > 0.001:
            problems.append(f"{key}/{name}: tỉ lệ tấn công lệch so với mẫu")
        parts[name] = p

    if len(set(tr) | set(va) | set(te)) != df.height:
        problems.append(f"{key}: chỉ số train/val/test chồng nhau hoặc thiếu")
    counts = {n: dict(p[ATTACK].value_counts().iter_rows()) for n, p in parts.items()}
    for a in sorted(want):
        attacks.append(dict(dataset=d["name"], attack=a, group=ATTACK_GROUP[a], raw=raw_counts[a],
                            sampled=want[a], **{n: counts[n].get(a, 0) for n in SPLITS}))
        if any(counts[n].get(a, 0) == 0 for n in SPLITS):
            problems.append(f"{key}: loại {a} thiếu ở một tập")
    s = {r["split"]: r for r in summary[-3:]}
    print(f"   {df.height:,} dòng, tấn công {df[LABEL].mean():.2%}; "
          f"val/test trùng train: {s['val']['seen_in_train']:.1%} / {s['test']['seen_in_train']:.1%}")
    del df, parts

# Mỗi nhóm tấn công xuất hiện ở bao nhiêu mạng (1 = chỉ một mạng có, mạng khác chưa thấy bao giờ)
att = pd.DataFrame(attacks)
att["n_networks"] = att.groupby("group")["dataset"].transform("nunique")
save_table(pd.DataFrame(summary), "split_summary")
save_table(att, "split_attacks")

print("\nKẾT QUẢ:", "TẤT CẢ ỔN" if not problems else "CÓ BẤT THƯỜNG")
for p in problems:
    print("  -", p)
sys.exit(1 if problems else 0)

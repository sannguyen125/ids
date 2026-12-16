"""Kiểm tra dữ liệu gốc: checksum, số dòng, tỉ lệ nhãn, giá trị thiếu, Label khớp Attack.

Chạy:  .venv/bin/python scripts/verify_data.py [--skip-sha1]
Kết quả: in ra màn hình + results/tables/data_summary.csv và data_attack_types.csv.
Mã thoát 1 nếu có bất thường.
"""
import argparse
import hashlib
import sys
from pathlib import Path

import pandas as pd
import polars as pl

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.common import ATTACK, DATA_RAW, DATASETS, LABEL, save_table  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--skip-sha1", action="store_true", help="bỏ qua tính SHA1 (nhanh hơn ~1 phút)")
args = ap.parse_args()

# Checksum chính thức của UQ
official = dict(line.split()[::-1] for line in (DATA_RAW / "SHA1SUMS").read_text().splitlines())
problems, rows, attack_rows = [], [], []

for key, d in DATASETS.items():
    path = DATA_RAW / d["file"]
    print(f"== {d['name']}")
    if not path.exists():
        problems.append(f"{key}: thiếu tệp {path}")
        continue

    sha_ok = None
    if not args.skip_sha1:
        h = hashlib.sha1()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 24), b""):
                h.update(chunk)
        sha_ok = h.hexdigest() == official[d["file"]]
        if not sha_ok:
            problems.append(f"{key}: SHA1 không khớp bản chính thức")

    # Đọc theo luồng (lazy) để không tốn RAM
    lf = pl.scan_csv(path)
    n_cols = len(lf.collect_schema())
    s = lf.select(
        pl.len().alias("rows"),
        pl.col(LABEL).sum().alias("attacks"),
        pl.sum_horizontal(pl.all().null_count()).alias("nulls"),  # tổng ô trống của mọi cột
        ((pl.col(LABEL) == 1) != (pl.col(ATTACK) != "Benign")).sum().alias("label_attack_mismatch"),
        pl.col(ATTACK).n_unique().alias("attack_classes_incl_benign"),
    ).collect().row(0, named=True)

    for k, want in [("rows", d["expected_rows"]), ("attacks", d["expected_attacks"])]:
        if s[k] != want:
            problems.append(f"{key}: {k}={s[k]} khác kỳ vọng {want}")
    if s["nulls"] or s["label_attack_mismatch"] or n_cols != 45:
        problems.append(f"{key}: nulls={s['nulls']}, mismatch={s['label_attack_mismatch']}, cols={n_cols}")

    rows.append(dict(dataset=d["name"], file=d["file"], bytes=path.stat().st_size, sha1_ok=sha_ok,
                     rows=s["rows"], cols=n_cols, attacks=s["attacks"],
                     attack_rate=s["attacks"] / s["rows"], nulls=s["nulls"],
                     label_attack_mismatch=s["label_attack_mismatch"],
                     n_attack_types=s["attack_classes_incl_benign"] - 1))
    vc = lf.group_by(ATTACK).agg(pl.len().alias("count")).collect().sort("count", descending=True)
    for a, c in vc.iter_rows():
        attack_rows.append(dict(dataset=d["name"], attack=a, count=c, share=c / s["rows"]))
    print(f"   {s['rows']:,} dòng, {n_cols} cột, tấn công {s['attacks'] / s['rows']:.2%}, "
          f"null={s['nulls']}, lệch Label/Attack={s['label_attack_mismatch']}, SHA1 ok={sha_ok}")

summary = pd.DataFrame(rows)
save_table(summary, "data_summary")
save_table(pd.DataFrame(attack_rows), "data_attack_types")

print("\nKẾT QUẢ:", "TẤT CẢ ỔN" if not problems else "CÓ BẤT THƯỜNG")
for p in problems:
    print("  -", p)
sys.exit(1 if problems else 0)

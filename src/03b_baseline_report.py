"""Tóm tắt kết quả bước 3 (chỉ đọc baseline_metrics.csv, không train lại).

Chạy: .venv/bin/python src/03b_baseline_report.py
Ra:   results/tables/baseline_summary.csv, results/figures/baseline_matrix.png
Dùng ngưỡng chính (recall90, chọn trên val nguồn).
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.common import TABLES, plot_style, save_figure, save_table  # noqa: E402

d = pd.read_csv(TABLES / "baseline_metrics.csv")
d = d[d.rule == "recall90"]
single = ~d.train.str.contains(r"\+")
# in = trong mạng; in_unseen = trong mạng, phần test chưa thấy ở train; cross = chéo mạng 1 → 1; loo = train 2 → test 1
kinds = {"in": single & ~d.cross & (d["eval"] == "test"),
         "in_unseen": single & ~d.cross & (d["eval"] == "test_unseen"),
         "cross": single & d.cross,
         "loo": ~single}
rows = []
for m, g in d.groupby("model", sort=False):
    r = {"model": m}
    for k, mask in kinds.items():
        x = g[mask[g.index]]
        r[f"{k}_f1"], r[f"{k}_recall"] = x.macro_f1.mean(), x.recall.mean()
    r["drop_f1"] = r["in_f1"] - r["cross_f1"]  # mức giảm macro-F1 khi chuyển mạng
    rows.append(r)
summ = pd.DataFrame(rows).sort_values("cross_f1", ascending=False)
save_table(summ, "baseline_summary")
print(summ.round(3).to_string(index=False))

# Ma trận macro-F1 cho từng mô hình: hàng = nguồn train, cột = mạng test; hàng cuối = train 2 mạng còn lại
plot_style()
nets = ["UNSW", "CIC18", "ToN"]
fig, axes = plt.subplots(2, 3, figsize=(10, 6.6))
for ax, m in zip(axes.flat, summ.model):
    g = d[(d.model == m) & (d["eval"] == "test")]
    M = np.full((4, 3), np.nan)
    for _, r in g.iterrows():
        j = nets.index(r.target)
        M[nets.index(r.train) if "+" not in r.train else 3, j] = r.macro_f1
    ax.imshow(M, cmap="Blues", vmin=0, vmax=1)
    for (i, j), v in np.ndenumerate(M):
        if not np.isnan(v):
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=8,
                    color="white" if v > 0.6 else "#191919")
    ax.set_xticks(range(3), nets)
    ax.set_yticks(range(4), nets + ["2 mạng khác"])
    ax.set_title(m, fontsize=9)
fig.supxlabel("Mạng test", fontsize=9, color="#666666")
fig.supylabel("Mạng train", fontsize=9, color="#666666")
fig.suptitle("Macro-F1 trên test (ngưỡng chọn trên val nguồn: recall ≥ 0.90)", fontsize=10)
fig.tight_layout()
save_figure(fig, "baseline_matrix")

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
kinds = {"trong mạng": single & ~d.cross & (d["eval"] == "test"),
         "trong mạng, test chưa thấy": single & ~d.cross & (d["eval"] == "test_unseen"),
         "chéo mạng (1 → 1)": single & d.cross,
         "train 2 → test 1": ~single}
rows = []
for m, g in d.groupby("model", sort=False):
    r = {"model": m}
    for k, mask in kinds.items():
        x = g[mask[g.index]]
        r[f"{k}: macro_f1"], r[f"{k}: recall"] = x.macro_f1.mean(), x.recall.mean()
    r["giảm macro_f1 (trong → chéo)"] = r["trong mạng: macro_f1"] - r["chéo mạng (1 → 1): macro_f1"]
    rows.append(r)
summ = pd.DataFrame(rows).sort_values("chéo mạng (1 → 1): macro_f1", ascending=False)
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

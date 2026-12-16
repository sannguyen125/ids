"""Hình tổng hợp "trước và sau" cho báo cáo: macro-F1 và recall trung bình 6 cặp chuyển mạng 1 → 1.

Chạy: .venv/bin/python src/07_overview.py
Ra:   results/figures/overview.png
Mốc: macro-F1 trung bình trong mạng của mô hình cơ sở (đường đứt).
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.common import TABLES, plot_style, save_figure  # noqa: E402

base = pd.read_csv(TABLES / "baseline_summary.csv").set_index("model")
imp = pd.read_csv(TABLES / "improve_summary.csv").set_index("variant")
ad = pd.read_csv(TABLES / "adapt_summary.csv").set_index("method")
rows = [(f"{m} (cơ sở)", base.cross_f1[m], base.cross_recall[m], "cơ sở") for m in ["LR", "XGB"]]
rows += [(f"{m} + {v}", imp.loc[v, f"{m}_f1"], imp.loc[v, f"{m}_recall"], "cải thiện 1–4")
         for m in ["LR", "XGB"] for v in imp.index if v != "baseline"]
rows += [(m, ad.macro_f1[m], ad.recall[m], "thích nghi miền") for m in ad.index if m not in ("LR", "XGB")]
df = pd.DataFrame(rows, columns=["name", "f1", "recall", "kind"])
colors = {"cơ sở": "#666666", "cải thiện 1–4": "#257de0", "thích nghi miền": "#f47230"}

plot_style()
fig, axes = plt.subplots(1, 2, figsize=(10, 6), sharey=True)
y = np.arange(len(df))[::-1]
for ax, col, title in [(axes[0], "f1", "macro-F1"), (axes[1], "recall", "recall lớp tấn công")]:
    for k, c in colors.items():
        m = df.kind == k
        ax.barh(y[m], df[col][m], color=c, height=0.7, label=k)
    for yi, v in zip(y, df[col]):
        ax.text(v + 0.01, yi, f"{v:.2f}", va="center", fontsize=7, color="#191919")
    ax.set_title(f"{title}, trung bình 6 cặp chuyển mạng", fontsize=9)
    ax.set_xlim(0, 1.05)
axes[0].axvline(base.in_f1[["LR", "XGB"]].mean(), ls="--", color="#191919", lw=1)
axes[0].text(base.in_f1[["LR", "XGB"]].mean(), y[0] + 0.8, "trong mạng", fontsize=7, ha="center")
axes[0].set_yticks(y, df.name, fontsize=8)
axes[1].legend(frameon=False, fontsize=8, loc="lower right")
fig.tight_layout()
save_figure(fig, "overview")

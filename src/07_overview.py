"""Tổng hợp "trước và sau" cho báo cáo, chuyển mạng 1 → 1, ngưỡng recall ≥ 0.90 chọn trên val nguồn.

Chạy: .venv/bin/python src/07_overview.py
Ra:   results/tables/overview.csv: mỗi cách so với mốc của nó (LR, XGB hoặc MLP): chênh macro-F1 trung bình,
      số cặp thắng / 6, chênh nhỏ nhất và lớn nhất (cho thấy cải thiện có ổn định không).
      results/figures/overview.png: macro-F1, recall, precision trung bình 6 cặp.
Đây là so sánh thăm dò trên test đích, không dùng để chọn cấu hình.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.common import TABLES, plot_style, save_figure, save_table  # noqa: E402

KEY = ["train", "target"]
base = pd.read_csv(TABLES / "baseline_metrics.csv")
base = base[base.cross & ~base.train.str.contains(r"\+") & base.model.isin(["LR", "XGB"])].assign(method=base.model)
imp = pd.read_csv(TABLES / "improve_metrics.csv")
imp = imp[imp.model.isin(["LR", "XGB"])].assign(method=imp.model + " + " + imp.variant)
ad = pd.read_csv(TABLES / "adapt_metrics.csv")
ad = ad[ad.train != ad.target]
d = pd.concat([base, imp, ad], ignore_index=True)
d = d[d.rule == "recall90"]

BASES = {"LR", "XGB", "MLP"}  # mốc của mỗi cách = phần trước dấu "+"
d["ref"] = d.method.str.split("+").str[0].str.strip()
d["kind"] = np.where(d.method.isin(BASES), "mốc", np.where(d.method.str.contains(" + ", regex=False),
                                                          "cải thiện 1–4", "thích nghi miền"))
order = list(dict.fromkeys(["LR", "XGB", "MLP", *d.method]))

rows = []
for m in order:
    x = d[d.method == m].set_index(KEY)
    r0 = d[d.method == x.ref.iloc[0]].set_index(KEY)
    delta = (x.macro_f1 - r0.macro_f1.reindex(x.index)).to_numpy()
    rows.append(dict(method=m, kind=x.kind.iloc[0], macro_f1=x.macro_f1.mean(), recall=x.recall.mean(),
                     precision=x.precision.mean(), delta_f1=delta.mean(), wins=int((delta > 0).sum()),
                     delta_min=delta.min(), delta_max=delta.max()))
ov = pd.DataFrame(rows)
save_table(ov, "overview")
print(ov.round(3).to_string(index=False))

plot_style()
colors = {"mốc": "#666666", "cải thiện 1–4": "#257de0", "thích nghi miền": "#f47230"}
fig, axes = plt.subplots(1, 3, figsize=(12, 6.5), sharey=True)
y = np.arange(len(ov))[::-1]
for ax, col, title in [(axes[0], "macro_f1", "macro-F1"), (axes[1], "recall", "recall (tấn công)"),
                       (axes[2], "precision", "precision (tấn công)")]:
    for k, c in colors.items():
        m = (ov.kind == k).to_numpy()
        ax.barh(y[m], ov[col][m], color=c, height=0.7, label=k)
    for yi, v in zip(y, ov[col]):
        ax.text(v + 0.01, yi, f"{v:.2f}", va="center", fontsize=7, color="#191919")
    ax.set_title(title, fontsize=9)
    ax.set_xlim(0, 1.1)
in_f1 = pd.read_csv(TABLES / "baseline_summary.csv").set_index("model").in_f1[["LR", "XGB"]].mean()
axes[0].axvline(in_f1, ls="--", color="#191919", lw=1)
axes[0].text(in_f1 - 0.02, y[-1] - 0.9, f"trong mạng ≈ {in_f1:.2f}", fontsize=7, ha="right")
axes[0].set_yticks(y, ov.method, fontsize=8)
axes[2].legend(frameon=False, fontsize=8, loc="lower right")
fig.suptitle("Trung bình 6 cặp chuyển mạng (ngưỡng: recall ≥ 0.90 trên val nguồn)", fontsize=10)
fig.tight_layout()
save_figure(fig, "overview")

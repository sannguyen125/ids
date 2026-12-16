"""Tóm tắt bước 5: "trước và sau" cải thiện, chuyển mạng 1 → 1, ngưỡng chính (recall90).

Chạy: .venv/bin/python src/05b_improve_report.py
Ra:   results/tables/improve_summary.csv (trung bình 6 cặp mạng), improve_best_pairs.csv (từng cặp, kèm CI)
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.common import TABLES, save_table  # noqa: E402

imp = pd.read_csv(TABLES / "improve_metrics.csv")
base = pd.read_csv(TABLES / "baseline_metrics.csv")
base = base[base.cross & ~base.train.str.contains(r"\+") & base.model.isin(imp.model.unique())]
d = pd.concat([base.assign(variant="baseline"), imp], ignore_index=True)
d = d[d.rule == "recall90"]
order = ["baseline", *imp.variant.unique()]

summ = d.groupby(["variant", "model"])[["macro_f1", "recall", "pr_auc"]].mean().unstack("model")
summ.columns = [f"{m}_{c.replace('macro_', '')}" for c, m in summ.columns]  # vd LR_f1, LR_recall
summ = summ.reindex(order).reset_index()
save_table(summ, "improve_summary")
print(summ.round(3).to_string(index=False))

# Từng cặp mạng: mô hình cơ sở và biến thể tốt nhất (theo macro-F1 trung bình) của mỗi mô hình, kèm CI 95%
cols = ["train", "target", "model", "variant", "macro_f1", "macro_f1_lo", "macro_f1_hi", "recall", "recall_lo",
        "recall_hi"]
best = {m: max(order[1:], key=lambda v: summ.loc[summ.variant == v, f"{m}_f1"].item()) for m in imp.model.unique()}
pairs = d[d.apply(lambda r: r.variant in ("baseline", best[r.model]), axis=1)][cols]
save_table(pairs.sort_values(["model", "train", "target", "variant"]), "improve_best_pairs")
print(best)

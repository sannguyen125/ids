"""Bước 4: phân tích lỗi khi chuyển mạng (đọc điểm đã lưu ở bước 3; chỉ train lại XGB để tính SHAP).

Chạy: .venv/bin/python src/04_errors.py
Ra:   results/tables/errors_confusion.csv, errors_conflict.csv, errors_shap.csv
      results/figures/errors_by_group.png, errors_shap.png

1. Ma trận nhầm lẫn (TP, FP, FN, TN) cho mọi cặp train → test, ngưỡng chính.
2. Tỉ lệ phát hiện theo nhóm tấn công (từ baseline_by_group.csv): nhóm nào bị bỏ sót khi chuyển mạng.
3. Lỗi do nhãn mâu thuẫn: dòng test đích trùng y hệt một dòng train nguồn nhưng khác nhãn → mô hình học thuộc sẽ sai.
4. SHAP (XGB): mô hình dựa vào đặc trưng nào; so trên test nguồn với test đích và trên các dòng bị đoán sai.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import polars as pl
import shap

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.common import (DATA_PROC, DATASETS, LABEL, SEED, SHORT, TABLES, feature_cols,  # noqa: E402
                        load_split, plot_style, save_figure, save_table, set_seed)

set_seed()
MODEL, N_SHAP = "XGB", 3000
nets = list(DATASETS)
inv = {v: k for k, v in SHORT.items()}
met = pd.read_csv(TABLES / "baseline_metrics.csv")
met = met[(met.rule == "recall90") & (met["eval"] == "test")]
thr = met.set_index(["train", "model"])["threshold"].groupby(level=[0, 1]).first()

# 1) Ma trận nhầm lẫn
conf = []
for f in sorted((DATA_PROC / "scores").glob("*.parquet")):
    train, target = f.stem.split("__")
    s = pl.read_parquet(f)
    y = s[LABEL].to_numpy()
    for m in [c for c in s.columns if c in thr.loc[train].index]:
        p = s[m].to_numpy() >= thr[(train, m)]
        conf.append(dict(train=train, target=target, model=m, TP=int((p & (y == 1)).sum()),
                         FP=int((p & (y == 0)).sum()), FN=int((~p & (y == 1)).sum()), TN=int((~p & (y == 0)).sum())))
save_table(pd.DataFrame(conf), "errors_confusion")

# 2) Tỉ lệ phát hiện theo nhóm tấn công, mô hình MODEL, train 1 mạng
plot_style()
g = pd.read_csv(TABLES / "baseline_by_group.csv")
g = g[(g.model == MODEL) & ~g.train.str.contains(r"\+")]
g["pair"] = g.train + " → " + g.target
order = [f"{a} → {b}" for a in SHORT.values() for b in SHORT.values()]
M = g.pivot(index="group", columns="pair", values="detected")[order]
M = M.loc[["Benign"] + sorted(set(M.index) - {"Benign"})]
fig, ax = plt.subplots(figsize=(8, 5))
ax.imshow(M.values, cmap="Blues", vmin=0, vmax=1, aspect="auto")
for (i, j), v in np.ndenumerate(M.values):
    if not np.isnan(v):
        ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=7, color="white" if v > 0.6 else "#191919")
ax.set_xticks(range(len(order)), order, rotation=35, ha="right")
ax.set_yticks(range(len(M)), M.index)
ax.set_title(f"{MODEL}: tỉ lệ bị báo là tấn công (Benign = báo nhầm; ô trống = mạng đích không có nhóm này)",
             fontsize=9)
save_figure(fig, "errors_by_group")

# 3) Lỗi do nhãn mâu thuẫn giữa mạng nguồn và mạng đích (dùng nhãn đích chỉ để phân tích, không để chọn gì)
tr = {k: load_split(k, "train") for k in nets}
rows = []
for s_key in nets:
    src = tr[s_key].select("fhash", pl.col(LABEL).alias("src_label")).unique("fhash")
    for t_key in nets:
        if t_key == s_key:
            continue
        sc = pl.read_parquet(DATA_PROC / "scores" / f"{SHORT[s_key]}__{SHORT[t_key]}.parquet")
        te = load_split(t_key, "test").select("fhash").with_columns(sc[LABEL], sc[MODEL])
        te = te.join(src, on="fhash", how="left")
        wrong = (te[MODEL].to_numpy() >= thr[(SHORT[s_key], MODEL)]) != te[LABEL].to_numpy()
        conflict = (te["src_label"].is_not_null() & (te["src_label"] != te[LABEL])).to_numpy()
        rows.append(dict(train=SHORT[s_key], target=SHORT[t_key], errors=int(wrong.sum()),
                         conflict_rows=int(conflict.sum()), errors_from_conflict=int((wrong & conflict).sum()),
                         share_of_errors=(wrong & conflict).sum() / max(wrong.sum(), 1)))
save_table(pd.DataFrame(rows), "errors_conflict")
print(pd.DataFrame(rows).to_string(index=False))

# 4) SHAP: dựng lại đúng Pipeline XGB của bước 3 (cùng siêu tham số, cùng seed → cùng mô hình)
from sklearn.base import clone  # noqa: E402

from src.models import MODELS, pipe  # noqa: E402

hp = pd.read_csv(TABLES / "baseline_hparams.csv")
FEATS = feature_cols(tr["unsw"])
shap_rows = []
for s_key in nets:
    h = hp[(hp.train == SHORT[s_key]) & (hp.model == MODEL)].sort_values("val_pr_auc").iloc[-1]
    p = pipe(clone(MODELS[MODEL][0]).set_params(**{h.param: int(h.value)}))  # XGB max_depth luôn là số nguyên
    p.fit(tr[s_key].select(FEATS).to_numpy(), tr[s_key][LABEL].to_numpy())
    expl = shap.TreeExplainer(p[-1])
    for t_key in nets:
        te = load_split(t_key, "test").sample(N_SHAP, seed=SEED)
        Xt = p[:-1].transform(te.select(FEATS).to_numpy())  # SHAP trên đầu vào đã biến đổi của cây
        sv = expl.shap_values(Xt)
        wrong = (p[-1].predict_proba(Xt)[:, 1] >= thr[(SHORT[s_key], MODEL)]) != te[LABEL].to_numpy()
        for subset, mask in [("all", np.ones(len(Xt), bool)), ("wrong", wrong)]:
            if mask.sum() == 0:
                continue
            for f, v in zip(FEATS, np.abs(sv[mask]).mean(0)):
                shap_rows.append(dict(train=SHORT[s_key], target=SHORT[t_key], subset=subset,
                                      n=int(mask.sum()), feature=f, mean_abs_shap=v))
sh = pd.DataFrame(shap_rows)
save_table(sh, "errors_shap")

# Hình: 10 đặc trưng quan trọng nhất trên test nguồn; so với test đích và các dòng đích bị đoán sai
fig, axes = plt.subplots(1, 3, figsize=(12, 4), sharex=False)
colors = {"nguồn (test)": "#257de0", "đích: mọi dòng": "#f47230", "đích: dòng sai": "#00b894"}
for ax, s_key in zip(axes, nets):
    a = sh[sh.train == SHORT[s_key]]
    top = a[(a.target == SHORT[s_key]) & (a.subset == "all")].nlargest(10, "mean_abs_shap").feature[::-1]
    vals = {"nguồn (test)": a[(a.target == SHORT[s_key]) & (a.subset == "all")],
            "đích: mọi dòng": a[(a.target != SHORT[s_key]) & (a.subset == "all")],
            "đích: dòng sai": a[(a.target != SHORT[s_key]) & (a.subset == "wrong")]}
    y = np.arange(len(top))
    for k, (lab, v) in enumerate(vals.items()):
        v = v.groupby("feature").mean_abs_shap.mean().reindex(top)
        ax.barh(y + (k - 1) * 0.27, v.values, height=0.25, color=colors[lab], label=lab)
    ax.set_yticks(y, top, fontsize=7)
    ax.set_title(f"XGB train {SHORT[s_key]}", fontsize=9)
    ax.set_xlabel("mean |SHAP|")
axes[-1].legend(frameon=False, fontsize=8, loc="lower right")
fig.tight_layout()
save_figure(fig, "errors_shap")
print("XONG")

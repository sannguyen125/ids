"""Bước 5: cải thiện 1–4 cho chuyển mạng 1 → 1 (LR, RF, XGB), so với mô hình cơ sở.

Chạy: scripts/run_tmux.sh improve .venv/bin/python src/05_improve.py   (--quick: thử nhanh)
Ra:   results/tables/improve_metrics.csv, improve_summary.csv

Biến thể (mỗi cái thêm một thay đổi vào mô hình cơ sở; "all" = cả bốn):
- drop_netdep: bỏ đặc trưng phụ thuộc cấu hình mạng chứ không phụ thuộc hành vi tấn công
  (port, TTL, DNS_QUERY_ID ngẫu nhiên, cửa sổ TCP theo hệ điều hành). Chọn theo hiểu biết miền, không nhìn dữ liệu đích.
- per_net_scale: mỗi mạng chuẩn hoá bằng trung bình/độ lệch chuẩn của chính nó (đích: lấy từ train đích, KHÔNG nhãn).
- balanced: trọng số lớp cân bằng; ngưỡng chọn lại trên val nguồn.
- ks_select: bỏ đặc trưng có KS D > 0.5 giữa train nguồn và train đích (chỉ đặc trưng, không nhãn đích).
Siêu tham số giữ như mô hình cơ sở (đã chọn trên val nguồn) để so sánh công bằng; ngưỡng luôn chọn lại trên val nguồn.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import ks_2samp
from sklearn.base import clone
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.common import DATASETS, LABEL, SEED, SHORT, TABLES, feature_cols, load_split, save_table, set_seed  # noqa
from src.metrics import evaluate, select_thresholds  # noqa: E402
from src.models import MODELS, pipe, score, slog  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--quick", action="store_true")
args = ap.parse_args()
set_seed()
B = 50 if args.quick else 2000
USE = ["LR", "RF", "XGB"]
NET_DEP = ["L4_SRC_PORT", "L4_DST_PORT", "MIN_TTL", "MAX_TTL", "DNS_QUERY_ID", "TCP_WIN_MAX_IN", "TCP_WIN_MAX_OUT"]
VARIANTS = {"drop_netdep": {"drop_netdep"}, "per_net_scale": {"per_net_scale"}, "balanced": {"balanced"},
            "ks_select": {"ks_select"}, "all": {"drop_netdep", "per_net_scale", "balanced", "ks_select"}}

nets = list(DATASETS)
data = {k: {sp: load_split(k, sp) for sp in ["train", "val", "test"]} for k in nets}
if args.quick:
    data = {k: {sp: d.sample(min(20_000, d.height), seed=SEED) for sp, d in v.items()} for k, v in data.items()}
FEATS = feature_cols(data["unsw"]["val"])
hp = pd.read_csv(TABLES / "baseline_hparams.csv")
best = hp.loc[hp.groupby(["train", "model"]).val_pr_auc.idxmax()].set_index(["train", "model"])

# KS giữa train nguồn và train đích cho từng cặp (chỉ đặc trưng)
sub = {k: data[k]["train"].sample(min(100_000, data[k]["train"].height), seed=SEED) for k in nets}
ks = {(s, t): {f: ks_2samp(sub[s][f], sub[t][f]).statistic for f in FEATS} for s in nets for t in nets if s != t}


def hp_value(v):
    """Giá trị siêu tham số đọc từ CSV: NaN = None (RF max_depth), số nguyên giữ kiểu int."""
    return None if pd.isna(v) else int(v) if float(v).is_integer() else float(v)


def matrix(df, feats, scaler=None):
    X = df.select(feats).to_numpy()
    return scaler.transform(slog(X)) if scaler is not None else X


rows, cache = [], {}  # cache: biến thể không phụ thuộc mạng đích thì dùng lại mô hình đã train
for s in nets:
    for t in [x for x in nets if x != s]:
        for vname, opts in VARIANTS.items():
            feats = [f for f in FEATS if not ("drop_netdep" in opts and f in NET_DEP)
                     and not ("ks_select" in opts and ks[(s, t)][f] > 0.5)]
            sc_s = sc_t = None
            y_tr = data[s]["train"][LABEL].to_numpy()
            if "per_net_scale" in opts:  # thống kê chuẩn hoá của mỗi mạng lấy từ train của chính nó
                sc_s = StandardScaler().fit(slog(data[s]["train"].select(feats).to_numpy()))
                sc_t = StandardScaler().fit(slog(data[t]["train"].select(feats).to_numpy()))
            for m in USE:
                key = (s, vname, tuple(feats), m)
                if key not in cache:
                    h = best.loc[(SHORT[s], m)]
                    clf = clone(MODELS[m][0]).set_params(**{h.param: hp_value(h.value)})
                    if "balanced" in opts:
                        if m == "XGB":
                            clf.set_params(scale_pos_weight=(y_tr == 0).sum() / (y_tr == 1).sum())
                        else:
                            clf.set_params(class_weight="balanced")
                    # Đã chuẩn hoá theo mạng thì không cần log + chuẩn hoá chung nữa
                    p = clf if sc_s is not None else pipe(clf)
                    p.fit(matrix(data[s]["train"], feats, sc_s), y_tr)
                    s_va = score(p, matrix(data[s]["val"], feats, sc_s))
                    cache[key] = p, select_thresholds(data[s]["val"][LABEL].to_numpy(), s_va, default=0.5)
                p, thr = cache[key]
                s_te = score(p, matrix(data[t]["test"], feats, sc_t))
                for r in evaluate(data[t]["test"][LABEL].to_numpy(), s_te, thr, B=B):
                    rows.append(dict(train=SHORT[s], target=SHORT[t], variant=vname, model=m,
                                     n_features=len(feats), **r))
                print(f"{SHORT[s]}→{SHORT[t]} {vname:13s} {m}: {len(feats)} đặc trưng, "
                      f"macro-F1 {rows[-3]['macro_f1']:.3f}", flush=True)

imp = pd.DataFrame(rows)
# "Trước": mô hình cơ sở ở bước 3, cùng cặp mạng, cùng mô hình
base = pd.read_csv(TABLES / "baseline_metrics.csv")
base = base[base.cross & ~base.train.str.contains(r"\+") & base.model.isin(USE)].assign(variant="baseline")
allm = pd.concat([base, imp], ignore_index=True)
tag = "_quick" if args.quick else ""
save_table(imp, f"improve_metrics{tag}", extra={"B": B})
main = allm[allm.rule == "recall90"]
summ = main.groupby(["variant", "model"], sort=False)[["macro_f1", "recall", "precision", "pr_auc"]].mean()
summ = summ.unstack("model")
summ.columns = [f"{m}: {c}" for c, m in summ.columns]
summ = summ.reindex(["baseline", *VARIANTS]).reset_index()
save_table(summ, f"improve_summary{tag}")
print(summ.round(3).to_string(index=False))

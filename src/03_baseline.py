"""Bước 3: 6 mô hình cơ sở — trong mạng, chéo mạng (3×3) và train 2 mạng test mạng thứ 3.

Chạy: scripts/run_tmux.sh baseline .venv/bin/python src/03_baseline.py      (--quick: chạy thử nhanh)
Ra:   results/tables/baseline_metrics.csv, baseline_hparams.csv, baseline_by_group.csv
      data/processed/scores/<train>__<target>.parquet (điểm của mọi mô hình trên test, dùng cho phân tích lỗi)

Quy trình cho mỗi mạng nguồn (hoặc cặp mạng nguồn):
1. Với mỗi mô hình, thử vài siêu tham số: fit trên train nguồn, chọn cái có PR-AUC cao nhất trên val nguồn.
2. Chọn ngưỡng trên val nguồn (src/metrics.py).
3. Chấm điểm test của mọi mạng đích bằng đúng mô hình + ngưỡng đó. Không dùng nhãn mạng đích để chọn gì.
Pipeline: log(1+|x|) (giá trị tới 1e304) → chuẩn hoá → mô hình; fit trên train nên không rò rỉ.
"""
import argparse
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import polars as pl
from sklearn.base import clone
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from sklearn.svm import LinearSVC
from xgboost import XGBClassifier

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.common import (ATTACK, DATA_PROC, DATASETS, LABEL, SEED, SHORT, feature_cols,  # noqa: E402
                        load_split, save_table, set_seed)
from src.metrics import evaluate, select_thresholds  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--quick", action="store_true", help="20k dòng train, B=50: chỉ để thử code")
args = ap.parse_args()
set_seed()
N_TRAIN = 20_000 if args.quick else None
N_KNN = 10_000 if args.quick else 100_000  # KNN dự đoán chậm khi tập train lớn (D5)
B = 50 if args.quick else 2000

# Mô hình và lưới siêu tham số nhỏ (chọn trên val nguồn)
MODELS = {
    "LR": (LogisticRegression(max_iter=2000), {"C": [0.01, 1, 100]}),
    "KNN": (KNeighborsClassifier(n_jobs=-1), {"n_neighbors": [5, 25]}),
    "NB": (GaussianNB(), {"var_smoothing": [1e-9, 1e-5, 1e-2]}),
    "SVM": (LinearSVC(), {"C": [0.01, 1]}),
    "RF": (RandomForestClassifier(n_estimators=200, n_jobs=-1, random_state=SEED), {"max_depth": [12, None]}),
    "XGB": (XGBClassifier(n_estimators=400, learning_rate=0.1, device="cuda", random_state=SEED),
            {"max_depth": [6, 10]}),
}


def slog(X):
    return np.sign(X) * np.log1p(np.abs(X))


def pipe(clf):
    return make_pipeline(FunctionTransformer(slog), StandardScaler(), clf)


def score(p, X):
    """Điểm "tấn công": xác suất lớp 1, riêng SVM dùng khoảng cách tới siêu phẳng."""
    return p.predict_proba(X)[:, 1] if hasattr(p, "predict_proba") else p.decision_function(X)


def load(keys, split):
    return pl.concat([load_split(k, split) for k in keys])


nets = list(DATASETS)
FEATS = feature_cols(load_split("unsw", "val"))
tests = {k: load_split(k, "test") for k in nets}
# Nguồn: từng mạng (đánh giá trên cả 3 mạng) + từng cặp mạng (đánh giá trên mạng còn lại)
SOURCES = [([k], nets) for k in nets] + [([a for a in nets if a != c], [c]) for c in nets]
(DATA_PROC / "scores").mkdir(exist_ok=True)
metrics, hparams, groups = [], [], []

for src, targets in SOURCES:
    name = "+".join(SHORT[k] for k in src)
    tr, va = load(src, "train"), load(src, "val")
    if N_TRAIN:
        tr = tr.sample(N_TRAIN, seed=SEED)
    Xtr, ytr = tr.select(FEATS).to_numpy(), tr[LABEL].to_numpy()
    Xva, yva = va.select(FEATS).to_numpy(), va[LABEL].to_numpy()
    scores = {t: {} for t in targets}
    for m, (clf, grid) in MODELS.items():
        X, y = Xtr, ytr
        if m == "KNN" and len(y) > N_KNN:  # mẫu con phân tầng theo loại tấn công (--quick: theo nhãn)
            strat = ytr if args.quick else tr[ATTACK]
            i, _ = train_test_split(np.arange(len(y)), train_size=N_KNN, stratify=strat, random_state=SEED)
            X, y = Xtr[i], ytr[i]
        (param, values), best = next(iter(grid.items())), None
        for v in values:
            t0 = time.time()
            p = pipe(clone(clf).set_params(**{param: v})).fit(X, y)
            s_va = score(p, Xva)
            ap_va = average_precision_score(yva, s_va)
            hparams.append(dict(train=name, model=m, param=param, value=v, val_pr_auc=ap_va,
                                fit_seconds=round(time.time() - t0, 1)))
            if best is None or ap_va > best[0]:
                best = (ap_va, p, s_va)
        _, p, s_va = best
        thr = select_thresholds(yva, s_va, default=0.0 if m == "SVM" else 0.5)
        print(f"[{name}] {m}: val PR-AUC {best[0]:.4f}, ngưỡng {thr}", flush=True)

        for t in targets:
            te = tests[t]
            s = score(p, te.select(FEATS).to_numpy())
            scores[t][m] = s
            evals = {"test": np.ones(te.height, bool)}
            if [t] == src:  # trong mạng: thêm phần test chưa thấy ở train (D10)
                evals["test_unseen"] = ~te["seen_in_train"].to_numpy()
            for ev, mask in evals.items():
                for r in evaluate(te[LABEL].to_numpy()[mask], s[mask], thr, B=B):
                    metrics.append(dict(train=name, target=SHORT[t], cross=t not in src, eval=ev, model=m, **r))
            # Tỉ lệ bị báo "tấn công" theo nhóm tấn công (Benign: tỉ lệ báo nhầm), ngưỡng chính
            det = te.select("AttackGroup").with_columns(det=pl.Series(s >= thr["recall90"]))
            for g, n, d in det.group_by("AttackGroup").agg(pl.len(), pl.col("det").mean()).iter_rows():
                groups.append(dict(train=name, target=SHORT[t], model=m, group=g, n=n, detected=d))

    for t in targets:  # lưu điểm để phân tích lỗi sau này mà không phải train lại
        tests[t].select(LABEL, ATTACK, "AttackGroup", "seen_in_train").with_columns(
            **{m: pl.Series(v) for m, v in scores[t].items()}).write_parquet(
            DATA_PROC / "scores" / f"{name}__{SHORT[t]}.parquet")
    del tr, va, Xtr, Xva

tag = "_quick" if args.quick else ""
save_table(pd.DataFrame(metrics), f"baseline_metrics{tag}", extra={"B": B})
save_table(pd.DataFrame(hparams), f"baseline_hparams{tag}")
save_table(pd.DataFrame(groups).sort_values(["train", "target", "model", "group"]), f"baseline_by_group{tag}")
print("XONG")

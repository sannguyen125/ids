"""Bước 6 (điểm cộng): thích nghi miền, chuyển mạng 1 → 1. Mọi phương pháp chỉ dùng đặc trưng KHÔNG NHÃN
từ train của mạng đích; ngưỡng vẫn chọn trên val nguồn.

Chạy: scripts/run_tmux.sh adapt .venv/bin/python src/06_adapt.py     (--quick: thử nhanh)
Ra:   results/tables/adapt_metrics.csv, adapt_summary.csv

- IW (importance weighting, Shimodaira 2000): bộ phân loại miền p(đích | x) phân biệt train nguồn với train đích;
  trọng số mỗi dòng nguồn w = p/(1-p) → dòng nguồn "giống đích" được coi trọng hơn khi train. Báo thêm ESS
  (cỡ mẫu hiệu dụng = (Σw)²/Σw²): ESS nhỏ = rất ít dòng nguồn giống đích → trọng số không đáng tin.
- CORAL (Sun et al. 2016): biến đổi tuyến tính đặc trưng nguồn để ma trận hiệp phương sai khớp với mạng đích.
- MLP: mạng nơ-ron 2 lớp ẩn (mốc so sánh cho DANN).
- dom_auc: AUC phân biệt nguồn/đích (IW, CORAL: trên đặc trưng gốc; MLP, DANN: trên đặc trưng ẩn).
- DANN (Ganin et al. 2016): MLP + nhánh phân loại miền nối qua lớp đảo gradient → phần trích đặc trưng học cách
  làm nguồn và đích không phân biệt được, trong khi vẫn phân loại đúng tấn công ở nguồn.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.base import clone
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler
from torch import nn

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.common import DATASETS, LABEL, SEED, SHORT, TABLES, feature_cols, load_split, save_table, set_seed  # noqa
from src.metrics import DEV, evaluate, select_thresholds  # noqa: E402
from src.models import MODELS, score, slog  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--quick", action="store_true")
args = ap.parse_args()
set_seed()
B, EPOCHS = (50, 1) if args.quick else (2000, 5)
nets = list(DATASETS)
data = {k: {sp: load_split(k, sp) for sp in ["train", "val", "test"]} for k in nets}
if args.quick:
    data = {k: {sp: d.sample(min(20_000, d.height), seed=SEED) for sp, d in v.items()} for k, v in data.items()}
FEATS = feature_cols(data["unsw"]["val"])
X = {k: {sp: d.select(FEATS).to_numpy() for sp, d in v.items()} for k, v in data.items()}
Y = {k: {sp: d[LABEL].to_numpy() for sp, d in v.items()} for k, v in data.items()}
hp = pd.read_csv(TABLES / "baseline_hparams.csv")
best = hp.loc[hp.groupby(["train", "model"]).val_pr_auc.idxmax()].set_index(["train", "model"])


def base_model(s, m):
    h = best.loc[(SHORT[s], m)]
    return clone(MODELS[m][0]).set_params(**{h.param: float(h.value) if m == "LR" else int(h.value)})


def coral_map(Zs, Zt, eps=1.0):
    """Ma trận A sao cho cov(Zs @ A) ≈ cov(Zt): làm trắng nguồn (Cs^-1/2) rồi tô màu đích (Ct^1/2)."""
    def mpow(C, p):
        v, U = np.linalg.eigh(C + eps * np.eye(len(C)))
        return (U * v ** p) @ U.T
    return mpow(np.cov(Zs, rowvar=False), -0.5) @ mpow(np.cov(Zt, rowvar=False), 0.5)


class GradReverse(torch.autograd.Function):
    """Đi xuôi: giữ nguyên. Đi ngược: đổi dấu gradient (nhân -λ) → phần trích đặc trưng "chống lại" nhánh miền."""
    @staticmethod
    def forward(ctx, x, lam):
        ctx.lam = lam
        return x.view_as(x)

    @staticmethod
    def backward(ctx, g):
        return -ctx.lam * g, None


class Net(nn.Module):
    def __init__(self, d):
        super().__init__()
        self.feat = nn.Sequential(nn.Linear(d, 256), nn.ReLU(), nn.Linear(256, 128), nn.ReLU())
        self.cls = nn.Linear(128, 1)
        self.dom = nn.Sequential(nn.Linear(128, 64), nn.ReLU(), nn.Linear(64, 1))


def train_net(Zs, ys, Zt=None, bs=1024):
    """Zt=None: MLP thường. Có Zt: DANN, λ tăng dần 0 → 1 theo tiến độ (như bài báo gốc)."""
    set_seed()
    Zs, ys = torch.tensor(Zs, dtype=torch.float32, device=DEV), torch.tensor(ys, dtype=torch.float32, device=DEV)
    Zt = None if Zt is None else torch.tensor(Zt, dtype=torch.float32, device=DEV)
    net = Net(Zs.shape[1]).to(DEV)
    opt = torch.optim.Adam(net.parameters(), lr=1e-3)
    bce = nn.BCEWithLogitsLoss()
    steps, step = EPOCHS * (len(ys) // bs), 0
    for _ in range(EPOCHS):
        perm = torch.randperm(len(ys), device=DEV)
        for i in range(len(ys) // bs):
            b = perm[i * bs:(i + 1) * bs]
            h = net.feat(Zs[b])
            loss = bce(net.cls(h).squeeze(1), ys[b])
            if Zt is not None:
                lam = 2 / (1 + np.exp(-10 * step / steps)) - 1
                ht = net.feat(Zt[torch.randint(len(Zt), (bs,), device=DEV)])
                d = net.dom(GradReverse.apply(torch.cat([h, ht]), lam)).squeeze(1)
                loss = loss + bce(d, torch.cat([torch.zeros(bs, device=DEV), torch.ones(bs, device=DEV)]))
            opt.zero_grad()
            loss.backward()
            opt.step()
            step += 1
    net.eval()

    @torch.no_grad()
    def run(Z, head):  # head=True: điểm tấn công; head=False: đặc trưng ẩn (để đo còn tách miền không)
        h = net.feat(torch.tensor(Z, dtype=torch.float32, device=DEV))
        return (torch.sigmoid(net.cls(h)).squeeze(1) if head else h).cpu().numpy()
    return run


def domain_auc(As, At, n=50_000):
    """AUC của LR phân biệt nguồn/đích, đo trên nửa dữ liệu không dùng để fit.
    ≈ 0.5: hai miền không phân biệt được; ≈ 1: tách hoàn toàn."""
    rng = np.random.default_rng(SEED)
    n = min(n, len(As), len(At))
    a, b = As[rng.choice(len(As), n, replace=False)], At[rng.choice(len(At), n, replace=False)]
    X, y, half = np.r_[a, b], np.r_[np.zeros(n), np.ones(n)], rng.permutation(2 * n)
    fit, ev = half[:n], half[n:]
    clf = LogisticRegression(max_iter=1000).fit(X[fit], y[fit])
    return roc_auc_score(y[ev], clf.predict_proba(X[ev])[:, 1])


rows = []


def report(s, t, method, s_va, s_te, **extra):
    thr = select_thresholds(Y[s]["val"], s_va, default=0.5)
    for r in evaluate(Y[t]["test"], s_te, thr, B=B):
        rows.append(dict(train=SHORT[s], target=SHORT[t], method=method, **extra, **r))
    print(f"{SHORT[s]}→{SHORT[t]} {method:10s} macro-F1 {rows[-3]['macro_f1']:.3f} recall {rows[-3]['recall']:.3f}",
          flush=True)


for s in nets:
    sc = StandardScaler().fit(slog(X[s]["train"]))  # chuẩn hoá theo train nguồn (như Pipeline cơ sở)
    Z = {k: {sp: sc.transform(slog(v)) for sp, v in X[k].items()} for k in nets}
    mlp = train_net(Z[s]["train"], Y[s]["train"])
    for t in nets:  # MLP thường: đánh giá cả trong mạng để so với mô hình cơ sở
        extra = {} if t == s else {"dom_auc": domain_auc(mlp(Z[s]["train"], False), mlp(Z[t]["train"], False))}
        report(s, t, "MLP", mlp(Z[s]["val"], True), mlp(Z[t]["test"], True), **extra)
    for t in [x for x in nets if x != s]:
        Zs, Zt = Z[s]["train"], Z[t]["train"]  # Zt: train đích, KHÔNG dùng nhãn
        # IW: bộ phân loại miền trên mẫu con cân bằng 2 miền
        rng, n_dom = np.random.default_rng(SEED), 5000 if args.quick else 200_000
        i_s, i_t = rng.choice(len(Zs), n_dom, replace=False), rng.choice(len(Zt), n_dom, replace=False)
        dom = LogisticRegression(max_iter=1000).fit(np.r_[Zs[i_s], Zt[i_t]], np.r_[np.zeros(len(i_s)), np.ones(len(i_t))])
        p = np.clip(dom.predict_proba(Zs)[:, 1], 1e-6, 1 - 1e-6)
        w = np.clip(p / (1 - p), 0, 100)  # chặn trên để vài dòng không áp đảo
        w /= w.mean()
        ess = w.sum() ** 2 / (w ** 2).sum() / len(w)  # tỉ lệ cỡ mẫu hiệu dụng (1 = không đổi)
        dauc = domain_auc(Zs, Zt)  # hai mạng tách nhau tới mức nào trên đặc trưng gốc
        A = coral_map(Zs, Zt)
        for m in ["LR", "XGB"]:
            clf = base_model(s, m).fit(Zs, Y[s]["train"], sample_weight=w)
            report(s, t, f"{m}+IW", score(clf, Z[s]["val"]), score(clf, Z[t]["test"]), ess=ess, dom_auc=dauc)
            clf = base_model(s, m).fit(Zs @ A, Y[s]["train"])  # val nguồn cũng đi qua cùng phép biến đổi
            report(s, t, f"{m}+CORAL", score(clf, Z[s]["val"] @ A), score(clf, Z[t]["test"]))
        dann = train_net(Zs, Y[s]["train"], Zt)
        report(s, t, "MLP+DANN", dann(Z[s]["val"], True), dann(Z[t]["test"], True),
               dom_auc=domain_auc(dann(Zs, False), dann(Zt, False)))  # DANN thành công nếu ≈ 0.5

ad = pd.DataFrame(rows)
tag = "_quick" if args.quick else ""
save_table(ad, f"adapt_metrics{tag}", extra={"B": B, "epochs": EPOCHS})

# Tóm tắt: trung bình 6 cặp chéo mạng, ngưỡng chính; kèm mô hình cơ sở LR, XGB của bước 3
base = pd.read_csv(TABLES / "baseline_metrics.csv")
base = base[base.cross & ~base.train.str.contains(r"\+") & base.model.isin(["LR", "XGB"])]
d = pd.concat([base.assign(method=base.model), ad[ad.train != ad.target]])
d = d[d.rule == "recall90"]
order = ["LR", "LR+IW", "LR+CORAL", "XGB", "XGB+IW", "XGB+CORAL", "MLP", "MLP+DANN"]
summ = d.groupby("method")[["macro_f1", "recall", "precision", "pr_auc", "dom_auc"]].mean().reindex(order).reset_index()
save_table(summ, f"adapt_summary{tag}")
print(summ.round(3).to_string(index=False))

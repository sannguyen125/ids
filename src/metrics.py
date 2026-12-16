"""Chọn ngưỡng trên val và tính chỉ số kèm khoảng tin cậy bootstrap (chạy trên GPU cho nhanh).

Ý tưởng chung: sắp điểm giảm dần; tại mỗi giá trị điểm khác nhau (ngưỡng ứng viên) đếm số TP, FP tích luỹ.
Từ TP, FP suy ra precision, recall, F1 cho mọi ngưỡng cùng lúc.
"""
import numpy as np
import torch

from src.common import SEED

DEV = "cuda" if torch.cuda.is_available() else "cpu"


def _curve(y, s):
    """TP, FP tích luỹ và ngưỡng tại cuối mỗi nhóm điểm bằng nhau (điểm giảm dần)."""
    o = np.argsort(-s, kind="stable")
    y, s = y[o], s[o]
    ends = np.r_[np.flatnonzero(np.diff(s)), len(s) - 1]  # vị trí cuối mỗi nhóm điểm bằng nhau
    return np.cumsum(y)[ends], np.cumsum(1 - y)[ends], s[ends]


def select_thresholds(y, s, default: float) -> dict:
    """Ba ngưỡng, đều chọn trên val nguồn. Dự đoán tấn công khi điểm >= ngưỡng.
    - recall90: recall >= 0.90, precision cao nhất; hoà lấy ngưỡng lớn hơn (quy tắc chính).
    - macro_f1: macro-F1 cao nhất; hoà lấy ngưỡng lớn hơn.
    - default: 0.5 với xác suất, 0 với SVM (để so sánh).
    Ngưỡng xếp giảm dần nên np.argmax (lấy vị trí đầu) = ngưỡng lớn nhất khi hoà."""
    y = np.asarray(y, dtype=np.int64)
    tp, fp, thr = _curve(y, np.asarray(s, dtype=np.float64))
    P, N = y.sum(), len(y) - y.sum()
    prec, rec = tp / (tp + fp), tp / P
    ok = rec >= 0.90
    f1_pos = 2 * tp / (2 * tp + fp + (P - tp))
    tn = N - fp
    f1_neg = 2 * tn / (2 * tn + (P - tp) + fp)
    return {"recall90": float(thr[np.argmax(np.where(ok, prec, -1))]),
            "macro_f1": float(thr[np.argmax((f1_pos + f1_neg) / 2)]),
            "default": default}


def evaluate(y, s, thresholds: dict, B: int = 2000, chunk: int = 200) -> list[dict]:
    """Chỉ số trên tập đánh giá + khoảng tin cậy 95% bootstrap (phân vị 2.5–97.5%).

    Mỗi vòng bootstrap lấy lại n dòng có hoàn lại = gán cho mỗi dòng một trọng số (số lần được chọn).
    Seed cố định theo n → mọi mô hình trên cùng tập test dùng chung các mẫu bootstrap (bootstrap ghép cặp).
    Vòng không hợp lệ: mẫu không có dòng tấn công hoặc không có dòng bình thường.
    """
    y = np.asarray(y, dtype=np.int64)
    s = np.asarray(s, dtype=np.float64)
    o = np.argsort(-s, kind="stable")
    ys, ss = y[o], s[o]
    ends = torch.as_tensor(np.r_[np.flatnonzero(np.diff(ss)), len(ss) - 1], device=DEV)
    yt = torch.as_tensor(ys, dtype=torch.float64, device=DEV)
    preds = {r: torch.as_tensor(ss >= t, dtype=torch.float64, device=DEV) for r, t in thresholds.items()}
    n = len(y)
    g = torch.Generator(device=DEV).manual_seed(SEED)
    inv = torch.as_tensor(np.argsort(o), device=DEV)  # vị trí của dòng gốc i trong thứ tự đã sắp

    def stats(w):  # w: (b, n) trọng số theo thứ tự đã sắp → dict chỉ số, mỗi chỉ số (b,)
        wp, wn = w * yt, w * (1 - yt)
        tp, fp = wp.cumsum(1)[:, ends], wn.cumsum(1)[:, ends]
        P, N = wp.sum(1), wn.sum(1)
        prec = torch.nan_to_num(tp / (tp + fp))
        rec = tp / P[:, None]
        dr = torch.diff(rec, dim=1, prepend=torch.zeros_like(rec[:, :1]))
        out = {"pr_auc": (dr * prec).sum(1), "valid": (P > 0) & (N > 0)}
        for r, p in preds.items():
            tpr, fpr_ = wp @ p, wn @ p
            fn, tn = P - tpr, N - fpr_
            f1p = 2 * tpr / (2 * tpr + fpr_ + fn)
            f1n = 2 * tn / (2 * tn + fn + fpr_)
            out[f"{r}:macro_f1"] = torch.nan_to_num((f1p + f1n) / 2)
            out[f"{r}:recall"] = tpr / P
            out[f"{r}:precision"] = torch.nan_to_num(tpr / (tpr + fpr_))
            out[f"{r}:fpr"] = fpr_ / N
        return out

    point = {k: v.item() for k, v in stats(torch.ones(1, n, dtype=torch.float64, device=DEV)).items()}
    boot = {k: [] for k in point}
    for b0 in range(0, B, chunk):
        b = min(chunk, B - b0)
        idx = torch.randint(n, (b, n), generator=g, device=DEV)
        w = torch.zeros(b, n, dtype=torch.float64, device=DEV).scatter_add_(
            1, inv[idx], torch.ones(b, n, dtype=torch.float64, device=DEV))
        for k, v in stats(w).items():
            boot[k].append(v)
    boot = {k: torch.cat(v).cpu().numpy() for k, v in boot.items()}
    valid = boot.pop("valid").astype(bool)

    def ci(k):
        return np.percentile(boot[k][valid], [2.5, 97.5])

    rows = []
    for r, t in thresholds.items():
        row = dict(rule=r, threshold=t, base_rate=y.mean(), n=n, n_invalid=int((~valid).sum()))
        for m in ["pr_auc", "macro_f1", "recall", "precision", "fpr"]:
            k = m if m == "pr_auc" else f"{r}:{m}"
            row[m] = point[k]
            if m != "fpr":
                row[f"{m}_lo"], row[f"{m}_hi"] = ci(k)
        rows.append(row)
    return rows

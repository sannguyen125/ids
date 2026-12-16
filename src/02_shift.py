"""Bước 2: đo độ lệch phân phối giữa các mạng (chưa cần mô hình).

Chạy: .venv/bin/python src/02_shift.py
Ra:   results/tables/shift_ks.csv, shift_ks_summary.csv, shift_overlap.csv
      results/figures/shift_ks_heatmap.png, shift_embedding.png

- KS: với từng đặc trưng, D = khoảng cách lớn nhất giữa hai hàm phân phối tích luỹ (0 = giống hệt,
  1 = tách rời hoàn toàn). Mốc so sánh: train vs val của cùng một mạng (D phải ≈ 0).
  D_benign chỉ so lưu lượng bình thường, để tách khỏi ảnh hưởng của tỉ lệ tấn công khác nhau.
- Overlap: tỉ lệ dòng của mạng đích có vector 39 đặc trưng trùng y hệt một dòng train của mạng nguồn.
- PCA / t-SNE: chiếu 3 × 3000 dòng xuống 2 chiều để nhìn bằng mắt.
Chỉ dùng train và val; test để dành cho đánh giá mô hình.
"""
import sys
from itertools import combinations, permutations
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import polars as pl
from scipy.stats import ks_2samp
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.common import (DATASETS, LABEL, NET_COLORS, SEED, SHORT, load_split, plot_style,  # noqa: E402
                        save_figure, save_table)

N_KS, N_EMB = 100_000, 3_000
nets = list(DATASETS)
tr = {k: load_split(k, "train") for k in nets}
va = {k: load_split(k, "val") for k in nets}
FEATS = [c for c, t in tr["unsw"].schema.items() if t.is_numeric() and c not in (LABEL, "fhash")]
sub = {k: tr[k].sample(N_KS, seed=SEED) for k in nets}

# 1) KS từng đặc trưng: 3 cặp mạng khác nhau + 3 mốc trong cùng mạng
pairs = [(a, b, sub[a], sub[b]) for a, b in combinations(nets, 2)]
pairs += [(k, k, sub[k], va[k].sample(N_KS, seed=SEED)) for k in nets]
rows = []
for a, b, x, y in pairs:
    xb, yb = x.filter(pl.col(LABEL) == 0), y.filter(pl.col(LABEL) == 0)
    for f in FEATS:
        rows.append(dict(pair=f"{SHORT[a]}–{SHORT[b]}", cross=a != b, feature=f,
                         D_all=ks_2samp(x[f], y[f]).statistic, D_benign=ks_2samp(xb[f], yb[f]).statistic))
ks = pd.DataFrame(rows)
summ = ks.groupby(["pair", "cross"], sort=False).agg(
    mean_D_all=("D_all", "mean"), mean_D_benign=("D_benign", "mean"),
    n_D_over_05=("D_all", lambda s: int((s > 0.5).sum())), max_D_all=("D_all", "max")).reset_index()
save_table(ks, "shift_ks")
save_table(summ, "shift_ks_summary")
print(summ.to_string(index=False))

# 2) Trùng vector đặc trưng giữa mạng nguồn (train) và mạng đích (val), và nhãn có khớp không.
#    Trong mỗi mạng, cùng vector luôn cùng nhãn (đã kiểm tra) nên lấy một nhãn mỗi fhash.
ov = []
for s, t in permutations(nets, 2):
    src = tr[s].select("fhash", pl.col(LABEL).alias("src_label")).unique("fhash")
    m = va[t].select("fhash", LABEL).join(src, on="fhash", how="left")
    seen = m.filter(pl.col("src_label").is_not_null())
    ov.append(dict(source=SHORT[s], target=SHORT[t], seen_in_source_train=seen.height / m.height,
                   label_conflict_among_seen=(seen[LABEL] != seen["src_label"]).mean() if seen.height else None))
save_table(pd.DataFrame(ov), "shift_overlap")
print(pd.DataFrame(ov).to_string(index=False))

# 3) Heatmap D_all: đặc trưng xếp theo độ lệch trung bình giữa các mạng
plot_style()
mat = ks.pivot(index="feature", columns="pair", values="D_all")[summ["pair"]]
mat = mat.loc[ks[ks.cross].groupby("feature")["D_all"].mean().sort_values(ascending=False).index]
fig, ax = plt.subplots(figsize=(6, 11))
im = ax.imshow(mat.values, cmap="Blues", vmin=0, vmax=1, aspect="auto")
for (i, j), v in np.ndenumerate(mat.values):
    ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=6.5, color="white" if v > 0.6 else "#191919")
ax.set_xticks(range(mat.shape[1]), mat.columns, rotation=30, ha="right")
ax.set_yticks(range(mat.shape[0]), mat.index, fontsize=7)
ax.axvline(2.5, color="#191919", lw=1)
ax.set_title("KS D theo đặc trưng (3 cột phải: mốc trong cùng mạng)", fontsize=9)
fig.colorbar(im, ax=ax, shrink=0.4, label="KS D")
save_figure(fig, "shift_ks_heatmap")

# 4) PCA và t-SNE trên log(1+|x|) đã chuẩn hoá chung
emb = pl.concat([sub[k].sample(N_EMB, seed=SEED).with_columns(pl.lit(k).alias("net")) for k in nets])
X = emb.select(FEATS).to_numpy().astype(float)
X = StandardScaler().fit_transform(np.sign(X) * np.log1p(np.abs(X)))
pca = PCA(2, random_state=SEED).fit(X)
Z = {"PCA (%.0f%% phương sai)" % (100 * pca.explained_variance_ratio_.sum()): pca.transform(X),
     "t-SNE": TSNE(2, init="pca", perplexity=30, random_state=SEED).fit_transform(X)}
net, lab = emb["net"].to_numpy(), emb[LABEL].to_numpy()
fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
for ax, (title, z) in zip(axes, Z.items()):
    for k in nets:
        for y, m in [(0, "o"), (1, "x")]:
            s = (net == k) & (lab == y)
            ax.scatter(z[s, 0], z[s, 1], s=5, marker=m, c=NET_COLORS[k], alpha=0.5, lw=0.6,
                       label=f"{SHORT[k]} {'tấn công' if y else 'bình thường'}")
    ax.set_title(title, fontsize=9)
    ax.set_xticks([]), ax.set_yticks([])
axes[1].legend(loc="center left", bbox_to_anchor=(1, 0.5), frameon=False, markerscale=2.5)
save_figure(fig, "shift_embedding")

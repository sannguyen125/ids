# IDS chéo mạng: train ở mạng A, chạy ở mạng B

BTL Học máy (PTIT). Câu hỏi: mô hình phát hiện xâm nhập học ở một mạng thì chạy ở mạng khác tốt đến đâu,
vì sao giảm, và sửa được không.

**Dữ liệu:** 3 bộ NetFlow v2 của UQ, cùng 43 đặc trưng: NF-UNSW-NB15-v2 (UNSW), NF-CSE-CIC-IDS2018-v2 (CIC18),
NF-ToN-IoT-v2 (ToN). Nguồn và checksum: [data/SOURCES.md](data/SOURCES.md).

## Đọc theo thứ tự
1. README này: quy trình, mỗi bảng/hình nói gì.
2. [RESULTS.md](RESULTS.md): toàn bộ số liệu + nhận xét (bảng sinh tự động từ CSV, không sửa tay).
3. [DECISIONS.md](DECISIONS.md): vì sao chọn cách này, đã loại cách nào (D1–D16), dùng khi bị hỏi "sao không làm X".

## Cài đặt và chạy lại
```bash
uv venv .venv --python 3.11 && uv pip install -r requirements.lock   # môi trường
git config core.hooksPath .githooks                                  # hook kiểm tra trước commit
.venv/bin/python scripts/check_env.py                                # kiểm tra môi trường + GPU
# Tải 3 tệp CSV về data/raw/<unsw|cic2018|toniot>/ (xem data/SOURCES.md), rồi:
.venv/bin/python scripts/verify_data.py                              # so SHA1, số dòng, tỉ lệ tấn công
scripts/run_tmux.sh all scripts/run_all.sh                           # chạy 01 → 07 (≈ 2,5 giờ), log ở logs/all.log
```
Cần GPU (XGBoost, PyTorch) và ~30 GB RAM. Mọi thứ dùng `SEED = 42`: chạy lại ra đúng các CSV trong `results/tables/`.

## Quy trình

| Bước | Script | Làm gì | Ra |
|---|---|---|---|
| 1 | `01_prepare` | Lấy mẫu ~1 triệu dòng/bộ (giữ tỉ lệ từng loại tấn công), chia 70/15/15 phân tầng; đánh dấu dòng test trùng train | `split_*` |
| 2 | `02_shift` | Đo độ lệch giữa mạng: KS từng đặc trưng, vector trùng giữa mạng, t-SNE | `shift_*` |
| 3 | `03_baseline` + `03b` | 6 mô hình đã học (LR, KNN, NB, SVM, RF, XGB): trong mạng, chéo mạng 1 → 1, train 2 → test 1 | `baseline_*` |
| 4 | `04_errors` | Phân tích lỗi: nhầm lẫn, theo nhóm tấn công, nhãn mâu thuẫn, SHAP | `errors_*` |
| 5 | `05_improve` + `05b` | 4 cách cải thiện đơn giản: bỏ đặc trưng phụ thuộc mạng, chuẩn hoá theo mạng, cân bằng lớp, chọn đặc trưng theo KS | `improve_*` |
| 6 | `06_adapt` | Thích nghi miền (điểm cộng): IW, CORAL, MLP, DANN | `adapt_*` |
| 7 | `07_overview` | Tổng hợp mọi cách so với mốc: thắng/thua từng cặp | `overview` |

Bảng ở `results/tables/`, hình ở `results/figures/`; mỗi tệp có `.meta.json` ghi commit, lệnh, seed.

### Quy tắc đánh giá (để không "ăn gian")
- Siêu tham số và ngưỡng **chỉ chọn trên val của mạng nguồn**. Mạng đích chỉ dùng để chấm, một lần.
- Ngưỡng chính: recall ≥ 0.90 trên val, lấy precision cao nhất. Báo thêm ngưỡng tối ưu macro-F1 và 0.5.
- Chuẩn hoá, cân bằng lớp, chọn đặc trưng nằm trong Pipeline, fit trên train.
- Thích nghi miền chỉ dùng đặc trưng **không nhãn** của train mạng đích.
- Chỉ số: macro-F1, PR-AUC (mốc ngẫu nhiên = tỉ lệ tấn công), recall tấn công; khoảng tin cậy 95% bằng bootstrap 2000 lần.

## Mỗi bảng/hình nói gì

| Tệp | Ý chính |
|---|---|
| `data_summary`, `split_summary` | Tỉ lệ tấn công rất khác nhau giữa 3 mạng; nhiều dòng test trùng y hệt train (`seen_in_train`) |
| `shift_ks_summary`, [shift_ks_heatmap.png](results/figures/shift_ks_heatmap.png) | KS D giữa hai mạng lớn gấp ~100 lần trong cùng mạng; lệch nhất: thông lượng, TTL, kích thước gói |
| [shift_embedding.png](results/figures/shift_embedding.png) | t-SNE: mỗi mạng một cụm riêng |
| `shift_overlap` | CIC18 và ToN có dòng giống hệt nhau nhưng khác nhãn → hai bộ gán nhãn không nhất quán |
| `baseline_summary`, [baseline_matrix.png](results/figures/baseline_matrix.png) | **Kết quả chính**: macro-F1 trong mạng vs chéo mạng của 6 mô hình |
| `baseline_metrics` | Chi tiết từng cặp, từng ngưỡng, kèm CI |
| [errors_by_group.png](results/figures/errors_by_group.png), `errors_confusion` | Nhóm tấn công nào bị bỏ sót; lỗi là bỏ sót (FN) hay báo nhầm (FP) |
| `errors_conflict` | Nhãn mâu thuẫn chỉ giải thích một phần nhỏ lỗi |
| [errors_shap.png](results/figures/errors_shap.png) | Mô hình dựa vào "đường tắt" (TTL, port) thay vì hành vi tấn công |
| `improve_summary` | Cải thiện 1–4: tăng ít và không đều |
| `adapt_summary` | Thích nghi miền; `dom_auc` ≈ 1 = hai mạng vẫn tách rời |
| `overview`, [overview.png](results/figures/overview.png) | Mọi cách so với mốc: thắng bao nhiêu cặp trên 6 |

## Trình bày thế nào
Kể theo 3 câu hỏi; số lấy từ RESULTS.md (đã kiểm tra khớp CSV).
1. **Giảm bao nhiêu?** macro-F1 trong mạng 0.93–0.96 → chéo mạng 0.38–0.45 (mục 4, `baseline_matrix.png`).
   Điểm bất ngờ: RF/XGB mạnh nhất trong mạng nhưng recall ≈ 0 ở mạng khác; LR/SVM giữ được ≈ 0.45.
   Lưu ý: 45–89% dòng test trùng train, nên điểm trong mạng có bị thổi phồng (0.04–0.08), nhưng không giải thích được mức giảm.
2. **Vì sao?** (mục 3, 5) Đặc trưng lệch mạnh (KS, t-SNE tách cụm), tỉ lệ tấn công khác nhau (4% / 13% / 64%),
   mô hình học đường tắt (TTL, port: SHAP), có loại tấn công chỉ có ở một mạng; nhãn không nhất quán chỉ là phần nhỏ.
3. **Sửa được không?** (mục 6, 7, `overview.png`) Không cách nào cải thiện ổn định: tốt nhất thắng 4/6 cặp,
   trung bình ≤ +0.04. Thích nghi miền không giám sát không làm hai mạng "giống nhau" được (`dom_auc` ≈ 1).
   Kết luận: cần một ít dữ liệu có nhãn của mạng đích, hoặc đặc trưng ít phụ thuộc mạng.

Câu hay bị hỏi: "Có chọn ngưỡng/siêu tham số trên mạng đích không?" → Không, chỉ trên val mạng nguồn (D4, D13);
mạng đích chỉ để chấm một lần. Bảng `improve`/`overview` là so sánh thăm dò, không dùng để chọn cấu hình.

## Cấu trúc thư mục
```
src/          01–07 (các bước) · common.py (đường dẫn, seed, feature_cols, save_table) · models.py · metrics.py
scripts/      check_env, verify_data, run_all.sh, run_tmux.sh, results_md.py (sinh bảng trong RESULTS.md)
results/      tables/*.csv, figures/*.png (+ .meta.json)
data/         raw/ (CSV gốc, không trong git) · processed/ (Parquet sau bước 1, không trong git)
```

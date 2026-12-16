# Kết quả

Bảng nằm giữa `<!-- table: ... -->` và `<!-- /table -->` được sinh từ CSV bằng `scripts/results_md.py --write`;
**không sửa số tay**. Nhận xét viết ngoài khối bảng.

## 1. Dữ liệu gốc

<!-- table: results/tables/data_summary.csv cols=dataset,rows,attacks,attack_rate,n_attack_types,nulls,label_attack_mismatch,sha1_ok pct=attack_rate -->
*Nguồn: [`results/tables/data_summary.csv`](results/tables/data_summary.csv) · script `scripts/verify_data.py` · commit `7c4be99`*

| dataset | rows | attacks | attack_rate | n_attack_types | nulls | label_attack_mismatch | sha1_ok |
|---|---|---|---|---|---|---|---|
| NF-UNSW-NB15-v2 | 2 390 275 | 95 053 | 3.98% | 9 | 0 | 0 | ✓ |
| NF-CSE-CIC-IDS2018-v2 | 18 893 708 | 2 258 141 | 11.95% | 14 | 0 | 0 | ✓ |
| NF-ToN-IoT-v2 | 16 940 496 | 10 841 027 | 63.99% | 9 | 0 | 0 | ✓ |
<!-- /table -->

Tỉ lệ tấn công rất khác nhau (≈4% / 12% / 64%) → có lệch nhãn. Mốc PR-AUC ngẫu nhiên = tỉ lệ tấn công.

## 2. Lấy mẫu và chia tập

<!-- table: results/tables/split_summary.csv cols=dataset,split,rows,attack_rate,n_attack_types,seen_in_train pct=attack_rate,seen_in_train -->
*Nguồn: [`results/tables/split_summary.csv`](results/tables/split_summary.csv) · script `src/01_prepare.py` · commit `436f143`*

| dataset | split | rows | attack_rate | n_attack_types | seen_in_train |
|---|---|---|---|---|---|
| NF-UNSW-NB15-v2 | train | 702 139 | 4.27% | 9 | 88.91% |
| NF-UNSW-NB15-v2 | val | 150 458 | 4.27% | 9 | 88.92% |
| NF-UNSW-NB15-v2 | test | 150 459 | 4.27% | 9 | 88.95% |
| NF-CSE-CIC-IDS2018-v2 | train | 706 280 | 12.73% | 14 | 45.36% |
| NF-CSE-CIC-IDS2018-v2 | val | 151 346 | 12.74% | 14 | 45.26% |
| NF-CSE-CIC-IDS2018-v2 | test | 151 346 | 12.73% | 14 | 45.37% |
| NF-ToN-IoT-v2 | train | 703 045 | 64.15% | 9 | 78.14% |
| NF-ToN-IoT-v2 | val | 150 652 | 64.15% | 9 | 77.91% |
| NF-ToN-IoT-v2 | test | 150 653 | 64.15% | 9 | 78.19% |
<!-- /table -->

- `seen_in_train` (val/test): dòng có 39 đặc trưng (bỏ IP, port) trùng y hệt một dòng train.
  Với train: dòng có bản sao trong train. **45–89% dòng test đã "thấy" khi train** → điểm trong mạng sẽ cao
  hơn thực tế; sẽ báo thêm điểm trên phần test chưa thấy (D10).
- Số dòng từng loại tấn công: [`split_attacks.csv`](results/tables/split_attacks.csv). Nhóm chỉ có ở một mạng
  (`n_networks = 1`): Exploit, Fuzzing, Generic (UNSW), Infiltration (CIC18), MITM (ToN).

## 3. Độ lệch phân phối giữa các mạng

<!-- table: results/tables/shift_ks_summary.csv cols=pair,mean_D_all,mean_D_benign,n_D_over_05,max_D_all dec=3 -->
*Nguồn: [`results/tables/shift_ks_summary.csv`](results/tables/shift_ks_summary.csv) · script `src/02_shift.py` · commit `436f143`*

| pair | mean_D_all | mean_D_benign | n_D_over_05 | max_D_all |
|---|---|---|---|---|
| UNSW–CIC18 | 0.398 | 0.409 | 15 | 0.678 |
| UNSW–ToN | 0.469 | 0.572 | 23 | 0.772 |
| CIC18–ToN | 0.293 | 0.389 | 7 | 0.605 |
| UNSW–UNSW | 0.003 | 0.003 | 0 | 0.005 |
| CIC18–CIC18 | 0.002 | 0.002 | 0 | 0.005 |
| ToN–ToN | 0.002 | 0.003 | 0 | 0.006 |
<!-- /table -->

<!-- table: results/tables/shift_overlap.csv dec=4 pct=seen_in_source_train,label_conflict_among_seen -->
*Nguồn: [`results/tables/shift_overlap.csv`](results/tables/shift_overlap.csv) · script `src/02_shift.py` · commit `436f143`*

| source | target | seen_in_source_train | label_conflict_among_seen |
|---|---|---|---|
| UNSW | CIC18 | 0.01% | 11.11% |
| UNSW | ToN | 0.00% | — |
| CIC18 | UNSW | 0.00% | — |
| CIC18 | ToN | 32.56% | 43.29% |
| ToN | UNSW | 0.00% | — |
| ToN | CIC18 | 0.68% | 24.63% |
<!-- /table -->

- Giữa hai mạng khác nhau, KS D trung bình 0.29–0.47; trong cùng mạng ≈ 0.002 → lệch đặc trưng lớn và thật.
  Lệch mạnh nhất: thông lượng, TTL, kích thước gói, retransmission, ICMP ([heatmap](results/figures/shift_ks_heatmap.png)).
- t-SNE: mỗi mạng thành cụm riêng, gần như không chồng nhau ([hình](results/figures/shift_embedding.png)).
- CIC18 → ToN: 33% dòng ToN trùng y hệt một dòng train CIC18, nhưng 43% trong số đó **khác nhãn**
  (vd ToN `Benign` = CIC18 `Infilteration`, ToN `scanning` = CIC18 `Benign`) → hai bộ gán nhãn không nhất quán
  (lệch khái niệm), mô hình nào cũng sẽ sai ở các dòng này.

## 4. Mô hình cơ sở: trong mạng và chéo mạng

Ngưỡng chính (recall ≥ 0.90 trên val nguồn). Trung bình: trong mạng 3 cặp, chéo mạng 6 cặp, train 2 → test 1 3 cặp.
Cột: `in` trong mạng, `in_unseen` phần test chưa thấy ở train, `cross` chéo mạng 1 → 1, `loo` train 2 → test 1;
`_f1` = macro-F1, `drop_f1` = in − cross. CI bootstrap 95% (B=2000) cho từng cặp (CI precision không dùng khi TP rất ít): [`baseline_metrics.csv`](results/tables/baseline_metrics.csv).

<!-- table: results/tables/baseline_summary.csv dec=3 -->
*Nguồn: [`results/tables/baseline_summary.csv`](results/tables/baseline_summary.csv) · script `src/03b_baseline_report.py` · commit `1aad1bf`*

| model | in_f1 | in_recall | in_unseen_f1 | in_unseen_recall | cross_f1 | cross_recall | loo_f1 | loo_recall | drop_f1 |
|---|---|---|---|---|---|---|---|---|---|
| KNN | 0.961 | 0.921 | 0.888 | 0.828 | 0.446 | 0.241 | 0.527 | 0.362 | 0.515 |
| XGB | 0.957 | 0.899 | 0.881 | 0.805 | 0.422 | 0.030 | 0.399 | 0.013 | 0.535 |
| RF | 0.963 | 0.909 | 0.925 | 0.858 | 0.405 | 0.000 | 0.400 | 0.001 | 0.558 |
| LR | 0.931 | 0.898 | 0.896 | 0.890 | 0.388 | 0.450 | 0.357 | 0.561 | 0.543 |
| SVM | 0.928 | 0.896 | 0.889 | 0.885 | 0.383 | 0.462 | 0.354 | 0.573 | 0.545 |
| NB | 0.680 | 0.906 | 0.712 | 0.882 | 0.263 | 0.742 | 0.363 | 0.553 | 0.417 |
<!-- /table -->

- Mọi mô hình giảm mạnh khi chuyển mạng: macro-F1 trung bình 0.93–0.96 → 0.38–0.45 (NB: 0.68 → 0.26) ([ma trận](results/figures/baseline_matrix.png)).
- **Mô hình mạnh nhất trong mạng (RF, XGB) gần như không bắt được tấn công ở mạng khác** (recall 0.00–0.03):
  ngưỡng chọn trên val nguồn rất cao (0.86–0.9998), điểm ở mạng đích không vượt được. LR/SVM giữ recall ≈ 0.45.
- macro-F1 ≈ 0.49 khi test UNSW = đoán tất cả là bình thường (UNSW chỉ 4% tấn công).
- Train 2 mạng không giúp mô hình cây; cải thiện không đều ở các mô hình khác (vd LR/SVM/NB khi test ToN).
- Phần test chưa thấy ở train: macro-F1 trong mạng giảm 0.04–0.08 (trừ NB) → điểm trong mạng có bị thổi phồng do dòng trùng, nhưng mức giảm chính vẫn do chuyển mạng.

## 5. Phân tích lỗi

- Theo nhóm tấn công ([hình](results/figures/errors_by_group.png), XGB): khi chuyển mạng, gần như mọi nhóm, kể cả nhóm
  có ở cả hai mạng (DoS, DDoS, Web, Backdoor/Bot), đều bị bỏ sót. Ngoại lệ: ToN → CIC18 bắt được 44% DoS.
- Ma trận nhầm lẫn: [`errors_confusion.csv`](results/tables/errors_confusion.csv). Với RF/XGB lỗi chủ yếu là **bỏ sót tấn công**
  (FN); LR/SVM/NB, nhất là khi train ToN, lại **báo nhầm** nhiều (FP).
- Lỗi do nhãn mâu thuẫn giữa hai bộ (dòng giống hệt train nguồn nhưng khác nhãn), XGB:

<!-- table: results/tables/errors_conflict.csv pct=share_of_errors dec=3 -->
*Nguồn: [`results/tables/errors_conflict.csv`](results/tables/errors_conflict.csv) · script `src/04_errors.py` · commit `14eee40`*

| train | target | errors | conflict_rows | errors_from_conflict | share_of_errors |
|---|---|---|---|---|---|
| UNSW | CIC18 | 20 311 | 1 | 1 | 0.00% |
| UNSW | ToN | 96 887 | 0 | 0 | 0.00% |
| CIC18 | UNSW | 6 424 | 0 | 0 | 0.00% |
| CIC18 | ToN | 96 642 | 21 136 | 8 140 | 8.42% |
| ToN | UNSW | 16 414 | 0 | 0 | 0.00% |
| ToN | CIC18 | 19 518 | 283 | 263 | 1.35% |
<!-- /table -->

  → Mâu thuẫn nhãn chỉ giải thích 8% lỗi CIC18 → ToN; phần lớn lỗi do lệch phân phối đặc trưng.
- SHAP ([hình](results/figures/errors_shap.png)): XGB train UNSW dựa chủ yếu vào **MIN_TTL** (54% tổng |SHAP|) (đường tắt:
  TTL phụ thuộc hệ điều hành và số chặng mạng, không phải hành vi tấn công); CIC18 dựa vào DURATION_IN, MAX_TTL, port;
  ToN dựa vào SRC_TO_DST_SECOND_BYTES, L7_PROTO, port. Các đặc trưng này lại lệch mạnh giữa mạng (mục 3).

## 6. Cải thiện 1–4 (chuyển mạng 1 → 1, LR / RF / XGB)

Trung bình 6 cặp mạng, ngưỡng chính. Siêu tham số giữ như mô hình cơ sở, ngưỡng chọn lại trên val nguồn.
`drop_netdep` bỏ port, TTL, DNS_QUERY_ID, cửa sổ TCP · `per_net_scale` chuẩn hoá theo từng mạng (đích: train không nhãn) ·
`balanced` cân bằng lớp · `ks_select` bỏ đặc trưng có KS D > 0.5 giữa train nguồn và train đích (không nhãn) · `all` cả bốn.
Từng cặp kèm CI 95%: [`improve_metrics.csv`](results/tables/improve_metrics.csv).

<!-- table: results/tables/improve_summary.csv dec=3 -->
*Nguồn: [`results/tables/improve_summary.csv`](results/tables/improve_summary.csv) · script `src/05b_improve_report.py` · commit `07a61b0`*

| variant | LR_f1 | RF_f1 | XGB_f1 | LR_recall | RF_recall | XGB_recall | LR_pr_auc | RF_pr_auc | XGB_pr_auc |
|---|---|---|---|---|---|---|---|---|---|
| baseline | 0.388 | 0.405 | 0.422 | 0.450 | 0.000 | 0.030 | 0.403 | 0.304 | 0.286 |
| drop_netdep | 0.353 | 0.411 | 0.429 | 0.457 | 0.010 | 0.031 | 0.385 | 0.315 | 0.283 |
| per_net_scale | 0.405 | 0.406 | 0.405 | 0.226 | 0.000 | 0.004 | 0.310 | 0.313 | 0.280 |
| balanced | 0.403 | 0.406 | 0.418 | 0.466 | 0.000 | 0.027 | 0.410 | 0.315 | 0.309 |
| ks_select | 0.430 | 0.403 | 0.413 | 0.552 | 0.000 | 0.010 | 0.436 | 0.278 | 0.265 |
| all | 0.385 | 0.374 | 0.419 | 0.591 | 0.105 | 0.050 | 0.326 | 0.258 | 0.278 |
<!-- /table -->

- Các cách đơn giản **chỉ cải thiện ít và không đều**. Đây là so sánh thăm dò trên test đích, không dùng để chọn cấu hình.
  Thay đổi lớn nhất: LR + `ks_select` (macro-F1 0.388 → 0.430,
  recall 0.45 → 0.55), tăng mạnh ở UNSW → CIC18 (0.53 → 0.66) và UNSW → ToN (0.35 → 0.47), nhưng giảm ở ToN → CIC18.
- RF/XGB vẫn gần như không bắt được tấn công ở mạng khác dù bỏ đường tắt: vấn đề không chỉ ở vài đặc trưng.
- `per_net_scale` làm giảm recall (LR 0.45 → 0.23). Giả thuyết: trung bình mỗi mạng bị chi phối bởi tỉ lệ tấn công rất khác nhau (4% / 13% / 64%), nên trừ trung bình theo mạng làm lệch cả lớp tấn công.
- Mô hình train ToN báo nhầm 71–90% lưu lượng bình thường của mạng khác (LR): học theo tỉ lệ tấn công cao của ToN.
- Kết hợp cả bốn (`all`) không tốt hơn từng cách riêng.

## 7. Thích nghi miền (điểm cộng)

Chỉ dùng đặc trưng không nhãn từ train mạng đích; ngưỡng chọn trên val nguồn; trung bình 6 cặp chuyển mạng.
LR, XGB: mô hình cơ sở bước 3. Từng cặp kèm CI: [`adapt_metrics.csv`](results/tables/adapt_metrics.csv).

<!-- table: results/tables/adapt_summary.csv dec=3 -->
*Nguồn: [`results/tables/adapt_summary.csv`](results/tables/adapt_summary.csv) · script `src/06_adapt.py` · commit `7d42438`*

| method | macro_f1 | recall | precision | pr_auc |
|---|---|---|---|---|
| LR | 0.388 | 0.450 | 0.345 | 0.403 |
| LR+IW | 0.401 | 0.602 | 0.306 | 0.336 |
| LR+CORAL | 0.422 | 0.410 | 0.370 | 0.374 |
| XGB | 0.422 | 0.030 | 0.335 | 0.286 |
| XGB+IW | 0.459 | 0.183 | 0.285 | 0.345 |
| XGB+CORAL | 0.407 | 0.007 | 0.219 | 0.291 |
| MLP | 0.411 | 0.087 | 0.357 | 0.309 |
| MLP+DANN | 0.425 | 0.149 | 0.338 | 0.312 |
<!-- /table -->

- Thích nghi miền cũng **chỉ cải thiện ít**: XGB + IW 0.422 → 0.459 (recall 0.03 → 0.18), LR + CORAL 0.388 → 0.422,
  DANN 0.411 → 0.425 so với MLP thường. Không cách nào đưa macro-F1 về gần mức trong mạng (≈ 0.95).
- IW: cỡ mẫu hiệu dụng chỉ 0.1–2.6% số dòng nguồn (cột `ess`) → bộ phân loại miền tách được gần như hoàn toàn hai mạng,
  rất ít dòng nguồn "giống" đích, trọng số không đáng tin. Khớp với mục 3 (KS D lớn, t-SNE tách cụm).
- Tổng hợp mọi cách: [hình](results/figures/overview.png).

## Kết luận tạm thời
1. Mức giảm khi chuyển mạng rất lớn (macro-F1 ≈ 0.95 → ≈ 0.4) và không phải do một vài đặc trưng.
2. Nguyên nhân: lệch đặc trưng lớn (mục 3), lệch tỉ lệ tấn công (4% / 13% / 64%), đường tắt (TTL, port), nhóm tấn công
   chỉ có ở một mạng, và một phần nhỏ do nhãn không nhất quán giữa hai bộ (mục 5).
3. Cải thiện đơn giản và thích nghi miền không giám sát chỉ giúp tối đa ≈ 0.04 macro-F1 (trung bình) → cần dữ liệu có nhãn của mạng đích
   (dù ít) hoặc đặc trưng ít phụ thuộc mạng hơn.

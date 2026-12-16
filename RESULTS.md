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

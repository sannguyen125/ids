# Kết quả

Quy tắc: **không gõ số tay vào bảng.** Mỗi bảng nằm giữa `<!-- table: ... -->` và `<!-- /table -->`
và được sinh từ CSV gốc bằng `.venv/bin/python scripts/results_md.py --write`.
Kiểm tra trước khi báo cáo: `scripts/results_md.py --check` (lệch CSV hoặc tạo từ code chưa commit → lỗi).
Phần nhận xét viết tay đặt ngoài các khối bảng.

## 1. Dữ liệu gốc

<!-- table: results/tables/data_summary.csv cols=dataset,rows,cols,attacks,attack_rate,n_attack_types,nulls,label_attack_mismatch,sha1_ok pct=attack_rate -->
*Nguồn: [`results/tables/data_summary.csv`](results/tables/data_summary.csv) · script `scripts/verify_data.py` · commit `7c4be99`*

| dataset | rows | cols | attacks | attack_rate | n_attack_types | nulls | label_attack_mismatch | sha1_ok |
|---|---|---|---|---|---|---|---|---|
| NF-UNSW-NB15-v2 | 2 390 275 | 45 | 95 053 | 3.98% | 9 | 0 | 0 | ✓ |
| NF-CSE-CIC-IDS2018-v2 | 18 893 708 | 45 | 2 258 141 | 11.95% | 14 | 0 | 0 | ✓ |
| NF-ToN-IoT-v2 | 16 940 496 | 45 | 10 841 027 | 63.99% | 9 | 0 | 0 | ✓ |
<!-- /table -->

Nhận xét: tỉ lệ tấn công rất khác nhau giữa ba mạng (≈4% / 12% / 64%), tức là có lệch nhãn (label shift)
bên cạnh lệch đặc trưng. PR-AUC phụ thuộc tỉ lệ này nên khi so chéo mạng phải ghi kèm mốc ngẫu nhiên (= tỉ lệ tấn công).

Phân bố từng loại tấn công: [`results/tables/data_attack_types.csv`](results/tables/data_attack_types.csv).

# Quyết định

Mỗi mục: quyết định — lý do · đã loại.

- **D1. NetFlow v2 của UQ** (16/12) — cùng 43 đặc trưng ở 3 mạng, hay dùng cho đánh giá chéo (Sarhan 2022) · v3.
- **D2. `uv` + `.venv`, Python 3.11** (16/12) — Python hệ thống thiếu ensurepip · conda.
- **D3. XGBoost chạy GPU, LightGBM chạy CPU** (16/12) — LightGBM bản pip không có GPU · tự build LightGBM-GPU.
- **D4. Ngưỡng theo bài đánh giá mô hình** (16/12) — trên val nguồn: recall ≥ 0.90, tối đa precision, hoà lấy ngưỡng lớn;
  báo thêm ngưỡng tối ưu macro-F1 · ngưỡng 0.5 cố định; chọn ngưỡng trên mạng đích (rò nhãn).
- **D5. Mẫu ~1 triệu dòng/bộ, giữ tỉ lệ từng loại tấn công; loại hiếm giữ ≥ 2000 dòng** (chốt 17/12) —
  đủ RAM, đủ mẫu hiếm để phân tích lỗi (test ≥ 300 dòng/loại, trừ loại gốc < 2000 dòng). Tỉ lệ tấn công lệch
  không đáng kể (UNSW 3.98→4.27%, CIC 11.95→12.73%, ToN 63.99→64.15%). Chia phân tầng theo `Attack`.
  KNN train trên 100k dòng · toàn bộ dữ liệu (chậm); lấy mẫu cân bằng lớp (sai tỉ lệ thật).
- **D6. Dữ liệu và slide không vào git** (16/12; slide đã xoá khỏi server 17/12) — 6 GB, tải lại được (checksum ở `data/raw/SHA1SUMS`) · Git LFS.
- **D7. Bảng RESULTS.md sinh từ CSV** (16/12) — tránh gõ nhầm; `--check` phát hiện lệch · chép tay.
- **D8. Danh tính git `sannguyen125 <…@users.noreply.github.com>`** (16/12) — không lộ email thật; đổi được trước khi push.
- **D9. Dữ liệu tải lần 1 bị cắt cụt → xoá, tải lại** (16/12) — sai SHA1, mất lớp `backdoor` · dùng tạm bản cụt.
- **D10. Giữ dòng trùng, chia ngẫu nhiên; đánh dấu `seen_in_train`** (17/12) — bỏ IP/port thì 52–90% dòng gốc trùng
  y hệt. Giữ nguyên để không làm sai tỉ lệ thật (bỏ trùng làm UNSW 4→16% tấn công, ToN `scanning` 3,8 triệu → 27 nghìn).
  Báo điểm trong mạng trên cả test đầy đủ và phần test chưa thấy · bỏ trùng trước khi chia; chia theo nhóm vector
  (một vector chiếm 18% ToN → lệch tỉ lệ tập).
- **D11. Gộp tên tấn công về 12 nhóm chung** (`ATTACK_GROUP` trong `src/common.py`, 17/12) — để so recall theo nhóm
  khi chuyển mạng. CIC "Brute Force -Web/-XSS", "SQL Injection" → Web (CIC xếp là Web attack).
- **D12. Mô hình cơ sở dùng 41 đặc trưng (bỏ IP, giữ port/TTL)** (17/12) — đo đúng thực trạng "dùng hết đặc trưng";
  bỏ port/TTL là cải thiện 1 để so trước/sau · bỏ ngay từ đầu (mất mốc so sánh).
- **D13. Chọn siêu tham số theo PR-AUC trên val nguồn, lưới nhỏ (2–3 giá trị/mô hình)** (17/12) — PR-AUC không phụ thuộc
  ngưỡng, hợp dữ liệu lệch lớp; lưới nhỏ vì thời gian · tìm kiếm lớn, CV trên train (chậm, ít lợi).
- **D14. Bước 5 giữ siêu tham số của mô hình cơ sở, chỉ chọn lại ngưỡng** (17/12) — tách riêng tác động của từng thay đổi.
- **D15. Danh sách `NET_DEP` (port, TTL, DNS_QUERY_ID, cửa sổ TCP) và ngưỡng KS 0.5 chốt trước khi xem kết quả chéo mạng**
  (commit 14eee40) — theo hiểu biết miền, không nhìn test đích. Bảng mục 6 là so sánh thăm dò, không dùng để chọn cấu hình.
- **D16. Thích nghi miền với siêu tham số cố định** (17/12) — IW: LR phân loại miền trên 200k+200k dòng, chặn trọng số ≤ 100;
  CORAL ε = 1 (như bài gốc); MLP/DANN 256-128, Adam 1e-3, 5 epoch, λ tăng 0 → 1. Không có nhãn đích nên không chỉnh được
  theo đích · chỉnh trên val nguồn (không phản ánh đích).
- **D17. Chỉ làm tròn điểm của RF (9 chữ số)** (17/12) — RF cộng cây song song nên lệch ở chữ số 16 khi chạy lại;
  NB/LR tất định, làm tròn sẽ làm xác suất sát 1 dính nhau (mất thứ hạng, PR-AUC val NB −0.065) · làm tròn mọi mô hình;
  RF `n_jobs=1` (chậm).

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

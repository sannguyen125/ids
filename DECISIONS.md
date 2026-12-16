# Các quyết định

Mỗi mục: quyết định · lý do · phương án đã loại. Mới nhất ở dưới.

### D1. Dùng bộ NetFlow **v2** của UQ (không dùng v3) — 16/12
- Lý do: người dùng đã chọn; v2 có cùng 43 đặc trưng ở cả 3 mạng và được dùng nhiều trong các bài đánh giá chéo bộ dữ liệu (Sarhan et al. 2022).
- Đã loại: v3 (2025, thêm đặc trưng thời gian). Có thể nhắc ở phần hướng phát triển.

### D2. Môi trường `uv` + `.venv`, Python 3.11 — 16/12
- Lý do: Python hệ thống thiếu `ensurepip` nên `python -m venv` lỗi; `uv` có sẵn và cài nhanh. Python 3.11 do lab cung cấp.
- Đã loại: conda (chưa cài, nặng); Python 3.12+ (không cần).
- Ghim phiên bản: `requirements.txt` (gói chính) + `requirements.lock` (đầy đủ).

### D3. XGBoost là mô hình boosting chạy GPU; LightGBM chạy CPU — 16/12
- Lý do: XGBoost 3.2 bản pip có CUDA (đã thử chạy được); LightGBM bản pip không có GPU, muốn có phải tự build.
- Đã loại: tự build LightGBM-GPU (tốn thời gian, rủi ro).

### D4. Ngưỡng quyết định theo slide 36 (Model-assessment) — 16/12
- Quy tắc chính: trên val nguồn, giữ các ngưỡng có recall ≥ 0.90, chọn ngưỡng có precision cao nhất; hoà thì lấy ngưỡng lớn hơn.
- Báo thêm: ngưỡng tối ưu macro-F1 trên val nguồn, để so sánh.
- Lý do: bám kiến thức đã học; IDS ưu tiên không bỏ sót tấn công.
- Đã loại: ngưỡng cố định 0.5 (slide nói không tối ưu); chọn ngưỡng trên mạng đích (rò rỉ nhãn đích).

### D5. Lấy mẫu con ~1 triệu dòng/bộ, phân tầng theo `Attack`; KNN chỉ train trên 100 nghìn dòng — 16/12 (đề xuất, sẽ xem lại ngày 17/12)
- Lý do: tổng 38 triệu dòng; 1 triệu dòng × 43 cột float32 ≈ 170 MB, đủ để train mọi mô hình trong 31 GB RAM. KNN dự đoán chậm khi tập train lớn.
- Phân tầng theo `Attack` (không chỉ `Label`) để giữ tỉ lệ các loại tấn công hiếm (Worms 164 dòng, ransomware 3 425 dòng).
- Đã loại: dùng toàn bộ dữ liệu (chậm, không cần cho kết luận); lấy mẫu cân bằng lớp (làm sai tỉ lệ thật của mạng đích).

### D6. Không đưa slide môn học và dữ liệu vào git — 16/12
- Lý do: slide là tài liệu của giảng viên (bản quyền); dữ liệu 6 GB, tải lại được từ UQ (checksum ở `data/raw/SHA1SUMS`).
- Đã loại: Git LFS (không cần, tốn hạn mức).

### D7. Bảng trong RESULTS.md sinh tự động từ CSV — 16/12
- Lý do: tránh gõ nhầm số; `scripts/results_md.py --check` phát hiện lệch giữa RESULTS.md và CSV, và phát hiện kết quả tạo từ code chưa commit.
- Đã loại: chép tay số vào RESULTS.md (dễ sai, khó kiểm tra).

### D8. Danh tính git riêng cho repo: `sannguyen125 <sannguyen125@users.noreply.github.com>` — 16/12
- Lý do: cấu hình toàn cục của server đang để chữ mẫu; dùng email noreply để không lộ email thật trên repo công khai.
- Người dùng có thể đổi trước khi push.

### D9. Dữ liệu tải lần 1 bị cắt cụt → xoá, tải lại — 16/12
- CIC-2018 (1,55 GB) và ToN-IoT (1,23 GB) sai SHA1 và dừng giữa một dòng; ToN-IoT mất hẳn lớp `backdoor`.
- Đã loại: dùng tạm bản cụt (thiếu loại tấn công, lệch tỉ lệ nhãn → kết luận sai).

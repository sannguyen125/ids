# Tình trạng

_Cập nhật 17/12/2026, 04:00 (cuối phiên 1)_

## Đã xong
- 16/12: môi trường, dữ liệu (khớp SHA1), git, tệp quản lý, `.claude/`.
- 17/12 (làm sớm việc của 17–19/12), kết quả ở RESULTS.md mục 2–6:
  - `01_prepare` (mẫu + chia), `02_shift` (KS, trùng vector, PCA/t-SNE): chạy lại ra giống hệt; `auditor` không thấy rò rỉ.
  - `03_baseline` (6 mô hình, chéo mạng, bootstrap GPU; `src/metrics.py` khớp sklearn) + `03b` (bảng, ma trận).
  - `04_errors` (nhầm lẫn, theo nhóm tấn công, nhãn mâu thuẫn, SHAP).
  - `05_improve` (cải thiện 1–4) + `05b` (bảng trước/sau).
  - `06_adapt` (IW, CORAL, MLP, DANN) + `07_overview` (hình tổng hợp). RESULTS mục 7 + kết luận tạm thời.
  - `auditor` đã kiểm tra bước 1–2, 3–5, 6: không rò nhãn/rò test; mọi điểm nêu ra đã sửa.

## Phát hiện chính
- Chuyển mạng: macro-F1 0.93–0.96 → 0.38–0.45 (NB 0.26). RF/XGB recall ≈ 0 ở mạng khác; LR/SVM ≈ 0.45.
- 45–89% test trùng train → điểm trong mạng bị thổi phồng 0.04–0.08.
- SHAP: UNSW dựa vào MIN_TTL (đường tắt). Nhãn mâu thuẫn CIC18/ToN chỉ giải thích 8% lỗi.
- Không cách nào (1–4, IW, CORAL, DANN) cải thiện ổn định: ≤ 4/6 cặp, trung bình ≤ +0.04. Hai mạng tách rời
  (AUC phân loại miền 0.94–1.00); DANN không làm đặc trưng bất biến miền (0.988 so với 0.994).

## Đang làm
- Không có lần chạy nào. Tái lập bước 3: giống hệt trừ RF (≤ 0.0007, do cộng song song) → đã sửa `score()`.

## Tiếp theo (18–21/12)
1. Chạy lại toàn bộ 01 → 07 từ đầu (≈ 2,5 giờ), so với kết quả hiện tại (xác nhận bản sửa RF).
2. README cho bạn cùng nhóm: quy trình, ý nghĩa từng bảng/hình, cách trình bày.
3. (Tuỳ thời gian) Thêm: dùng một ít nhãn đích (few-shot) để cho thấy chi phí cần thiết; LightGBM.

## Ghi chú cho phiên mới
- Thứ tự chạy lại: `01_prepare` → `02_shift` → `03_baseline` (tmux, ~65 phút) → `03b` → `04_errors` → `05_improve`
  (tmux, ~25 phút) → `05b` → `06_adapt` (tmux, ~20 phút) → `07_overview` → `scripts/results_md.py --write`.
- Bảng `baseline_*` hiện là lần chạy 1 (trước khi `score()` làm tròn); lần chạy lại toàn bộ sẽ thay chúng.
- Trước khi so SHA1: lưu SHA1 các CSV hiện tại; parquet so theo nội dung, không theo SHA1 (auditor ghi nhận).
- `data/processed/` (Parquet + `scores/`) đã có trên server, không trong git.

## Vướng mắc
- Push GitHub: chờ người dùng đồng ý (server chưa có thông tin đăng nhập).
- Mẫu báo cáo của Khoa: chưa có (cần trước 23/12).

## Kế hoạch
| Ngày | Việc | |
|---|---|---|
| 16/12 | Môi trường, dữ liệu, git | ✅ |
| 17/12 | Chia dữ liệu, độ lệch, mô hình cơ sở, phân tích lỗi, cải thiện 1–4 | ✅ |
| 18–20/12 | Thích nghi miền ✅; kiểm tra, chạy lại toàn bộ | ⏳ |
| 21/12 | Dự phòng, chạy lại từ đầu, README cho bạn cùng nhóm | ⏳ |
| 23–25/12 | Báo cáo .docx, in | ⏳ |

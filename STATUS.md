# Tình trạng

_Cập nhật 17/12/2026, 15:00 (phiên 2)_

## Đã xong
- 16/12: môi trường, dữ liệu (khớp SHA1), git, tệp quản lý, `.claude/`.
- 17/12 (làm sớm việc của 17–19/12), kết quả ở RESULTS.md mục 2–6:
  - `01_prepare` (mẫu + chia), `02_shift` (KS, trùng vector, PCA/t-SNE): chạy lại ra giống hệt; `auditor` không thấy rò rỉ.
  - `03_baseline` (6 mô hình, chéo mạng, bootstrap GPU; `src/metrics.py` khớp sklearn) + `03b` (bảng, ma trận).
  - `04_errors` (nhầm lẫn, theo nhóm tấn công, nhãn mâu thuẫn, SHAP).
  - `05_improve` (cải thiện 1–4) + `05b` (bảng trước/sau).
  - `06_adapt` (IW, CORAL, MLP, DANN) + `07_overview` (hình tổng hợp). RESULTS mục 7 + kết luận tạm thời.
  - `auditor` đã kiểm tra bước 1–2, 3–5, 6: không rò nhãn/rò test; mọi điểm nêu ra đã sửa.
- 17/12 phiên 2: chạy lại toàn bộ 01 → 07 (`scripts/run_all.sh`, commit `fd8e675`, 1 giờ 50 phút), so với bản cũ:
  - 01, 02, 04 (trừ nhầm lẫn), KNN/SVM/XGB, MLP/DANN: giống hệt (chỉ khác chữ số thứ 7 do CSV cũ lưu 6 chữ số).
  - Lần chạy đầu phát hiện `score()` làm tròn 9 chữ số làm hỏng NB/LR (xác suất sát 1 dính nhau, PR-AUC val NB
    giảm tới 0.065) → dừng, sửa chỉ làm tròn RF (`fd8e675`), chạy lại.
  - RF lệch ≤ 0.0007 (bản cũ chưa làm tròn). `errors_confusion` lệch 1 dòng ở 2 ô (bảng cũ dùng ngưỡng 6 chữ số).
    LR+IW/LR+CORAL lệch ≤ 0.003 (bản cũ chạy khi LR còn bị làm tròn). XGB+CORAL wins 2 → 1 (cặp CIC18 → UNSW
    chênh 1.6e-7 là nhiễu làm tròn, nay = 0). Kết luận không đổi.
  - Chạy `03_baseline` lần 2 cùng seed: SHA1 `baseline_metrics`, `baseline_by_group`, 12 tệp scores giống hệt
    (RF đã tái lập); `baseline_hparams` chỉ khác `fit_seconds`.
  - README.md cho bạn cùng nhóm.

## Phát hiện chính
- Chuyển mạng: macro-F1 0.93–0.96 → 0.38–0.45 (NB 0.26). RF/XGB recall ≈ 0 ở mạng khác; LR/SVM ≈ 0.45.
- 45–89% test trùng train → điểm trong mạng bị thổi phồng 0.04–0.08.
- SHAP: UNSW dựa vào MIN_TTL (đường tắt). Nhãn mâu thuẫn CIC18/ToN chỉ giải thích 8% lỗi.
- Không cách nào (1–4, IW, CORAL, DANN) cải thiện ổn định: ≤ 4/6 cặp, trung bình ≤ +0.04. Hai mạng tách rời
  (AUC phân loại miền 0.94–1.00); DANN không làm đặc trưng bất biến miền (0.988 so với 0.994).

## Đang làm
- Không có lần chạy nào.

## Tiếp theo (18–21/12)
1. (Tuỳ thời gian) Thêm: dùng một ít nhãn đích (few-shot) để cho thấy chi phí cần thiết; LightGBM.

## Ghi chú cho phiên mới
- Chạy lại toàn bộ: `scripts/run_tmux.sh all scripts/run_all.sh` (≈ 1 giờ 50 phút; 03 ~65, 05 ~23, 06 ~20 phút).
- Bản trước lần chạy lại (SHA1 + bản sao `data/processed`): `logs/prev_run/` (không trong git).
- Parquet so theo nội dung, không theo SHA1 (auditor ghi nhận).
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

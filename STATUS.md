# Tình trạng

_Cập nhật 17/12/2026, 02:00_

## Đã xong
- 16/12: môi trường, dữ liệu (khớp SHA1), git, tệp quản lý, `.claude/`.
- 17/12 (làm sớm việc của 17–19/12), kết quả ở RESULTS.md mục 2–6:
  - `01_prepare` (mẫu + chia), `02_shift` (KS, trùng vector, PCA/t-SNE): chạy lại ra giống hệt; `auditor` không thấy rò rỉ.
  - `03_baseline` (6 mô hình, chéo mạng, bootstrap GPU; `src/metrics.py` khớp sklearn) + `03b` (bảng, ma trận).
  - `04_errors` (nhầm lẫn, theo nhóm tấn công, nhãn mâu thuẫn, SHAP).
  - `05_improve` (cải thiện 1–4) + `05b` (bảng trước/sau).

## Phát hiện chính
- Chuyển mạng: macro-F1 0.93–0.96 → 0.38–0.45 (NB 0.26). RF/XGB recall ≈ 0 ở mạng khác; LR/SVM ≈ 0.45.
- 45–89% test trùng train → điểm trong mạng bị thổi phồng 0.04–0.08.
- SHAP: UNSW dựa vào MIN_TTL (đường tắt). Nhãn mâu thuẫn CIC18/ToN chỉ giải thích 8% lỗi.
- Cải thiện 1–4 giúp ít, không đều (so sánh thăm dò; thay đổi lớn nhất LR + `ks_select` 0.388 → 0.430).

## Đang làm
- tmux `adapt`: `06_adapt.py` (IW, CORAL, MLP, DANN).
- Tái lập 03 (chạy lại 17/12): mọi mô hình giống hệt, trừ RF lệch ≤ 0.0007 (cộng xác suất song song, lệch chữ số 16
  đúng tại ngưỡng). Đã sửa: `score()` làm tròn 9 chữ số. Bảng giữ bản lần 1; chạy lại toàn bộ 21/12 để xác nhận.

## Tiếp theo (20/12, điểm cộng)
1. Importance weighting, CORAL (LR/XGB), DANN với MLP trên GPU — dùng train đích không nhãn.
2. MLP thường (không thích nghi) làm mốc cho DANN.
3. Gọi `auditor` kiểm tra bước 6. (Bước 3–5 đã kiểm tra 17/12: không lỗi nghiêm trọng, đã sửa các điểm nêu ra.)

## Vướng mắc
- Push GitHub: chờ người dùng đồng ý (server chưa có thông tin đăng nhập).
- Mẫu báo cáo của Khoa: chưa có (cần trước 23/12).

## Kế hoạch
| Ngày | Việc | |
|---|---|---|
| 16/12 | Môi trường, dữ liệu, git | ✅ |
| 17/12 | Chia dữ liệu, độ lệch, mô hình cơ sở, phân tích lỗi, cải thiện 1–4 | ✅ |
| 18–20/12 | Importance weighting, CORAL, DANN; kiểm tra lại toàn bộ | ⏳ |
| 21/12 | Dự phòng, chạy lại từ đầu, README cho bạn cùng nhóm | ⏳ |
| 23–25/12 | Báo cáo .docx, in | ⏳ |

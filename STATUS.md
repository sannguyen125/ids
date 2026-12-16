# Tình trạng

_Cập nhật 17/12/2026_

## Đã xong
- 16/12: môi trường (`.venv`, GPU OK), dữ liệu (3 CSV khớp SHA1), git, tệp quản lý, `.claude/`.
- 17/12: `src/01_prepare.py` (mẫu 1 triệu dòng/bộ, chia 70/15/15) và `src/02_shift.py` (KS, trùng vector, PCA/t-SNE).
  Chạy lại cùng seed ra giống hệt. Kết quả: RESULTS.md mục 2–3.

## Phát hiện cần nhớ
- 45–89% dòng test trùng y hệt train (khi bỏ IP/port) → điểm trong mạng bị thổi phồng (D10).
- CIC18 và ToN có vector giống hệt nhưng khác nhãn (43% số dòng trùng) → lệch khái niệm.

## Đang làm (17/12, làm sớm việc của 18–19/12)
- `03_baseline.py` đang chạy trong tmux `baseline` (~1 giờ). Đã thử `--quick` OK; `src/metrics.py` khớp sklearn.
- Sau đó: `03b_baseline_report.py` (bảng + ma trận), `04_errors.py` (nhầm lẫn, theo nhóm tấn công, nhãn mâu thuẫn,
  SHAP), `05_improve.py` (cải thiện 1–4, LR/RF/XGB). Chạy lại 03 để kiểm tra tái lập (code đã tách `src/models.py`).

Lưu ý:
- Mốc PR-AUC = tỉ lệ tấn công của **mẫu** (split_summary.csv).
- Đường tắt có thể có: MIN_TTL (UNSW: bình thường 31, tấn công 254), DNS_QUERY_ID → cải thiện 1 bỏ chúng.

## Vướng mắc
- Push GitHub: chờ người dùng đồng ý (server chưa có thông tin đăng nhập).
- Mẫu báo cáo của Khoa: chưa có (cần trước 23/12).

## Kế hoạch
| Ngày | Việc | |
|---|---|---|
| 16/12 | Môi trường, dữ liệu, git | ✅ |
| 17/12 | Chia dữ liệu, đo độ lệch | ✅ |
| 18/12 | Mô hình cơ sở, ma trận chéo mạng, bootstrap | ⏳ |
| 19/12 | Phân tích lỗi, SHAP, cải thiện 1–4 | ⏳ |
| 20/12 | Importance weighting, CORAL, DANN | ⏳ |
| 21/12 | Dự phòng, chạy lại từ đầu, README cho bạn cùng nhóm | ⏳ |
| 23–25/12 | Báo cáo .docx, in | ⏳ |

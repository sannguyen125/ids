# Tình trạng

_Cập nhật 17/12/2026_

## Đã xong
- 16/12: môi trường (`.venv`, GPU OK), dữ liệu (3 CSV khớp SHA1), git, tệp quản lý, `.claude/`.
- 17/12: `src/01_prepare.py` (mẫu 1 triệu dòng/bộ, chia 70/15/15) và `src/02_shift.py` (KS, trùng vector, PCA/t-SNE).
  Chạy lại cùng seed ra giống hệt. Kết quả: RESULTS.md mục 2–3.

## Phát hiện cần nhớ
- 45–89% dòng test trùng y hệt train (khi bỏ IP/port) → điểm trong mạng bị thổi phồng (D10).
- CIC18 và ToN có vector giống hệt nhưng khác nhãn (43% số dòng trùng) → lệch khái niệm.

## Tiếp theo (18/12)
1. `src/03_baseline.py`: 6 mô hình trong Pipeline (LR, KNN, NB, LinearSVM, RF, XGBoost), đặc trưng = `feature_cols()`.
   Chọn siêu tham số + ngưỡng trên val nguồn. Đánh giá: trong mạng (test đầy đủ + chưa thấy), chéo 3×3, train 2 test 1.
2. Bootstrap CI B=2000 → bảng chính + heatmap.

Lưu ý từ `auditor` (17/12):
- `*_SECOND_BYTES` có giá trị tới 1e304 → bước đầu Pipeline phải là log(1+|x|) (không thì StandardScaler/float32 hỏng).
- Đường tắt có thể có: MIN_TTL (UNSW: bình thường 31, tấn công 254), DNS_QUERY_ID → xét ở cải thiện 1.
- Mốc PR-AUC = tỉ lệ tấn công của **mẫu** (split_summary.csv), không phải dữ liệu gốc.

## Vướng mắc
- Push GitHub: chờ người dùng đồng ý (server chưa có thông tin đăng nhập).
- Slide trong `slides/`: hỏi người dùng có xoá không.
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

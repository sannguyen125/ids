# Tình trạng dự án

_Cập nhật: 16/12/2026, 23:30_

## Đang làm
Xong phần thiết lập (môi trường, git, dữ liệu, tệp quản lý, hooks/skills). Chưa push lên GitHub (chờ người dùng đồng ý).

## Việc tiếp theo (17/12)
1. `src/01_prepare.py`: CSV → lấy mẫu con phân tầng theo `Attack` (seed 42) → chia 70/15/15 phân tầng theo `Label` → Parquet.
2. Ánh xạ loại tấn công của 3 bộ về nhóm chung (DoS, DDoS, Scan, Brute force, Web/Injection, Backdoor/Bot, Khác).
3. Gọi subagent `auditor` kiểm tra rò rỉ giữa các tập.
4. `src/02_shift.py`: KS từng đặc trưng cho mọi cặp mạng, PCA + t-SNE.

## Vướng mắc / cần người dùng
- **Push lên GitHub**: server chưa có thông tin đăng nhập GitHub (không có `gh`, không có token). Cần người dùng đồng ý push và cấp token (hoặc tự push).
- **Danh tính git**: repo đang dùng `sannguyen125 <sannguyen125@users.noreply.github.com>` (cấu hình riêng repo). Cấu hình git toàn cục của server đang để chữ mẫu `<Tên bạn>`.
- Mẫu bìa/định dạng báo cáo của Khoa: chưa có (cần trước 23/12).

## Kế hoạch đến 21/12
| Ngày | Việc | Sản phẩm | Trạng thái |
|---|---|---|---|
| 16/12 | Đọc slide, kiểm tra server, môi trường, git, tải + kiểm tra dữ liệu | `.venv`, `data/raw`, `data_summary.csv` | ✅ |
| 17/12 | Chuẩn bị dữ liệu (lấy mẫu, chia), đo độ lệch (KS, PCA, t-SNE) | bảng KS, hình PCA/t-SNE | ⏳ |
| 18/12 | 7 mô hình trong Pipeline: trong mạng, chéo mạng 3×3, train 2 test 1, bootstrap CI | bảng chính + heatmap | ⏳ |
| 19/12 | Phân tích lỗi (ma trận nhầm lẫn, recall theo loại tấn công, SHAP); cải thiện 1–4 | bảng cải thiện 1–4 | ⏳ |
| 20/12 | Điểm cộng: importance weighting, CORAL, DANN | bảng "trước và sau" | ⏳ |
| 21/12 | Dự phòng; chạy lại toàn bộ từ đầu; README cho bạn cùng nhóm | `results/` chốt | ⏳ |
| 23–25/12 | Viết báo cáo .docx, in 25/12 | báo cáo | ⏳ |

## Nhật ký
- 16/12: Tải dữ liệu lần 1: CIC-2018 và ToN-IoT bị cắt cụt (sai SHA1, ToN mất lớp `backdoor`) → xoá. Tải lại lần 2: cả 3 khớp SHA1.
- 16/12: Môi trường đạt hết kiểm tra (`check_env.py`); `verify_data.py` chạy 2 lần ra CSV giống hệt.
- 16/12: Thêm `.claude/` (hook chặn push + nhắc STATUS.md, skill verify-data / run-experiment / check-results,
  subagent `auditor`) và `scripts/run_tmux.sh`. Hook đã thử: đang hoạt động. Auditor chưa chạy lần nào
  (chưa có dữ liệu đã chia); sẽ chạy thử lần đầu ngày 17/12.

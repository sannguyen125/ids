# Tình trạng dự án

_Cập nhật: 16/12/2026, 23:40 (trước khi compact hội thoại)_

## Đã làm (16/12)
- **Slide**: đọc 8 tệp trong `slides/`. Model-assessment.pdf là quan trọng nhất: chọn ngưỡng (slide 36),
  bootstrap B=2000 phân vị 2.5–97.5% (slide 47, 51), Pipeline chống rò rỉ (slide 31–32), checklist báo cáo (slide 57).
  Đã học: LR, KNN, NB, SVM, DT/RF, boosting (XGBoost/LightGBM/CatBoost), đánh giá mô hình.
  Ngoài bài (điểm cộng): MLP, KS, t-SNE, SHAP, importance weighting, CORAL, DANN.
- **Server**: Ubuntu 22.04, RTX 2080 Ti báo 22 GB (đã thử cấp phát 18 GB được), driver 620.70, 44 luồng, 31 GB RAM, tmux 3.2a.
- **Môi trường**: `.venv` (uv, Python 3.11), torch 2.15+cu132, XGBoost GPU chạy được. `scripts/check_env.py` đạt hết.
- **Dữ liệu**: 3 CSV trong `data/raw/{unsw,cic2018,toniot}/`, đều khớp SHA1 chính thức (lần tải đầu 2 tệp bị cắt cụt → đã xoá, tải lại).
  `scripts/verify_data.py` → `results/tables/data_summary.csv`, `data_attack_types.csv`; chạy 2 lần ra giống hệt.
- **Git**: 5 commit trên máy (`8250e2e` → `18255ee`), remote `origin` = https://github.com/sannguyen125/ids.git, **chưa push**.
  `core.hooksPath=.githooks` (pre-commit chặn dữ liệu/mô hình/tệp > 5 MB/bí mật).
- **Tệp quản lý**: CLAUDE.md, STATUS.md, DECISIONS.md (D1–D9), RESULTS.md (bảng sinh từ CSV bằng `scripts/results_md.py`),
  data/SOURCES.md. KE_HOACH.md đã gộp vào STATUS.md.
- **.claude/**: hook `git_guard.sh` (chặn `git push`; chỉ cho qua khi có tiền tố `IDS_PUSH_APPROVED=1`, chỉ dùng sau khi
  người dùng đồng ý trong chat; nhắc stage STATUS.md khi commit), skills `verify-data` / `run-experiment` / `check-results`,
  subagent `auditor` (chưa chạy lần nào). `scripts/run_tmux.sh` đã thử chạy được.

## Đang làm
Không có lần chạy nào đang chạy. Chờ người dùng trả lời về push (xem "Vướng mắc").

## Việc tiếp theo (17/12)
1. `src/01_prepare.py`: đọc CSV bằng polars → lấy mẫu con ~1 triệu dòng/bộ, phân tầng theo `Attack` (seed 42; UNSW 2,39 triệu
   dòng có thể giữ nhiều hơn) → chia 70/15/15 phân tầng theo `Label` → Parquet ở `data/processed/`. Giữ cột `Attack`.
   Xem lại D5 (cỡ mẫu) và ghi quyết định cuối vào DECISIONS.md.
2. Ánh xạ loại tấn công của 3 bộ về nhóm chung (DoS, DDoS, Scan/Recon, Brute force, Web/Injection, Backdoor/Bot, Khác);
   đánh dấu loại chỉ có ở một mạng ("chưa thấy" khi chuyển mạng).
3. Gọi subagent `auditor` lần đầu (trùng dòng giữa các tập, tỉ lệ nhãn, fit đúng tập).
4. `src/02_shift.py`: KS từng đặc trưng cho mọi cặp mạng, PCA + t-SNE (lấy mẫu nhỏ) → CSV/PNG.
5. Cập nhật RESULTS.md (khối `<!-- table: -->`), STATUS.md; commit sau mỗi bước.

## Vướng mắc / cần người dùng
- **Push lên GitHub**: đã hỏi, chưa có trả lời. Server chưa có thông tin đăng nhập GitHub (không có `gh`, không có token).
  Người dùng chọn: tự `git push -u origin main`, hoặc đưa fine-grained token chỉ cho repo này.
- **Danh tính git**: repo đang dùng `sannguyen125 <sannguyen125@users.noreply.github.com>`. Hỏi người dùng có muốn đổi
  trước khi push không. Cấu hình git toàn cục của server đang để chữ mẫu `<Tên bạn>` (không sửa).
- Mẫu bìa/định dạng báo cáo của Khoa: chưa có (cần trước 23/12).

## Kế hoạch đến 21/12
| Ngày | Việc | Sản phẩm | Trạng thái |
|---|---|---|---|
| 16/12 | Đọc slide, kiểm tra server, môi trường, git, tải + kiểm tra dữ liệu, tệp quản lý | `.venv`, `data/raw`, `data_summary.csv` | ✅ |
| 17/12 | Chuẩn bị dữ liệu (lấy mẫu, chia), đo độ lệch (KS, PCA, t-SNE) | bảng KS, hình PCA/t-SNE | ⏳ |
| 18/12 | 7 mô hình trong Pipeline: trong mạng, chéo mạng 3×3, train 2 test 1, bootstrap CI | bảng chính + heatmap | ⏳ |
| 19/12 | Phân tích lỗi (ma trận nhầm lẫn, recall theo loại tấn công, SHAP); cải thiện 1–4 | bảng cải thiện 1–4 | ⏳ |
| 20/12 | Điểm cộng: importance weighting, CORAL, DANN | bảng "trước và sau" | ⏳ |
| 21/12 | Dự phòng; chạy lại toàn bộ từ đầu; README cho bạn cùng nhóm | `results/` chốt | ⏳ |
| 23–25/12 | Viết báo cáo .docx, in 25/12 | báo cáo | ⏳ |

Người dùng thi môn khác ngày 22/12; mỗi ngày dành khoảng 1 giờ đọc code và hỏi.

## Nhật ký
- 16/12: Tải dữ liệu lần 1: CIC-2018 và ToN-IoT bị cắt cụt (sai SHA1, ToN mất lớp `backdoor`) → xoá. Tải lại lần 2: cả 3 khớp SHA1.
- 16/12: Môi trường đạt hết kiểm tra (`check_env.py`); `verify_data.py` chạy 2 lần ra CSV giống hệt.
- 16/12: Thêm `.claude/` và `scripts/run_tmux.sh`. Hook đã thử: đang hoạt động.
  Đã sửa 4 lỗi phát hiện khi tự kiểm tra: meta `dirty` bỏ sót tệp chưa commit; regex RESULTS.md bắt nhầm dòng hướng dẫn;
  hook chặn nhầm chữ "git push" trong thông điệp commit; hook nhắc STATUS.md nhầm khi cùng lệnh đã `git add` nó.

# IDS chéo mạng (BTL Học máy, PTIT)

Train ở mạng A, triển khai ở mạng B: đo mức giảm, tìm nguyên nhân, thử cải thiện. Dữ liệu: NF-UNSW-NB15-v2,
NF-CSE-CIC-IDS2018-v2, NF-ToN-IoT-v2 (43 đặc trưng NetFlow chung). Code + kết quả xong **21/12/2026**, báo cáo .docx **26/12**.
Đọc [STATUS.md](STATUS.md) trước · [DECISIONS.md](DECISIONS.md) · [RESULTS.md](RESULTS.md) · [data/SOURCES.md](data/SOURCES.md)

## Người dùng
Sinh viên, giảng lại cho bạn cùng nhóm. Trả lời, chú thích bằng **tiếng Việt**; nói "làm gì, vì sao".
Code và tài liệu **gọn, sạch, không dài dòng**.

## Quy tắc đánh giá (theo bài "Đánh giá mô hình" của môn)
Môn đã học: LR, KNN, NB, SVM, DT/RF, boosting, đánh giá mô hình. Ngoài bài (điểm cộng): MLP, KS, t-SNE, SHAP, thích nghi miền.
- Chia 70/15/15 phân tầng, `SEED = 42`. Đặc trưng lấy bằng `feature_cols()` (không bao giờ dùng cột phụ).
- Siêu tham số, ngưỡng: **chỉ val mạng nguồn**. Không dùng nhãn mạng đích cho lựa chọn nào.
- Chuẩn hoá, cân bằng lớp, chọn đặc trưng nằm trong Pipeline, fit trên train.
- Thích nghi miền: chỉ dùng đặc trưng không nhãn từ **train** mạng đích, không bao giờ từ test.
- Ngưỡng chính: recall ≥ 0.90 trên val, tối đa precision, hoà lấy ngưỡng lớn; báo thêm ngưỡng tối ưu macro-F1.
- Chỉ số: macro-F1, PR-AUC (kèm mốc = tỉ lệ tấn công), recall tấn công; bootstrap B=2000, phân vị 2.5–97.5%.
- Test dùng một lần cho cấu hình đã chốt.

## Quy tắc làm việc
- Bảng/hình lưu bằng `save_table`/`save_figure` (kèm `.meta.json`). RESULTS.md: chỉ dùng khối `<!-- table: -->`.
- Commit code trước khi chạy lấy kết quả. Commit mỗi bước, kèm STATUS.md. **Không push khi chưa hỏi.**
- Chạy > 5 phút: tmux (`scripts/run_tmux.sh`). Không chạy code nằm trong thư mục dữ liệu.
- Tự kiểm tra trước khi báo: `results_md.py --check`; chạy lại cùng seed so SHA1; sau khi chia dữ liệu gọi `auditor`.
  Bất thường thì nói rõ.

## Lệnh
```bash
.venv/bin/python scripts/check_env.py      # môi trường + GPU
.venv/bin/python scripts/verify_data.py    # dữ liệu gốc
.venv/bin/python src/01_prepare.py         # mẫu + chia → data/processed/*.parquet
.venv/bin/python src/02_shift.py           # độ lệch giữa mạng
.venv/bin/python scripts/results_md.py --write|--check
scripts/run_tmux.sh <tên> <lệnh...>        # log ở logs/<tên>.log
```

## Môi trường
Ubuntu 22.04, RTX 2080 Ti (22 GB), 44 luồng, 31 GB RAM. `.venv` bằng `uv` (Python 3.11), torch 2.15+cu132,
XGBoost `device="cuda"`, LightGBM chỉ CPU. Sau khi clone: `git config core.hooksPath .githooks`.

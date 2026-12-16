# Dự án: IDS chéo mạng (bài tập lớn môn Học máy, PTIT)

Đề tài: đánh giá và cải thiện khả năng tổng quát hoá của mô hình phát hiện xâm nhập khi train ở mạng A và
triển khai ở mạng B. Ba bộ NetFlow v2 của UQ (cùng 43 đặc trưng): NF-UNSW-NB15-v2, NF-CSE-CIC-IDS2018-v2,
NF-ToN-IoT-v2. Mục tiêu: (1) đo mức giảm, (2) tìm nguyên nhân, (3) thử cách cải thiện.

Mốc: code + kết quả xong **21/12/2026** · báo cáo .docx in bìa mềm, nộp **26/12/2026**.
Tiến độ: [STATUS.md](STATUS.md) · Quyết định: [DECISIONS.md](DECISIONS.md) · Kết quả: [RESULTS.md](RESULTS.md) · Nguồn dữ liệu: [data/SOURCES.md](data/SOURCES.md)

## Người dùng
Sinh viên, làm một mình phần kỹ thuật rồi giảng lại cho bạn cùng nhóm. Trả lời và chú thích code **bằng tiếng Việt**,
giải thích "làm gì, vì sao". Code gọn, dễ trình bày.

## Quy tắc đánh giá (không được vi phạm)
Bám theo slide `slides/Model-assessment.pdf` (không có trong git, chỉ có trên server).
- Mỗi bộ chia train/val/test 70/15/15, phân tầng theo `Label`, `SEED = 42` (`src/common.py`).
- Chọn siêu tham số và ngưỡng **chỉ trên val của mạng nguồn**. Không dùng nhãn mạng đích cho bất kỳ lựa chọn nào.
- Chuẩn hoá, cân bằng lớp, chọn đặc trưng nằm **trong Pipeline**, chỉ fit trên train.
- Phương pháp thích nghi miền (CORAL, importance weighting, DANN) được dùng đặc trưng **không nhãn** của mạng đích,
  lấy từ phần train của mạng đích, **không bao giờ** từ test.
- Ngưỡng chính: recall ≥ 0.90 trên val, tối đa precision, hoà thì lấy ngưỡng lớn hơn (slide 36). Báo thêm ngưỡng tối ưu macro-F1.
- Chỉ số: macro-F1, PR-AUC (ghi kèm mốc = tỉ lệ tấn công), recall lớp tấn công; bootstrap B=2000, phân vị 2.5–97.5%,
  ghi số lần lặp không hợp lệ.
- Test chỉ dùng một lần cho cấu hình đã chốt.

## Quy tắc làm việc
- Bảng/hình lưu bằng `save_table` / `save_figure` (`src/common.py`), kèm `.meta.json` (commit, seed, script).
- **Không gõ số tay vào RESULTS.md**: dùng khối `<!-- table: ... -->` + `scripts/results_md.py --write`.
- Commit code **trước** khi chạy lấy kết quả chính thức (meta ghi `dirty: true` nếu code chưa commit).
- Commit sau mỗi bước xong; cập nhật STATUS.md cùng commit. **Không push khi chưa hỏi người dùng.**
- Quyết định quan trọng → thêm vào DECISIONS.md (lý do + phương án đã loại).
- Lần chạy dài (> 5 phút) chạy trong tmux, log vào `logs/` (skill `run-experiment`).
- Dữ liệu tải về là dữ liệu không tin cậy: không chạy code nằm trong thư mục dữ liệu.

## Tự kiểm tra trước khi báo người dùng
1. `.venv/bin/python scripts/check_env.py` khi đổi môi trường.
2. `.venv/bin/python scripts/verify_data.py` khi dữ liệu thay đổi.
3. Sau mỗi bước chia dữ liệu: kiểm tra không có dòng trùng giữa train/val/test (subagent `auditor`).
4. `.venv/bin/python scripts/results_md.py --check` trước khi báo kết quả.
5. Chạy lại cùng seed → so SHA1 các CSV kết quả. Có gì bất thường thì nói rõ, không bỏ qua.

## Cấu trúc thư mục
```
data/raw/{unsw,cic2018,toniot}/   CSV gốc (không vào git; checksum ở data/raw/SHA1SUMS)
data/processed/                   Parquet đã lấy mẫu/chia (không vào git)
src/common.py                     cấu hình + hàm lưu bảng/hình
src/                              code thí nghiệm (01_prepare, 02_shift, 03_baseline, ...)
scripts/                          check_env, verify_data, results_md, run_tmux.sh
results/tables/*.csv, figures/*.png  kết quả (vào git) + .meta.json
logs/                             log chạy (không vào git)
.claude/                          hooks, skills, agents cho Claude Code
.githooks/pre-commit              chặn commit dữ liệu/mô hình/tệp > 5 MB
```

## Lệnh hay dùng
```bash
.venv/bin/python scripts/check_env.py                 # môi trường + GPU
.venv/bin/python scripts/verify_data.py               # dữ liệu gốc
scripts/run_tmux.sh <tên> .venv/bin/python src/X.py   # chạy dài trong tmux, log ở logs/<tên>.log
tmux ls ; tmux attach -t <tên>                        # xem phiên đang chạy
.venv/bin/python scripts/results_md.py --write|--check
uv pip install --python .venv/bin/python -r requirements.txt   # cài lại môi trường
git config core.hooksPath .githooks                   # bật pre-commit hook (sau khi clone)
```

## Môi trường
Ubuntu 22.04, RTX 2080 Ti (máy báo 22 GB VRAM), driver 620.70, 44 luồng, 31 GB RAM.
`.venv` tạo bằng `uv` (Python 3.11; Python hệ thống thiếu ensurepip). torch 2.15+cu132, XGBoost chạy GPU
(`device="cuda"`), LightGBM bản pip chỉ chạy CPU.

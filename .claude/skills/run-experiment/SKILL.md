---
name: run-experiment
description: Chạy một thí nghiệm của dự án IDS (đặc biệt là lần chạy dài hoặc dùng GPU) trong tmux, có log, ghi commit, rồi kiểm tra kết quả. Dùng khi cần chạy các script trong src/ để lấy kết quả chính thức.
---

# Chạy thí nghiệm

1. **Trước khi chạy**
   - Commit code trước (`git status -- src scripts` phải sạch); nếu không, meta sẽ ghi `dirty: true`
     và `results_md.py --check` sẽ báo lỗi.
   - Kiểm tra GPU rảnh: `nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv`.
     Server dùng chung trong lab: nếu có tiến trình của người khác, báo người dùng.
   - Chạy thử nhanh trên dữ liệu nhỏ (cờ `--quick` nếu script có) để bắt lỗi sớm.
2. **Chạy**
   - Ngắn (< 5 phút): chạy trực tiếp `.venv/bin/python src/X.py`.
   - Dài: `scripts/run_tmux.sh <tên> .venv/bin/python src/X.py [args]` → log ở `logs/<tên>.log`.
     Dùng Monitor/until-loop chờ dòng `=== KẾT THÚC` trong log, không chờ bằng sleep dài.
   - XGBoost GPU: `device="cuda"`. PyTorch: `.to("cuda")`. Seed luôn lấy từ `src/common.SEED`.
3. **Sau khi chạy**
   - Đọc cuối log: mã thoát phải là 0, không có traceback hay cảnh báo bất thường (NaN, hội tụ, OOM).
   - Bảng/hình phải được lưu bằng `save_table`/`save_figure` (có `.meta.json`).
   - Chạy skill `check-results`.
   - Cập nhật STATUS.md, thêm bảng mới vào RESULTS.md (khối `<!-- table: ... -->`), rồi commit kết quả.

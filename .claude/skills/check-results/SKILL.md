---
name: check-results
description: Tự kiểm tra kết quả của dự án IDS trước khi báo người dùng - RESULTS.md khớp CSV gốc, kết quả tạo từ code đã commit, chạy lại cùng seed ra cùng kết quả, không rò rỉ train/val/test. Dùng sau mỗi lần chạy thí nghiệm hoặc trước khi tổng kết.
---

# Kiểm tra kết quả

1. **RESULTS.md khớp CSV**: `.venv/bin/python scripts/results_md.py --check`.
   Lệch → chạy `--write` rồi xem lại phần nhận xét viết tay có còn đúng với số mới không.
2. **Nguồn gốc**: mọi `results/**/*.meta.json` mới phải có `dirty: false` và `commit` tồn tại trong `git log`.
3. **Tái lập** (cho script vừa chạy, nếu chạy lại mất < 10 phút):
   `sha1sum results/tables/<bảng>.csv` → chạy lại cùng lệnh, cùng seed → so SHA1.
   Khác nhau thì tìm nguyên nhân (thiếu seed, GPU không tất định, thứ tự dòng...) và **báo người dùng**,
   không im lặng chấp nhận. Riêng XGBoost GPU / PyTorch có thể lệch rất nhỏ: chấp nhận nếu sai số < 1e-6
   và ghi rõ vào RESULTS.md.
4. **Rò rỉ dữ liệu**: gọi subagent `auditor` (Agent tool, subagent_type `auditor`) với danh sách script và bảng
   vừa tạo. Không tự kiểm tra thay cho auditor ở bước này: mục đích là có người kiểm tra độc lập.
5. **Hợp lý**: số liệu trong mạng gần 0.99 là bình thường với các bộ NetFlow, nhưng 1.000 tuyệt đối,
   PR-AUC thấp hơn mốc ngẫu nhiên, hay khoảng tin cậy rộng bất thường → điều tra trước khi báo.
6. Báo người dùng bằng tiếng Việt: đã kiểm tra gì, kết quả từng mục, điểm bất thường (nếu có).

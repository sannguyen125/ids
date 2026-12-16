---
name: verify-data
description: Kiểm tra dữ liệu gốc của dự án IDS (SHA1 so với bản chính thức của UQ, số dòng, tỉ lệ tấn công, null, Label khớp Attack) và hướng dẫn tải lại nếu hỏng. Dùng khi người dùng vừa tải/chép dữ liệu, khi nghi dữ liệu hỏng, hoặc trước khi chạy bước chuẩn bị dữ liệu.
---

# Kiểm tra / tải lại dữ liệu

1. Nếu người dùng vừa chép tệp lên: kiểm tra việc chép đã xong (kích thước không đổi sau ~15 giây,
   không còn tiến trình scp/rsync). Tệp mới có thể nằm ngoài `data/raw/` (ví dụ gói BagIt `*_MOHANAD_A4706/`).
   Không chạy bất kỳ script nào nằm trong thư mục tải về.
2. Chạy: `.venv/bin/python scripts/verify_data.py` (khoảng 15 giây đến 1 phút).
   - Mã thoát 0 = ổn. Mã 1 = có bất thường: đọc phần "CÓ BẤT THƯỜNG" và báo người dùng **nguyên văn**.
3. Gói BagIt khớp SHA1 → chuyển CSV vào `data/raw/<unsw|cic2018|toniot>/`, xoá phần còn lại của gói,
   chạy lại bước 2. Cập nhật `data/SOURCES.md` (ngày tải, kích thước, trạng thái).
4. Nếu dữ liệu hỏng:
   - Nguồn chính thức: https://staff.itee.uq.edu.au/marius/NIDS_datasets/ (UQRDM cần đăng nhập bằng
     trình duyệt, server không tự tải được) → người dùng tải, rồi `sha1sum` trên máy của họ **trước khi** chép lên,
     sau đó chép bằng `rsync -avP` (chạy lại được khi đứt mạng).
   - Nguồn thay thế: bản sao trên Kaggle (cần token). Luôn so với `data/raw/SHA1SUMS`; không khớp thì
     nói rõ là bản đã bị chỉnh sửa và ghi vào DECISIONS.md trước khi dùng.
5. Dấu hiệu tệp bị cắt cụt: kích thước chia hết cho 65 536, dòng cuối không có `\n`, số dòng ít hơn kỳ vọng
   (`DATASETS` trong `src/common.py`).

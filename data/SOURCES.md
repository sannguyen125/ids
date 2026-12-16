# Nguồn dữ liệu

Nhà cung cấp chính thức: University of Queensland (UQ), trang <https://staff.itee.uq.edu.au/marius/NIDS_datasets/>.
Tệp được tải qua UQRDM (cần đăng nhập bằng trình duyệt), dạng gói BagIt, đóng gói ngày 2023-05-11, tác giả Mohanad Sarhan.
Checksum chính thức lấy từ `manifest-sha1.txt` trong từng gói, lưu ở [raw/SHA1SUMS](raw/SHA1SUMS).
Kiểm tra lại: `cd data/raw && sha1sum -c SHA1SUMS`.

| Bộ dữ liệu | Trang siêu dữ liệu (UQ eSpace) | Tệp | Kích thước (byte) | SHA1 chính thức | Ngày tải | Trạng thái |
|---|---|---|---|---|---|---|
| NF-UNSW-NB15-v2 | <https://espace.library.uq.edu.au/view/UQ:ffbb0c1> | `raw/unsw/NF-UNSW-NB15-v2.csv` | 441 867 785 | `dde9a9e38009ec60121cbb4fd884bf2c7cf5c0b0` | 2026-12-16 | ✅ khớp checksum; 2 390 275 dòng, 45 cột, 3,98% tấn công, không có null/inf |
| NF-CSE-CIC-IDS2018-v2 | <https://espace.library.uq.edu.au/view/UQ:e9636b7> | `raw/cic2018/NF-CSE-CIC-IDS2018-v2.csv` | 3 221 378 977 | `80ff7fd07e2bc31164197f07fe9d9606ee565f9a` | 2026-12-16 | ✅ khớp checksum; 18 893 708 dòng, 45 cột, 11,95% tấn công, 14 loại tấn công, không có null/inf |
| NF-ToN-IoT-v2 | <https://espace.library.uq.edu.au/view/UQ:38a2d07> | `raw/toniot/NF-ToN-IoT-v2.csv` | 2 676 491 000 | `c0e014512c9a825146c52982d3cf12d3fce1ccc9` | 2026-12-16 | ✅ khớp checksum; 16 940 496 dòng, 45 cột, 63,99% tấn công, 9 loại tấn công, không có null/inf |

Ghi chú: lần tải đầu (16/12, khoảng 22:45) hai tệp CIC-2018 và ToN-IoT bị cắt cụt (sai SHA1, ToN-IoT mất lớp `backdoor`). Hai bản này đã bị xoá và được thay bằng lần tải lại lúc 23:05, đã khớp checksum.
Kiểm tra thêm ở cả 3 bộ: cùng một dòng tiêu đề 45 cột; `Label = 1` đúng khi và chỉ khi `Attack ≠ Benign` (0 dòng mâu thuẫn).
| Mô tả đặc trưng | (có trong cả 3 gói, giống hệt nhau) | `raw/NetFlow_v2_Features.csv` | 2 115 | `6cf84d2d76c29321175d9429996d7cda2f3b15d6` | 2026-12-16 | ✅ |

Trích dẫn: M. Sarhan, S. Layeghy, M. Portmann, "Towards a Standard Feature Set for Network Intrusion Detection System Datasets", *Mobile Networks and Applications*, 27, 357–370, 2022. doi:10.1007/s11036-021-01843-0

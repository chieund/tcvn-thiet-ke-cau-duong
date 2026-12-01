# TCVN 11823:2017 Thiết kế cầu đường bộ (PDF đủ 12 Phần)

TCVN 11823:2017 là tiêu chuẩn quốc gia về thiết kế cầu đường bộ.
Tiêu chuẩn này soạn trên cơ sở AASHTO LRFD Bridge Design Specifications.

- Công bố theo Quyết định 3859/QĐ-BKHCN, ngày 29-12-2017, của Bộ Khoa học và Công nghệ.
- Bộ tiếng Việt có 12 Phần: 1, 2, 3, 4, 5, 6, 9, 10, 11, 12, 13, 14.
- Không có Phần 7 và Phần 8.
- File PDF nằm trong thư mục [`pdf/`](pdf/). Bấm link trong bảng để mở file.
- Bản text để tra tìm nằm trong thư mục [`md/`](md/). Bản này sinh tự động từ PDF.

## Danh sách 12 Phần

| Phần | Tên | Trang PDF | File |
|---|---|---|---|
| 1 | TCVN 11823-1:2017 Yêu cầu chung | 10 | [phan-01-yeu-cau-chung.pdf][p01] |
| 2 | TCVN 11823-2:2017 Tổng thể và đặc điểm vị trí cầu | 26 | [phan-02-tong-the-va-dac-diem-vi-tri-cau.pdf][p02] |
| 3 | TCVN 11823-3:2017 Tải trọng và hệ số tải trọng | 97 | [phan-03-tai-trong-va-he-so-tai-trong.pdf][p03] |
| 4 | TCVN 11823-4:2017 Phân tích và đánh giá kết cấu | 79 | [phan-04-phan-tich-va-danh-gia-ket-cau.pdf][p04] |
| 5 | TCVN 11823-5:2017 Kết cấu bê tông | 192 | [phan-05-ket-cau-be-tong.pdf][p05] |
| 6 | TCVN 11823-6:2017 Kết cấu thép | 243 | [phan-06-ket-cau-thep.pdf][p06] |
| 9 | TCVN 11823-9:2017 Mặt cầu và hệ mặt cầu | 29 | [phan-09-mat-cau-va-he-mat-cau.pdf][p09] |
| 10 | TCVN 11823-10:2017 Nền móng | 150 | [phan-10-nen-mong.pdf][p10] |
| 11 | TCVN 11823-11:2017 Mố, trụ và tường chắn | 71 | [phan-11-mo-tru-va-tuong-chan.pdf][p11] |
| 12 | TCVN 11823-12:2017 Kết cấu vùi và áo hầm | 83 | [phan-12-ket-cau-vui-va-ao-ham.pdf][p12] |
| 13 | TCVN 11823-13:2017 Lan can | 28 | [phan-13-lan-can.pdf][p13] |
| 14 | TCVN 11823-14:2017 Khe co giãn và gối cầu | 64 | [phan-14-khe-co-gian-va-goi-cau.pdf][p14] |

Trang in = trang PDF + 1. Đã kiểm tra cả 12 file.

[p01]: https://chieund.github.io/tcvn-thiet-ke-cau-duong/tcvn-11823-2017/pdf/phan-01-yeu-cau-chung.pdf
[p02]: https://chieund.github.io/tcvn-thiet-ke-cau-duong/tcvn-11823-2017/pdf/phan-02-tong-the-va-dac-diem-vi-tri-cau.pdf
[p03]: https://chieund.github.io/tcvn-thiet-ke-cau-duong/tcvn-11823-2017/pdf/phan-03-tai-trong-va-he-so-tai-trong.pdf
[p04]: https://chieund.github.io/tcvn-thiet-ke-cau-duong/tcvn-11823-2017/pdf/phan-04-phan-tich-va-danh-gia-ket-cau.pdf
[p05]: https://chieund.github.io/tcvn-thiet-ke-cau-duong/tcvn-11823-2017/pdf/phan-05-ket-cau-be-tong.pdf
[p06]: https://chieund.github.io/tcvn-thiet-ke-cau-duong/tcvn-11823-2017/pdf/phan-06-ket-cau-thep.pdf
[p09]: https://chieund.github.io/tcvn-thiet-ke-cau-duong/tcvn-11823-2017/pdf/phan-09-mat-cau-va-he-mat-cau.pdf
[p10]: https://chieund.github.io/tcvn-thiet-ke-cau-duong/tcvn-11823-2017/pdf/phan-10-nen-mong.pdf
[p11]: https://chieund.github.io/tcvn-thiet-ke-cau-duong/tcvn-11823-2017/pdf/phan-11-mo-tru-va-tuong-chan.pdf
[p12]: https://chieund.github.io/tcvn-thiet-ke-cau-duong/tcvn-11823-2017/pdf/phan-12-ket-cau-vui-va-ao-ham.pdf
[p13]: https://chieund.github.io/tcvn-thiet-ke-cau-duong/tcvn-11823-2017/pdf/phan-13-lan-can.pdf
[p14]: https://chieund.github.io/tcvn-thiet-ke-cau-duong/tcvn-11823-2017/pdf/phan-14-khe-co-gian-va-goi-cau.pdf

## Kiểm tra file sau khi tải

1. Vào thư mục `pdf/`.
2. Chạy lệnh:

```bash
sha256sum -c ../SHA256SUMS
```

Tiêu chuẩn này thuộc kho [Tiêu chuẩn cầu đường Việt Nam](../README.md).

`standards.json` ghi cùng thông tin dạng máy đọc được: tên Phần, tên file, số trang và sha256.
Script và agent dùng file này để tải và kiểm tra.

## Nguồn gốc

- File PDF giữ nguyên nội dung bản công bố. Chỉ đổi tên file cho ngắn gọn.
- Tra tình trạng hiệu lực: [VSQI — tieuchuan.vsqi.gov.vn](https://tieuchuan.vsqi.gov.vn/tieuchuan/view?sohieu=TCVN+11823-1%3A2017).

## Dùng cùng skill AI

Skill tra cứu và tính sơ bộ theo chuẩn này cho Claude Code, Codex, Gemini CLI:
[tcvn-bridge-road-skills](https://github.com/chieund/tcvn-bridge-road-skills).

## Bản quyền

- Bản quyền tiêu chuẩn thuộc cơ quan ban hành.
- Repo này lưu trữ để tham khảo. Repo không thay thế bản phát hành chính thức.
- Repo sẽ gỡ file khi chủ sở hữu bản quyền yêu cầu.

# Tiêu chuẩn cầu đường Việt Nam (PDF)

Kho lưu trữ file PDF các tiêu chuẩn thiết kế cầu đường bộ và đường ô tô của Việt Nam.
Gồm TCVN, QCVN và 22TCN.

Xem trực tuyến: https://chieund.github.io/tcvn-thiet-ke-cau-duong

## Cấu trúc

- Mỗi tiêu chuẩn có một thư mục riêng.
- Mỗi thư mục tiêu chuẩn có:
  - `pdf/`: file PDF gốc.
  - `md/`: bản text để tra tìm.
  - `standards.json`: thông tin tiêu chuẩn, dạng máy đọc được.
  - `SHA256SUMS`: checksum của từng file PDF.

## Kiểm tra file

1. Vào thư mục `pdf/` của tiêu chuẩn.
2. Chạy lệnh:

```bash
sha256sum -c ../SHA256SUMS
```

## Danh mục

| Mã | Tên | Số file | Tình trạng | Thư mục |
|---|---|---|---|---|
| TCVN 11823:2017 | Thiết kế cầu đường bộ (12 Phần) | 12 | Còn hiệu lực | [tcvn-11823-2017](tcvn-11823-2017/) |

`catalog.json` ghi cùng danh mục dạng máy đọc được. Script và agent dùng file này.

## Quy ước đặt tên

- Thư mục tiêu chuẩn: `<loại>-<số>-<năm>`. Ví dụ `tcvn-11823-2017`, `qcvn-41-2019`, `22tcn-272-05`.
- File PDF: `phan-<NN>-<tên không dấu>.pdf`. `NN` là số Phần, hai chữ số.
- Tiêu chuẩn một Phần thì bỏ `phan-NN`.
- Phiên bản mới của một tiêu chuẩn là thư mục mới. Không ghi đè bản cũ.
- File PDF giữ nguyên nội dung gốc. Chỉ đổi tên file.
- Thư mục `md/` do `tools/pdf_to_md.py` sinh ra. Không sửa tay. Muốn sửa nội dung, sửa script rồi sinh lại.

## Thêm một tiêu chuẩn

1. Tạo thư mục `<loại>-<số>-<năm>/` ở gốc repo. Chép cấu trúc từ `tcvn-11823-2017/`.
2. Đặt file PDF vào thư mục `pdf/`.
3. Tạo `README.md`, `SHA256SUMS` và `standards.json` cho tiêu chuẩn.
4. Thêm một dòng vào bảng Danh mục ở trên. Thêm một mục vào `catalog.json`.
5. Cập nhật `index.md` ở gốc repo.
6. Cài thư viện: `pip install pymupdf4llm`.
7. Sinh bản text: `python3 tools/pdf_to_md.py <loại>-<số>-<năm>`.
   Đối số là mã thư mục, không phải đường dẫn.
   Nếu PDF có lỗi font, thêm `font-fixes.json` vào thư mục tiêu chuẩn trước bước này.
8. Sinh trang web: `python3 tools/build_pages.py`.
   Lệnh này ghi đè `index.md` và các trang `.md` của từng Phần trong mọi tiêu chuẩn. Không sửa tay các file đó.

## Giới hạn

- Lỗi font trong PDF gốc được sửa bằng bảng `text_fixes` trong `font-fixes.json`.
  Mỗi cụm đã sửa được đối chiếu với trang PDF gốc.
- Công thức toán bị sai khi tách text. Ví dụ dấu căn và chỉ số.
  Đọc lại số liệu trên trang PDF gốc trước khi trích dẫn.

## Dùng cùng skill AI

Skill tra cứu và tính sơ bộ theo TCVN 11823:2017 cho Claude Code, Codex, Gemini CLI:
[tcvn-bridge-road-skills](https://github.com/chieund/tcvn-bridge-road-skills).

## Bản quyền

- Bản quyền tiêu chuẩn thuộc cơ quan ban hành.
- Repo này lưu trữ để tham khảo. Repo không thay thế bản phát hành chính thức.
- Repo sẽ gỡ file khi chủ sở hữu bản quyền yêu cầu.

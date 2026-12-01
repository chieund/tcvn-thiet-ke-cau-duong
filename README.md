# Tiêu chuẩn cầu đường Việt Nam (PDF)

Kho lưu trữ PDF các tiêu chuẩn thiết kế **cầu đường bộ** và **đường ô tô** Việt Nam:
TCVN, QCVN, 22TCN (tieu chuan cau duong viet nam, tcvn cau duong bo, tieu chuan thiet ke cau).

- Mỗi tiêu chuẩn một thư mục. Thư mục ghi danh sách file, số trang và sha256.
- Mỗi thư mục có `pdf/` (bản gốc) và `md/` (bản text để tra tìm). Xem trực tuyến tại https://chieund.github.io/tieu-chuan-cau-duong-viet-nam
- Kiểm tra file: vào `<tiêu chuẩn>/pdf/`, chạy `sha256sum -c ../SHA256SUMS`.

## Danh mục

| Mã | Tên | Số file | Tình trạng | Thư mục |
|---|---|---|---|---|
| TCVN 11823:2017 | Thiết kế cầu đường bộ (12 Phần) | 12 | Còn hiệu lực | [tcvn-11823-2017](tcvn-11823-2017/) |

`catalog.json` ghi cùng danh mục dạng máy đọc được, cho script và agent.

## Quy ước

- Tên thư mục: `<loại>-<số>-<năm>`. Ví dụ `tcvn-11823-2017`, `qcvn-41-2019`, `22tcn-272-05`.
- Tên file: `<thư mục>-phan-<số Phần 2 chữ số>-<tên không dấu>.pdf`. Ví dụ `tcvn-11823-2017-phan-05-ket-cau-be-tong.pdf`. Tiêu chuẩn một Phần thì bỏ `phan-NN`.
- Phiên bản mới của cùng một chuẩn là thư mục mới. Không ghi đè bản cũ, vì hồ sơ cũ vẫn dẫn bản cũ.
- File giữ nguyên nội dung gốc. Chỉ đổi tên.
- `md/` sinh tự động bằng `tools/pdf_to_md.py`. Không sửa tay. Sửa thì sinh lại.

## Thêm một tiêu chuẩn

1. Tạo thư mục `<loại>-<số>-<năm>/` với `README.md`, `SHA256SUMS`, `standards.json` (theo mẫu `tcvn-11823-2017/`). Đặt PDF vào `<loại>-<số>-<năm>/pdf/`.
2. Thêm một dòng vào bảng Danh mục ở trên và vào `catalog.json`.
3. Sinh bản md: `pip install pymupdf4llm`, rồi `python3 tools/pdf_to_md.py <loại>-<số>-<năm>`.

## Dùng cùng skill AI

Skill tra cứu và tính sơ bộ theo TCVN 11823:2017 cho Claude Code, Codex, Gemini CLI:
[tcvn-bridge-road-skills](https://github.com/chieund/tcvn-bridge-road-skills).

## Bản quyền

Bản quyền tiêu chuẩn thuộc cơ quan ban hành.
Repo này lưu trữ để tham khảo, không thay bản phát hành chính thức.
Repo sẽ gỡ file khi có yêu cầu từ chủ sở hữu bản quyền.

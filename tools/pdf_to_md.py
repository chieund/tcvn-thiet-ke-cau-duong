#!/usr/bin/env python3
"""Chuyển PDF của mỗi tiêu chuẩn thành md để TRA TÌM (grep). Không làm nguồn số liệu.

Đầu vào: <tiêu chuẩn>/pdf/*.pdf (tải bằng tools/fetch_pdf.py).
Đầu ra:  <tiêu chuẩn>/md/<tên file PDF>.md. Dùng pymupdf4llm: tiêu đề, đoạn văn, danh sách,
         bảng ra dạng markdown. Tiêu đề Điều chuẩn hóa theo số Điều (4 → ##, 4.2 → ###,
         4.2.6 → ####). Đầu mỗi trang có dấu `〔Trang in N · PDF M〕` để grep.

Giới hạn đã biết: công thức bị vỡ khi trích text (ví dụ 0,63√f'c thành "0,63 ' cf").
Số liệu và công thức phải đọc lại trên trang PDF gốc trước khi trích dẫn.

Cần:  pip install pymupdf4llm
Run:  python3 tools/pdf_to_md.py                  # mọi tiêu chuẩn trong catalog.json
      python3 tools/pdf_to_md.py tcvn-11823-2017  # một tiêu chuẩn
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

try:
    import pymupdf
    import pymupdf4llm
except ImportError:
    sys.exit("Thiếu pymupdf4llm. Cài bằng: pip install pymupdf4llm")

REPO = pathlib.Path(__file__).resolve().parent.parent
CATALOG = json.loads((REPO / "catalog.json").read_text(encoding="utf-8"))

HEADER = """\
# {code} Phần {part}: {title} — bản text để tra tìm

> SINH TỰ ĐỘNG bởi `tools/pdf_to_md.py`. Không sửa tay. Sửa thì sinh lại.
> Chỉ dùng để TÌM vị trí (Điều, Bảng, từ khóa). KHÔNG dùng làm nguồn số liệu:
> công thức bị vỡ khi trích text (dấu căn, chỉ số, phân số).
> Trước khi trích dẫn số liệu: mở đúng trang trong PDF gốc để đọc lại.
>
> PDF gốc: `{pdf}` ({pages} trang) — {url}
> Quy đổi: trang in = trang PDF + {offset}. Dấu `〔Trang in N · PDF M〕` đánh dấu đầu mỗi trang.
"""


HEADING = re.compile(r"^#{1,6}\s+(.*)$")
CLAUSE = re.compile(r"^(\d+(?:\.\d+)*)\.?\s")


def normalize_headings(md: str) -> str:
    """Cấp tiêu đề theo số Điều; tiêu đề không có số Điều thành ##."""
    out = []
    for line in md.splitlines():
        m = HEADING.match(line)
        if m:
            text = m.group(1).replace("**", "").strip()
            c = CLAUSE.match(text)
            level = min(6, 1 + c.group(1).count(".") + 1) if c else 2
            line = "#" * level + " " + text
        out.append(line.rstrip())
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()


def printed_page_ok(text: str, printed: int) -> bool:
    """Số trang in thường nằm trong vài dòng đầu hoặc cuối của trang."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    return str(printed) in lines[:4] + lines[-3:]


def convert(std_id: str) -> int:
    man = json.loads((REPO / std_id / "standards.json").read_text(encoding="utf-8"))
    offset = man.get("page_offset", 1)
    src, out = REPO / std_id / "pdf", REPO / std_id / "md"
    missing = [p["file"] for p in man["parts"] if not (src / p["file"]).is_file()]
    if missing:
        print(f"{std_id}: thiếu PDF. Chạy trước: python3 tools/fetch_pdf.py {std_id}",
              file=sys.stderr)
        return 1
    out.mkdir(exist_ok=True)
    for p in man["parts"]:
        pdf = src / p["file"]
        doc = pymupdf.open(pdf)
        chunks = [HEADER.format(code=man["standard"], part=p["part"], title=p["title"],
                                pdf=p["file"], pages=len(doc), offset=offset,
                                url=man["release_base_url"] + p["file"])]
        mismatch = [i + 1 for i, pg in enumerate(doc)
                    if not printed_page_ok(pg.get_text(), i + 1 + offset)]
        pages = pymupdf4llm.to_markdown(doc, page_chunks=True, show_progress=False)
        for i, chunk in enumerate(pages):
            printed = i + 1 + offset
            chunks.append(f"\n---\n\n〔Trang in {printed} · PDF {i + 1}〕\n\n"
                          f"{normalize_headings(chunk['text'])}\n")
        dst = out / (pdf.stem + ".md")
        dst.write_text("".join(chunks), encoding="utf-8")
        note = (f"  (không thấy số trang in ở PDF {mismatch[:6]}{'…' if len(mismatch) > 6 else ''})"
                if mismatch else "")
        print(f"{dst.relative_to(REPO)}  {len(doc)} trang{note}")
    return 0


def main() -> int:
    ids = sys.argv[1:] or [s["id"] for s in CATALOG["standards"]]
    return max(convert(i) for i in ids)


if __name__ == "__main__":
    sys.exit(main())

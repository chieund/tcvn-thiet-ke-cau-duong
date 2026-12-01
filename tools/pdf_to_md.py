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


def std_dir(std_id: str) -> pathlib.Path:
    """Thư mục của một tiêu chuẩn, theo trường folder trong catalog.json."""
    return REPO / next(s["folder"] for s in CATALOG["standards"] if s["id"] == std_id)

HEADER = """\
# {heading} — bản text để tra tìm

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
            text = m.group(1).replace("**", "").strip().strip("_").strip()
            c = CLAUSE.match(text)
            level = min(6, 1 + c.group(1).count(".") + 1) if c else 2
            line = "#" * level + " " + text
        out.append(line.rstrip())
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()


BAD = re.compile(r"[\x00-\x08\x0b-\x1f�]")
TOKEN = re.compile(r"[^\s*_|`<>]*�[^\s*_|`<>]*")


def page_fix_pairs(page, fixes: dict) -> list[tuple[str, str]]:
    """Các cặp (từ lỗi, từ đúng) theo thứ tự xuất hiện trên trang.

    Từ lỗi viết với U+FFFD thay cho mỗi ký tự hỏng, giống cách pymupdf4llm xuất ra.
    """
    if not fixes:
        return []
    by_name: dict[str, list[str]] = {}
    for x in page.get_fonts(full=True):
        by_name.setdefault(x[3].split("+")[-1], []).append(str(x[0]))
    pairs = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            raw, good = [], []
            for s in l["spans"]:
                t = s["text"]
                if not BAD.search(t):
                    raw.append(t); good.append(t)
                    continue
                codes = {hex(ord(c)) for c in BAD.findall(t)}
                table = next((fixes[x] for x in by_name.get(s["font"], [])
                              if x in fixes and codes <= fixes[x].keys()), None)
                if table is None:  # thiếu mã: lấy bảng phủ nhiều nhất
                    cands = [fixes[x] for x in by_name.get(s["font"], []) if x in fixes]
                    table = max(cands, key=lambda m: len(codes & m.keys()), default={})
                raw.append(BAD.sub("�", t))
                good.append("".join(table.get(hex(ord(c)), "�") if BAD.match(c) else c
                                    for c in t))
            r, g = "".join(raw), "".join(good)
            for m in TOKEN.finditer(r):
                pairs.append((m.group(0), g[m.start():m.end()]))
    return pairs


def apply_fixes(md: str, pairs: list[tuple[str, str]], fallback: dict[str, str]) -> str:
    queue = list(pairs)

    def repl(m: re.Match) -> str:
        t = m.group(0)
        for i, (bad, good) in enumerate(queue):
            if bad == t:
                del queue[i]
                return good
        return fallback.get(t, t)

    return TOKEN.sub(repl, md)


def printed_page_ok(text: str, printed: int) -> bool:
    """Số trang in thường nằm trong vài dòng đầu hoặc cuối của trang."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    return str(printed) in lines[:4] + lines[-3:]


CLAUSE_LINE = re.compile(r"^(\d+(?:\.\d+)+)\.?\s+(\S.{1,})$")


def plain_page(page) -> str:
    """Text thuần của trang (không sửa lỗi dấu). Dòng bắt đầu bằng số Điều thì thành tiêu đề."""
    out = []
    for line in page.get_text().splitlines():
        s = line.strip()
        m = CLAUSE_LINE.match(s)
        if m and "...." not in s and "…" not in s:
            level = min(6, 2 + m.group(1).count("."))
            s = "#" * level + " " + s
        out.append(s)
    return "\n".join(out)


def convert(std_id: str) -> int:
    man = json.loads((std_dir(std_id) / "standards.json").read_text(encoding="utf-8"))
    offset = man.get("page_offset", 1)
    src, out = std_dir(std_id) / "pdf", std_dir(std_id) / "md"
    missing = [p["file"] for p in man["parts"] if not (src / p["file"]).is_file()]
    if missing:
        print(f"{std_id}: thiếu PDF. Chạy trước: python3 tools/fetch_pdf.py {std_id}",
              file=sys.stderr)
        return 1
    out.mkdir(exist_ok=True)
    fx = std_dir(std_id) / "font-fixes.json"
    fdata = json.loads(fx.read_text(encoding="utf-8")) if fx.is_file() else {}
    fixes = fdata.get("files", {})
    text_fixes = fdata.get("text_fixes", {})
    for p in man["parts"]:
        pdf = src / p["file"]
        doc = pymupdf.open(pdf)
        heading = (f"{man['standard']} Phần {p['part']}: {p['title']}" if p.get("part")
                   else f"{man['standard']}: {p['title']}")
        chunks = [HEADER.format(heading=heading, code=man["standard"], title=p["title"],
                                pdf=p["file"], pages=len(doc), offset=offset,
                                url=man["base_url"] + p["file"])]
        mismatch = [i + 1 for i, pg in enumerate(doc)
                    if not printed_page_ok(pg.get_text(), i + 1 + offset)]
        file_fixes = fixes.get(p["file"], {})
        page_pairs = [page_fix_pairs(pg, file_fixes) for pg in doc]
        seen: dict[str, set[str]] = {}
        for bad, good in (x for pp in page_pairs for x in pp):
            seen.setdefault(bad, set()).add(good)
        fallback = {b: next(iter(g)) for b, g in seen.items() if len(g) == 1}
        if man.get("extractor") == "plain":
            pages = [{"text": plain_page(pg)} for pg in doc]
        else:
            pages = pymupdf4llm.to_markdown(doc, page_chunks=True, show_progress=False)
        left = 0
        for i, chunk in enumerate(pages):
            printed = i + 1 + offset
            text = apply_fixes(BAD.sub("�", chunk["text"]), page_pairs[i], fallback)
            left += text.count("�")
            chunks.append(f"\n---\n\n〔Trang in {printed} · PDF {i + 1}〕\n\n"
                          f"{normalize_headings(text)}\n")
        body = "".join(chunks)
        for bad, good in text_fixes.get(p["file"], []):
            n = body.count(bad)
            if n == 0:
                print(f"  cảnh báo: không thấy {bad!r} trong {p['file']}", file=sys.stderr)
            body = body.replace(bad, good)
        dst = out / (pdf.stem + ".md")
        dst.write_text(body, encoding="utf-8")
        note = (f"  (không thấy số trang in ở PDF {mismatch[:6]}{'…' if len(mismatch) > 6 else ''})"
                if mismatch else "")
        note += f"  [còn {left} ký tự lỗi font]" if left else ""
        print(f"{dst.relative_to(REPO)}  {len(doc)} trang{note}")
    return 0


def main() -> int:
    ids = sys.argv[1:] or [s["id"] for s in CATALOG["standards"]]
    return max(convert(i) for i in ids)


if __name__ == "__main__":
    sys.exit(main())

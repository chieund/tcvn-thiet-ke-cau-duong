#!/usr/bin/env python3
"""Sinh trang web (Jekyll, GitHub Pages) cho SEO từ md/ của mỗi tiêu chuẩn.

Đầu ra, mỗi tiêu chuẩn trong catalog.json:
  <id>/index.md                 trang tiêu chuẩn: bảng các Phần
  <id>/<tên file PDF>.md        trang từng Phần: mô tả + mục lục Điều, mỗi Điều mở PDF đúng trang
Trang chủ index.md do tay viết, không sinh.

Chỉ dùng thư viện chuẩn. Chạy sau tools/pdf_to_md.py.
Run:  python3 tools/build_pages.py
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
CATALOG = json.loads((REPO / "catalog.json").read_text(encoding="utf-8"))

PAGE = re.compile(r"^〔Trang in (\d+) · PDF (\d+)〕$")
HEAD = re.compile(r"^#{2,6}\s+(\d+(?:\.\d+)+)\.?\s+(.+?)\s*$")
MAX_DEPTH = 4  # 6.1.2.3 là sâu nhất được liệt kê


def outline(md_path: pathlib.Path) -> list[tuple[str, str, int, int]]:
    """(số Điều, tên, trang in, trang PDF), lấy lần xuất hiện đầu tiên ngoài mục lục."""
    seen, out = set(), []
    printed = pdfp = 0
    for line in md_path.read_text(encoding="utf-8").splitlines():
        m = PAGE.match(line)
        if m:
            printed, pdfp = int(m.group(1)), int(m.group(2))
            continue
        h = HEAD.match(line)
        if not h or "...." in line or "…" in line:
            continue
        num, title = h.group(1), h.group(2).replace("�", "").strip(" .*_")
        if num in seen or num.count(".") + 1 > MAX_DEPTH or len(title) < 2:
            continue
        seen.add(num)
        out.append((num, title, printed, pdfp))
    return out


def yaml_str(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


def part_page(man: dict, p: dict, items: list) -> str:
    code = (f"TCVN 11823-{p['part']}:2017" if man["id"] == "tcvn-11823-2017" and p.get("part")
            else man["standard"])
    single = not p.get("part")
    title = (f"{man['standard']} {man['title']} (PDF)" if single
             else f"{code} {p['title']} — {man['title']} (PDF)")
    top = list(dict.fromkeys(t.capitalize() for n, t, *_ in items if n.count(".") == 1))[:6]
    lead = (f"{man['standard']} {man['title']}. " if single
            else f"{code} {p['title']}, bộ {man['standard']} {man['title']}. ")
    desc = (lead +
            f"PDF {p['pages']} trang, mục lục các Điều kèm số trang"
            + (f": {', '.join(top)}." if top else "."))
    pdf = man["base_url"] + p["file"]
    md = man["md_base_url"] + pathlib.Path(p["file"]).stem + ".md"
    lines = [
        "---",
        f"title: {yaml_str(title)}",
        f"description: {yaml_str(desc[:300])}",
        "---",
        "",
        f"# {code} {p['title']}",
        "",
        (f"Tiêu chuẩn **{man['standard']} {man['title']}**. " if single else f"Thuộc bộ **{man['standard']} {man['title']}**. ") + f"Bản PDF {p['pages']} trang. "
        f"Trang in = trang PDF + {man.get('page_offset', 1)}.",
        "",
        f"- [Mở PDF]({pdf})",
        f"- [Bản text để tra tìm (md)]({md})",
        f"- [Các Phần khác của {man['standard']}](./)",
        "",
        "## Mục lục các Điều",
        "",
        "Bấm vào tên Điều để mở PDF đúng trang.",
        "",
        "{% raw %}",
    ]
    for num, t, printed, pdfp in items:
        indent = "  " * min(num.count(".") - 1, 3)
        lines.append(f"{indent}- [{num} {t}]({pdf}#page={pdfp}) — tr. {printed}")
    lines += ["{% endraw %}", ""]
    return "\n".join(lines)


def standard_index(man: dict) -> str:
    rows = []
    for p in man["parts"]:
        page = pathlib.Path(p["file"]).stem + ".html"
        part_label = p["part"] if p.get("part") else "—"
        rows.append(f"| {part_label} | [{p['title']}]({page}) | {p['pages']} | "
                    f"[PDF]({man['base_url'] + p['file']}) |")
    if all(not p.get("part") for p in man["parts"]):
        desc = (f"{man['standard']} {man['title']}: bản PDF một file, "
                "mục lục từng Điều kèm số trang, bản text để tra tìm.")
    else:
        desc = (f"{man['standard']} {man['title']}: bản PDF đủ {len(man['parts'])} Phần, "
                "mục lục từng Điều kèm số trang, bản text để tra tìm.")
    return "\n".join([
        "---",
        f"title: {yaml_str(man['standard'] + ' ' + man['title'] + ' (PDF đủ ' + str(len(man['parts'])) + ' Phần)')}",
        f"description: {yaml_str(desc)}",
        "---",
        "",
        f"# {man['standard']} {man['title']}",
        "",
        desc,
        "",
        "| Phần | Tên | Trang | Tải |",
        "|---|---|---|---|",
        *rows,
        "",
        f"Trang in = trang PDF + {man.get('page_offset', 1)}. "
        "Kiểm tra file: vào `pdf/`, chạy `sha256sum -c ../SHA256SUMS`.",
        "",
        "[← Danh mục tiêu chuẩn](../)",
        "",
    ])


def main() -> int:
    for s in CATALOG["standards"]:
        d = REPO / s["folder"]
        man = json.loads((d / "standards.json").read_text(encoding="utf-8"))
        (d / "index.md").write_text(standard_index(man), encoding="utf-8")
        for p in man["parts"]:
            src = d / "md" / (pathlib.Path(p["file"]).stem + ".md")
            if not src.is_file():
                print(f"Thiếu {src.relative_to(REPO)}. Chạy tools/pdf_to_md.py trước.", file=sys.stderr)
                return 1
            items = outline(src)
            (d / (pathlib.Path(p["file"]).stem + ".md")).write_text(
                part_page(man, p, items), encoding="utf-8")
            print(f"{s['id']}/{pathlib.Path(p['file']).stem}.md  {len(items)} Điều")
    return 0


if __name__ == "__main__":
    sys.exit(main())

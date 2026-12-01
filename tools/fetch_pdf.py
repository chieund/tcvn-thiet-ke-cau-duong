#!/usr/bin/env python3
"""Tải PDF từ GitHub Pages về <tiêu chuẩn>/pdf/ và kiểm tra sha256 (dùng khi không clone repo).

Chỉ dùng thư viện chuẩn. File đã có và đúng sha256 thì bỏ qua.
Lệch sha256: báo lỗi, giữ file tải về với đuôi .mismatch.pdf, không ghi đè.

Run:  python3 tools/fetch_pdf.py                  # mọi tiêu chuẩn trong catalog.json
      python3 tools/fetch_pdf.py tcvn-11823-2017  # một tiêu chuẩn
      python3 tools/fetch_pdf.py --check          # chỉ kiểm tra, không tải
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys
import urllib.request

REPO = pathlib.Path(__file__).resolve().parent.parent
CATALOG = json.loads((REPO / "catalog.json").read_text(encoding="utf-8"))


def std_dir(std_id: str) -> pathlib.Path:
    """Thư mục của một tiêu chuẩn, theo trường folder trong catalog.json."""
    return REPO / next(s["folder"] for s in CATALOG["standards"] if s["id"] == std_id)


def sha256(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch_standard(std_id: str, check_only: bool) -> tuple[int, int]:
    man = json.loads((std_dir(std_id) / "standards.json").read_text(encoding="utf-8"))
    out = std_dir(std_id) / "pdf"
    out.mkdir(exist_ok=True)
    ok = 0
    for p in man["parts"]:
        dst = out / p["file"]
        if dst.is_file() and sha256(dst) == p["sha256"]:
            print(f"OK      {p['file']}")
            ok += 1
            continue
        if check_only:
            print(f"{'THIẾU' if not dst.is_file() else 'LỆCH '}   {p['file']}")
            continue
        tmp = dst.with_suffix(".part")
        try:
            req = urllib.request.Request(man["base_url"] + p["file"],
                                         headers={"User-Agent": "fetch-pdf/1.0"})
            with urllib.request.urlopen(req, timeout=120) as r, tmp.open("wb") as f:
                while chunk := r.read(1 << 20):
                    f.write(chunk)
        except OSError as e:
            print(f"LỖI TẢI {p['file']}  ({e})", file=sys.stderr)
            tmp.unlink(missing_ok=True)
            continue
        if sha256(tmp) != p["sha256"]:
            mism = dst.with_suffix(".mismatch.pdf")
            tmp.replace(mism)
            print(f"LỆCH    {p['file']}  file nguồn đã đổi. Lưu tại {mism.name}.",
                  file=sys.stderr)
            continue
        tmp.replace(dst)
        print(f"TẢI     {p['file']}")
        ok += 1
    return ok, len(man["parts"])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("ids", nargs="*", help="mã thư mục tiêu chuẩn, bỏ trống = tất cả")
    ap.add_argument("--check", action="store_true", help="chỉ kiểm tra, không tải")
    args = ap.parse_args()
    ids = args.ids or [s["id"] for s in CATALOG["standards"]]
    bad = 0
    for i in ids:
        print(f"== {i}")
        ok, n = fetch_standard(i, args.check)
        print(f"{ok}/{n} file đúng sha256.\n")
        bad += n - ok
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

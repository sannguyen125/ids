"""Sinh / kiểm tra các bảng trong RESULTS.md từ CSV gốc.

Trong RESULTS.md, mỗi bảng nằm giữa hai dấu mốc:
    <!-- table: results/tables/X.csv cols=a,b,c pct=b dec=3 -->
    ... (phần này do script sinh, không sửa tay) ...
    <!-- /table -->
  cols = các cột cần hiện (mặc định: tất cả); pct = cột hiển thị dạng %;
  dec  = số chữ số thập phân cho số thực (mặc định 4).

Chạy:
  .venv/bin/python scripts/results_md.py --write   # cập nhật bảng trong RESULTS.md
  .venv/bin/python scripts/results_md.py --check   # mã thoát 1 nếu RESULTS.md lệch CSV
"""
import argparse
import json
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MD = ROOT / "RESULTS.md"
# Dấu mốc phải đứng đầu dòng (để không bắt nhầm chữ trong phần hướng dẫn)
BLOCK = re.compile(r"(^<!-- table: (?P<spec>.+?) -->\n)(?P<body>.*?)(^<!-- /table -->)", re.S | re.M)


def fmt(v, is_pct: bool, dec: int) -> str:
    if pd.isna(v):
        return "—"
    if is_pct:
        return f"{v * 100:.2f}%"
    if isinstance(v, (bool,)) or str(v) in ("True", "False"):
        return "✓" if str(v) == "True" else "✗"
    if isinstance(v, int) or (isinstance(v, float) and v.is_integer() and abs(v) >= 1000):
        return f"{int(v):,}".replace(",", " ")
    if isinstance(v, float):
        return f"{v:.{dec}f}"
    return str(v)


def render(spec: str) -> str:
    parts = spec.split()
    csv = ROOT / parts[0]
    opts = dict(p.split("=", 1) for p in parts[1:])
    df = pd.read_csv(csv)
    cols = opts.get("cols", ",".join(df.columns)).split(",")
    pct = set(opts.get("pct", "").split(",")) - {""}
    dec = int(opts.get("dec", 4))
    meta_path = csv.with_suffix(csv.suffix + ".meta.json")
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    commit = meta.get("commit", "?") + (" (dirty!)" if meta.get("dirty") else "")
    lines = [f"*Nguồn: [`{parts[0]}`]({parts[0]}) · script `{meta.get('script', '?')}` · commit `{commit}`*", "",
             "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df[cols].iterrows():
        lines.append("| " + " | ".join(fmt(r[c], c in pct, dec) for c in cols) + " |")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    a = ap.parse_args()

    text = MD.read_text()
    bad, n = [], 0

    def repl(m):
        nonlocal n
        n += 1
        new = render(m.group("spec"))
        if new != m.group("body"):
            bad.append(m.group("spec").split()[0])
        return m.group(1) + new + m.group(4)

    new_text = BLOCK.sub(repl, text)
    if a.write:
        MD.write_text(new_text)
        print(f"Đã cập nhật {n} bảng trong RESULTS.md")
        return 0
    if bad:
        print("RESULTS.md LỆCH so với CSV gốc ở các bảng:", *bad, sep="\n  - ")
        return 1
    dirty = [m.group("spec").split()[0] for m in BLOCK.finditer(text) if "(dirty!)" in m.group("body")]
    if dirty:
        print("Cảnh báo: các bảng tạo từ code chưa commit:", *dirty, sep="\n  - ")
        return 1
    print(f"OK: {n} bảng trong RESULTS.md khớp CSV gốc")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Convert the sample Markdown documents to .docx for upload to SharePoint.

Why: Copilot Studio SharePoint knowledge works best with Office formats/PDF.
Usage:  python tools/md_to_docx.py [--out build/docx]
Requires: pip install python-docx
"""
import argparse
import re
from pathlib import Path

from docx import Document

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "sharepoint" / "sample-documents"


def add_table(doc, rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    cells = [r for r in cells if not all(re.fullmatch(r":?-{3,}:?", c) for c in r)]
    table = doc.add_table(rows=len(cells), cols=len(cells[0]))
    table.style = "Table Grid"
    for i, row in enumerate(cells):
        for j, text in enumerate(row):
            table.cell(i, j).text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)


def convert(md_path: Path, out_path: Path) -> None:
    doc = Document()
    lines = md_path.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("|"):
            block = []
            while i < len(lines) and lines[i].startswith("|"):
                block.append(lines[i]); i += 1
            add_table(doc, block)
            continue
        if line.startswith("# "):
            doc.add_heading(line[2:], level=0)
        elif line.startswith("## "):
            doc.add_heading(line[3:], level=1)
        elif line.startswith("> "):
            p = doc.add_paragraph(); r = p.add_run(re.sub(r"\*\*(.+?)\*\*", r"\1", line[2:])); r.italic = True
        elif re.match(r"^\d+\. ", line):
            doc.add_paragraph(re.sub(r"\*\*(.+?)\*\*", r"\1", re.sub(r"^\d+\. ", "", line)), style="List Number")
        elif line.startswith("- "):
            doc.add_paragraph(re.sub(r"\*\*(.+?)\*\*", r"\1", line[2:]), style="List Bullet")
        elif line.strip():
            doc.add_paragraph(re.sub(r"`|\*\*", "", line))
        i += 1
    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(out_path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "build" / "docx"))
    args = ap.parse_args()
    out = Path(args.out)
    count = 0
    for sub in ("general", "restricted"):
        for md in sorted((SRC / sub).glob("*.md")):
            convert(md, out / sub / (md.stem + ".docx")); count += 1
    print(f"Converted {count} documents to {out}")


if __name__ == "__main__":
    main()

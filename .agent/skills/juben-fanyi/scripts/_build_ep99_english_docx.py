# -*- coding: utf-8 -*-
"""Build Episode 99 English docx from translated lines file (same paragraph count as source)."""
import pathlib
import zipfile
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

from _paths import REPO_ROOT

ROOT = REPO_ROOT
PROJECT = ROOT / "\u9879\u76ee" / "\u5bb6\u548c\u4e07\u4e8b\u5174"
SRC = PROJECT / "_episode99_source.txt"
EN = PROJECT / "_episode99_english.txt"
OUT_DIR = PROJECT / "\u5df2\u7ffb\u8bd1"
OUT_DOCX = OUT_DIR / "\u5bb6\u548c\u4e07\u4e8b\u5174\u7b2c\u4e5d\u4e5d\u96c6-English.docx"
TEMPLATE = ROOT / "\u9879\u76ee" / "\u5bb6\u548c\u4e07\u4e8b\u5174" / "\u5f85\u7ffb\u8bd1\u5267\u672c" / "\u5bb6\u548c\u4e07\u4e8b\u5174\u7b2c\u4e5d\u4e5d\u96c6.docx"

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"


def read_lines(path: pathlib.Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines()


def build_document_xml(lines: list[str]) -> bytes:
    parts = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        f'<w:document xmlns:w="{W_NS}">',
        "<w:body>",
    ]
    for line in lines:
        text = escape(line) if line else ""
        parts.append("<w:p><w:r><w:t xml:space=\"preserve\">" + text + "</w:t></w:r></w:p>")
    parts.append("</w:body></w:document>")
    return "".join(parts).encode("utf-8")


def patch_docx(template: pathlib.Path, lines: list[str], out_path: pathlib.Path) -> None:
    doc_xml = build_document_xml(lines)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(template, "r") as zin:
        with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                if item.filename == "word/document.xml":
                    data = doc_xml
                zout.writestr(item, data)


def main() -> None:
    src_lines = read_lines(SRC)
    en_lines = read_lines(EN)
    if len(src_lines) != len(en_lines):
        raise SystemExit(f"Line count mismatch: source={len(src_lines)} english={len(en_lines)}")
    pending = TEMPLATE.parent
    docx_files = sorted(pending.glob("*.docx"))
    if not docx_files:
        raise SystemExit(f"No template docx in {pending}")
    patch_docx(docx_files[0], en_lines, OUT_DOCX)
    print(f"WROTE {OUT_DOCX} ({len(en_lines)} paragraphs)")


if __name__ == "__main__":
    main()

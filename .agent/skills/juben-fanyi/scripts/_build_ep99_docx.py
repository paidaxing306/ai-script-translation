# -*- coding: utf-8 -*-
"""Build Episode 99 English docx from line-aligned translation file."""
from __future__ import annotations

import pathlib
import zipfile
import xml.etree.ElementTree as ET

from _paths import REPO_ROOT

ROOT = REPO_ROOT
PROJECT = ROOT / "\u9879\u76ee" / "\u5bb6\u548c\u4e07\u4e8b\u5174"
SRC_TXT = PROJECT / "_episode99_source.txt"
EN_TXT = PROJECT / "_episode99_English.txt"
OUT_DIR = PROJECT / "\u5df2\u7ffb\u8bd1"
OUT_DOCX = OUT_DIR / "\u5bb6\u548c\u4e07\u4e8b\u5174\u7b2c\u4e5d\u4e5d\u96c6-English.docx"

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W = f"{{{W_NS}}}"


def make_document_xml(lines: list[str]) -> bytes:
    root = ET.Element(f"{W}document")
    body = ET.SubElement(root, f"{W}body")
    for line in lines:
        p = ET.SubElement(body, f"{W}p")
        r = ET.SubElement(p, f"{W}r")
        t = ET.SubElement(r, f"{W}t")
        if line.startswith(" ") or line.endswith(" "):
            t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        t.text = line
    sect = ET.SubElement(body, f"{W}sectPr")
    ET.SubElement(sect, f"{W}pgSz", attrib={f"{W}w": "11906", f"{W}h": "16838"})
    ET.SubElement(sect, f"{W}pgMar", attrib={
        f"{W}top": "1440", f"{W}right": "1800", f"{W}bottom": "1440",
        f"{W}left": "1800", f"{W}header": "851", f"{W}footer": "992",
        f"{W}gutter": "0",
    })
    xml = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    return xml


def build_docx(lines: list[str], template_docx: pathlib.Path, out_docx: pathlib.Path) -> None:
    with zipfile.ZipFile(template_docx, "r") as zin:
        files = {name: zin.read(name) for name in zin.namelist()}
    files["word/document.xml"] = make_document_xml(lines)
    out_docx.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_docx, "w", zipfile.ZIP_DEFLATED) as zout:
        for name, data in files.items():
            zout.writestr(name, data)


def main() -> None:
    src_lines = SRC_TXT.read_text(encoding="utf-8").splitlines()
    en_lines = EN_TXT.read_text(encoding="utf-8").splitlines()
    if len(src_lines) != len(en_lines):
        raise SystemExit(
            f"Line count mismatch: source={len(src_lines)} english={len(en_lines)}"
        )
    template = next((PROJECT / "\u5f85\u7ffb\u8bd1\u5267\u672c").glob("*.docx"))
    build_docx(en_lines, template, OUT_DOCX)
    print(f"Wrote {OUT_DOCX} ({len(en_lines)} paragraphs)")


if __name__ == "__main__":
    main()

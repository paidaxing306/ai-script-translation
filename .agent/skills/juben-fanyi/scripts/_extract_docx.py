# -*- coding: utf-8 -*-
import pathlib
import zipfile
import xml.etree.ElementTree as ET

from _paths import REPO_ROOT

ROOT = REPO_ROOT
W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def extract_docx_text(docx_path: pathlib.Path) -> list[str]:
    with zipfile.ZipFile(docx_path) as zf:
        xml = zf.read("word/document.xml")
    root = ET.fromstring(xml)
    paras: list[str] = []
    for p in root.iter(f"{W_NS}p"):
        texts: list[str] = []
        for t in p.iter(f"{W_NS}t"):
            if t.text:
                texts.append(t.text)
            if t.tail:
                texts.append(t.tail)
        paras.append("".join(texts))
    return paras


def main() -> None:
    project = ROOT / "\u9879\u76ee" / "\u5bb6\u548c\u4e07\u4e8b\u5174"
    pending = project / "\u5f85\u7ffb\u8bd1\u5267\u672c"
    docx_files = sorted(pending.glob("*.docx"))
    if not docx_files:
        raise SystemExit(f"No docx in {pending}")
    docx = docx_files[0]
    paras = extract_docx_text(docx)
    out = project / "_episode99_source.txt"
    out.write_text("\n".join(paras), encoding="utf-8")
    print(f"WROTE {out} ({len(paras)} paragraphs) from {docx.name}")


if __name__ == "__main__":
    main()

import logging
from collections import Counter
from pathlib import Path

import pymupdf
from docx import Document

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
log = logging.getLogger("extract")


def extract_pdf(path):
    with pymupdf.open(path) as doc:
        if doc.needs_pass:
            log.warning("%s: password protected, skipped", path.name)
            return []
        pages = [{"page": i, "text": p.get_text().strip()}
                 for i, p in enumerate(doc, start=1)]
    pages = [p for p in pages if p["text"]]
    if not pages:
        log.warning("%s: no text (scanned PDF?), skipped", path.name)
    return pages


def extract_docx(path):
    doc = Document(path)
    sections, current = [], []
    for para in doc.paragraphs:
        if para.style.name.startswith("Heading") and current:
            sections.append("\n".join(current))
            current = []
        if para.text.strip():
            current.append(para.text.strip())
    for table in doc.tables:
        for row in table.rows:
            current.append(" | ".join(c.text.strip() for c in row.cells))
    if current:
        sections.append("\n".join(current))
    if not sections:
        log.warning("%s: no text, skipped", path.name)
    return [{"page": i, "text": t} for i, t in enumerate(sections, start=1)]


def extract_txt(path):
    try:
        text = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        log.warning("%s: not UTF-8, using cp1252", path.name)
        text = path.read_text(encoding="cp1252", errors="replace")
    text = text.strip()
    if not text:
        log.warning("%s: no text, skipped", path.name)
        return []
    return [{"page": 1, "text": text}]


EXTRACTORS = {".pdf": extract_pdf, ".docx": extract_docx, ".txt": extract_txt}


def extract_text(path):
    path = Path(path)
    extractor = EXTRACTORS.get(path.suffix.lower())
    if extractor is None:
        log.warning("%s: unsupported type, skipped", path.name)
        return []
    if path.stat().st_size == 0:
        log.warning("%s: empty file, skipped", path.name)
        return []
    try:
        return extractor(path)
    except Exception as e:
        log.warning("%s: could not read (%s), skipped", path.name, e)
        return []


def main():
    types, total_pages, skipped = Counter(), 0, 0
    files = sorted(f for f in Path("data").iterdir()
                   if f.is_file() and not f.name.startswith("~$"))

    for f in files:
        pages = extract_text(f)
        kind = f.suffix.lstrip(".").upper()
        chars = sum(len(p["text"]) for p in pages)
        print(f"{f.name[:35]:35} {kind:5} {len(pages):4} pages {chars:8} chars")
        types[kind] += 1
        total_pages += len(pages)
        skipped += not pages

    by_type = ", ".join(f"{n} {t}" for t, n in types.items())
    print(f"\n{len(files)} files | {by_type} | {total_pages} pages | {skipped} skipped")


if __name__ == "__main__":
    main()

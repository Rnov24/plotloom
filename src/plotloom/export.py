"""Export pipeline (FR-058): reading copies and webnovel chapter packs.

Stdlib only. EPUB/DOCX are zip+XML; PDF is a minimal valid text PDF.
These are clean reading copies, not print-shop typesetting.
"""
from __future__ import annotations

import html
import json
import re
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from .audit import _scenes


def compile_book(root: Path, book: str = "book-01") -> dict:
    """Collect accepted raw scenes in story order for export."""
    root = Path(root)
    scenes = [s for s in _scenes(root) if Path(s["path"]).parts[1] == book]
    chapters: dict[str, list] = {}
    for s in scenes:
        ch = s["coordinate"].split("/")[1]
        chapters.setdefault(ch, []).append(s)
    title = book.replace("-", " ").title()
    index = root / "books" / book / "index.md"
    if scenes and index.is_file():
        m = re.search(r"^#\s+(.+)", index.read_text(encoding="utf-8"), re.M)
        if m:
            title = m.group(1).strip()
    return {"title": title, "chapters": [
        {"id": ch, "scenes": [s["body"].strip() for s in chapters[ch]]}
        for ch in chapters],
        "words": sum(s["words"] for s in scenes)}


def _paragraphs(text):
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


def export_markdown(book: dict) -> str:
    """Write the compiled book as Markdown."""
    parts = [f"# {book['title']}\n"]
    for i, ch in enumerate(book["chapters"], 1):
        parts.append(f"\n## Chapter {i}\n")
        for scene in ch["scenes"]:
            parts.append("\n\n".join(_paragraphs(scene)) + "\n")
    return "\n".join(parts)


def export_epub(book: dict, out: Path) -> Path:
    """Write the compiled book as EPUB (stdlib zip/XML)."""
    items, spine, files = [], [], {}
    for i, ch in enumerate(book["chapters"], 1):
        paras = "".join(f"<p>{html.escape(p)}</p>"
                        for scene in ch["scenes"] for p in _paragraphs(scene))
        files[f"OEBPS/ch{i:02d}.xhtml"] = (
            '<?xml version="1.0" encoding="utf-8"?>'
            '<html xmlns="http://www.w3.org/1999/xhtml"><head>'
            f"<title>Chapter {i}</title></head><body>"
            f"<h1>Chapter {i}</h1>{paras}</body></html>")
        items.append(f'<item id="ch{i}" href="ch{i:02d}.xhtml" '
                     'media-type="application/xhtml+xml"/>')
        spine.append(f'<itemref idref="ch{i}"/>')
    opf = ('<?xml version="1.0" encoding="utf-8"?>'
           '<package xmlns="http://www.idpf.org/2007/opf" version="3.0" '
           'unique-identifier="bookid"><metadata '
           'xmlns:dc="http://purl.org/dc/elements/1.1/">'
           f"<dc:identifier id=\"bookid\">urn:plotloom:{escape(book['title'])}</dc:identifier>"
           f"<dc:title>{escape(book['title'])}</dc:title>"
           "<dc:language>en</dc:language></metadata>"
           f"<manifest>{''.join(items)}</manifest>"
           f"<spine>{''.join(spine)}</spine></package>")
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("mimetype", "application/epub+zip",
                   compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml",
                   '<?xml version="1.0"?><container version="1.0" '
                   'xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
                   "<rootfiles><rootfile full-path=\"OEBPS/content.opf\" "
                   'media-type="application/oebps-package+xml"/>'
                   "</rootfiles></container>")
        z.writestr("OEBPS/content.opf", opf)
        for name, content in files.items():
            z.writestr(name, content)
    return out


def export_docx(book: dict, out: Path) -> Path:
    """Write the compiled book as DOCX (stdlib zip/XML)."""
    def para(text, style=None):
        ppr = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ""
        return f"<w:p>{ppr}<w:r><w:t xml:space=\"preserve\">{escape(text)}</w:t></w:r></w:p>"

    body = [para(book["title"], "Title")]
    for i, ch in enumerate(book["chapters"], 1):
        body.append(para(f"Chapter {i}", "Heading1"))
        for scene in ch["scenes"]:
            body += [para(p) for p in _paragraphs(scene)]
    document = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<w:document xmlns:w="http://schemas.openxmlformats.org/'
                'wordprocessingml/2006/main"><w:body>'
                + "".join(body) + "</w:body></w:document>")
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("[Content_Types].xml",
                   '<?xml version="1.0"?><Types xmlns="http://schemas.'
                   'openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.'
                   'openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="xml" ContentType="application/xml"/>'
                   '<Override PartName="/word/document.xml" ContentType='
                   '"application/vnd.openxmlformats-officedocument.'
                   'wordprocessingml.document.main+xml"/></Types>')
        z.writestr("_rels/.rels",
                   '<?xml version="1.0"?><Relationships xmlns="http://schemas.'
                   'openxmlformats.org/package/2006/relationships">'
                   '<Relationship Id="rId1" Type="http://schemas.openxmlformats'
                   '.org/officeDocument/2006/relationships/officeDocument" '
                   'Target="word/document.xml"/></Relationships>')
        z.writestr("word/document.xml", document)
    return out


def export_pdf(book: dict, out: Path) -> Path:
    """Minimal multi-page text PDF (Helvetica, wrapped at 92 chars)."""
    lines = [book["title"], ""]
    for i, ch in enumerate(book["chapters"], 1):
        lines += [f"Chapter {i}", ""]
        for scene in ch["scenes"]:
            for p in _paragraphs(scene):
                text = p.replace("“", '"').replace("”", '"') \
                        .replace("’", "'").replace("—", "-")
                while len(text) > 92:
                    cut = text.rfind(" ", 0, 92)
                    if cut < 1:
                        lines.append(text[:92])
                        text = text[92:]
                        continue
                    lines.append(text[:cut])
                    text = text[cut + 1:]
                lines += [text, ""]
    pages = [lines[i:i + 46] for i in range(0, len(lines), 46)] or [[]]
    objects = []
    # 1 catalog, 2 pages, 3 font, then per page: page + content
    kids = " ".join(f"{4 + i * 2} 0 R" for i in range(len(pages)))
    objects.append("<< /Type /Catalog /Pages 2 0 R >>")
    objects.append(f"<< /Type /Pages /Kids [{kids}] /Count {len(pages)} >>")
    objects.append("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    for page in pages:
        content = ["BT /F1 11 Tf 56 760 Td 14 TL"]
        for line in page:
            safe = line.encode("latin-1", "replace").decode("latin-1") \
                       .replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            content.append(f"({safe}) Tj T*")
        content.append("ET")
        stream = "\n".join(content)
        objects.append("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
                       f"/Contents {len(objects) + 2} 0 R "
                       "/Resources << /Font << /F1 3 0 R >> >> >>")
        objects.append(f"<< /Length {len(stream)} >>\nstream\n{stream}\nendstream")
    pdf = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, obj in enumerate(objects, 1):
        offsets.append(len(pdf))
        pdf += f"{i} 0 obj\n{obj}\nendobj\n".encode("latin-1")
    xref = len(pdf)
    pdf += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode()
    for off in offsets:
        pdf += f"{off:010d} 00000 n \n".encode()
    pdf += (f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref}\n%%EOF\n").encode()
    out.write_bytes(bytes(pdf))
    return out


def export_webnovel(root: Path, book_id: str = "book-01") -> dict:
    """Package the selected book's raw chapters as upload source files."""
    root = Path(root)
    book = compile_book(root, book_id)
    if not book["chapters"]:
        return {"ok": False, "problems": ["no accepted scenes to export"]}
    out = root / "books" / book_id / "outputs" / "webnovel.zip"
    out.parent.mkdir(parents=True, exist_ok=True)
    chapters = []
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for number, chapter in enumerate(book["chapters"], 1):
            path = f"chapters/{number:04d}.md"
            prose = "\n\n* * *\n\n".join(chapter["scenes"]) + "\n"
            archive.writestr(path, prose)
            chapters.append({"number": number, "source": chapter["id"], "file": path})
        archive.writestr("manifest.json", json.dumps(
            {"title": book["title"], "book": book_id, "chapters": chapters},
            ensure_ascii=False, indent=2) + "\n")
    return {"ok": True, "title": book["title"], "words": book["words"],
            "chapters": len(chapters), "files": [str(out)]}


def export_all(root: Path, book_id: str = "book-01") -> dict:
    """Export Markdown, EPUB, DOCX, and PDF for a book."""
    root = Path(root)
    book = compile_book(root, book_id)
    if not book["chapters"]:
        return {"ok": False, "problems": ["no accepted scenes to export"]}
    out_dir = root / "books" / book_id / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", book["title"].lower()).strip("-")
    md = out_dir / f"{slug}.md"
    md.write_text(export_markdown(book), encoding="utf-8")
    files = [str(md),
             str(export_epub(book, out_dir / f"{slug}.epub")),
             str(export_docx(book, out_dir / f"{slug}.docx")),
             str(export_pdf(book, out_dir / f"{slug}.pdf"))]
    return {"ok": True, "title": book["title"], "words": book["words"],
            "chapters": len(book["chapters"]), "files": files}

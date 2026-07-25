#!/usr/bin/env python3
"""One-time utility to generate pld_compliance_policy.pdf from markdown (stdlib only)."""

from __future__ import annotations

import re
import zlib
from pathlib import Path


def strip_markdown(text: str) -> list[str]:
    """Convert markdown to plain text lines suitable for PDF rendering."""
    lines: list[str] = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line == "---":
            continue
        line = re.sub(r"^#+\s*", "", line)
        line = re.sub(r"\*\*(.*?)\*\*", r"\1", line)
        line = re.sub(r"\*(.*?)\*", r"\1", line)
        line = re.sub(r"\|", " ", line)
        line = re.sub(r"-{2,}", "", line)
        if line.startswith("|") or line.endswith("|"):
            continue
        lines.append(line)
    return lines


def wrap_line(line: str, width: int = 90) -> list[str]:
    if len(line) <= width:
        return [line]
    words = line.split()
    wrapped: list[str] = []
    current: list[str] = []
    length = 0
    for word in words:
        extra = len(word) + (1 if current else 0)
        if length + extra > width:
            wrapped.append(" ".join(current))
            current = [word]
            length = len(word)
        else:
            current.append(word)
            length += extra
    if current:
        wrapped.append(" ".join(current))
    return wrapped


def paginate(lines: list[str], lines_per_page: int = 45) -> list[list[str]]:
    pages: list[list[str]] = []
    current: list[str] = []
    for line in lines:
        wrapped = wrap_line(line)
        for wline in wrapped:
            if len(current) >= lines_per_page:
                pages.append(current)
                current = []
            current.append(wline)
    if current:
        pages.append(current)
    return pages


def pdf_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def build_pdf(pages: list[list[str]]) -> bytes:
    objects: list[bytes] = []

    def add_obj(content: str) -> int:
        objects.append(content.encode("latin-1", errors="replace"))
        return len(objects)

    font_id = add_obj("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")

    page_ids: list[int] = []
    content_ids: list[int] = []

    for page_lines in pages:
        y_start = 800
        leading = 14
        text_ops = ["BT", "/F1 10 Tf", f"50 {y_start} Td"]
        for idx, line in enumerate(page_lines):
            if idx > 0:
                text_ops.append(f"0 -{leading} Td")
            text_ops.append(f"({pdf_escape(line)}) Tj")
        text_ops.append("ET")
        stream = "\n".join(text_ops).encode("latin-1", errors="replace")
        compressed = zlib.compress(stream)
        content = (
            f"<< /Length {len(compressed)} /Filter /FlateDecode >>\nstream\n".encode()
            + compressed
            + b"\nendstream"
        )
        content_ids.append(add_obj(content.decode("latin-1", errors="replace")))
        page = (
            f"<< /Type /Page /Parent 0 0 R /MediaBox [0 0 612 842] "
            f"/Resources << /Font << /F1 {font_id} 0 R >> >> "
            f"/Contents {content_ids[-1]} 0 R >>"
        )
        page_ids.append(add_obj(page))

    kids = " ".join(f"{pid} 0 R" for pid in page_ids)
    pages_id = add_obj(f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>")

    for i, pid in enumerate(page_ids):
        old = objects[pid - 1].decode("latin-1", errors="replace")
        objects[pid - 1] = old.replace("/Parent 0 0 R", f"/Parent {pages_id} 0 R").encode(
            "latin-1", errors="replace"
        )

    catalog_id = add_obj(f"<< /Type /Catalog /Pages {pages_id} 0 R >>")

    output = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for i, obj in enumerate(objects, start=1):
        offsets.append(len(output))
        output.extend(f"{i} 0 obj\n".encode())
        output.extend(obj)
        output.extend(b"\nendobj\n")

    xref_pos = len(output)
    output.extend(f"xref\n0 {len(objects) + 1}\n".encode())
    output.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        output.extend(f"{off:010d} 00000 n \n".encode())
    output.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root {catalog_id} 0 R >>\n".encode()
    )
    output.extend(f"startxref\n{xref_pos}\n%%EOF\n".encode())
    return bytes(output)


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    md_path = root / "data" / "raw" / "pld_compliance_policy.md"
    pdf_path = root / "data" / "raw" / "pld_compliance_policy.pdf"
    text = md_path.read_text(encoding="utf-8")
    lines = strip_markdown(text)
    pages = paginate(lines)
    pdf_bytes = build_pdf(pages)
    pdf_path.write_bytes(pdf_bytes)
    print(f"Generated {pdf_path} ({len(pages)} pages, {len(pdf_bytes)} bytes)")


if __name__ == "__main__":
    main()

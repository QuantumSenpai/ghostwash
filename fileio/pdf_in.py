import io
import os
import re
import shutil
import subprocess

import pdfplumber

from .base import Doc

_END = (".", "!", "?", ":", '"', "”")
_HYPHEN = re.compile(r"(?<=[a-z])-$")


def _join(lines):
    out = []
    for line in lines:
        if out and _HYPHEN.search(out[-1]) and line[:1].islower():
            out[-1] = out[-1][:-1] + line
        else:
            out.append(line)
    return " ".join(out)


def _paragraphs(lines):
    if not lines:
        return []
    width = max(map(len, lines))
    out, buf = [], []
    for i, line in enumerate(lines):
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        if len(line) < width * 0.5 and not line.endswith(_END) and nxt[:1].isupper():
            if buf:
                out.append(_join(buf))
                buf = []
            out.append(line)
            continue
        buf.append(line)
        if len(line) < width * 0.7 and line.endswith(_END):
            out.append(_join(buf))
            buf = []
    if buf:
        out.append(_join(buf))
    return out


def _read_scan(page, ocr):
    resolution = min(210, 2600 * 72 / max(page.width, page.height))
    with io.BytesIO() as image:
        page.to_image(resolution=resolution).original.save(image, format="PNG")
        return subprocess.run(
            [ocr, "stdin", "stdout", "-l", os.environ.get("GHOSTWASH_OCR_LANGUAGE", "eng")],
            input=image.getvalue(), capture_output=True, timeout=35, check=True,
        ).stdout.decode("utf-8", errors="replace")


def read(path):
    units, locations, ocr_pages, unreadable_pages = [], [], [], []
    ocr = shutil.which("tesseract")
    with pdfplumber.open(path) as pdf:
        for number, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""
            if not text.strip() and page.images:
                if ocr:
                    try:
                        text = _read_scan(page, ocr)
                    except (OSError, ValueError, subprocess.SubprocessError):
                        pass
                (ocr_pages if text.strip() else unreadable_pages).append(number)
            lines = [line.strip() for line in text.splitlines() if line.strip()]
            paragraphs = _paragraphs(lines)
            units.extend(paragraphs)
            locations.extend([f"Page {number}"] * len(paragraphs))
    skip = {i for i, u in enumerate(units) if not u.endswith(_END) and len(u) < 80}
    return Doc(units, "pdf", skip, {"locations": locations, "ocr_pages": ocr_pages, "unreadable_pages": unreadable_pages})

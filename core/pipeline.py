import re
from pathlib import Path

from fileio.base import load, output_suffix, save
from fileio.txt_md import parse, render

from .clean import clean, count_invisible
from .detect import detect, needs_rewrite, score
from .diff import diff
from .media import inspect_pixels
from .protect import protect, restore
from .provenance import MEDIA_FORMATS, inspect_credentials
from .rules.apply import apply_rules
from .text_model import inspect_writing

_GENERATOR_COMMENT = re.compile(
    r"(?:this (?:file|code) (?:was )?)?(?:generated|written|created) (?:by|with) "
    r"(?:chatgpt|github copilot|openai|claude(?: ai)?|google gemini|gemini|an? ai(?: assistant)?)[.!]?",
    re.IGNORECASE,
)
_SELF_ATTRIBUTION = re.compile(
    r"\bas an (?:ai(?: language model| assistant)?|language model)\b|"
    r"\b(?:generated|written|created) (?:by|with) (?:chatgpt|github copilot|openai|claude|gemini|an ai)\b",
    re.IGNORECASE,
)


def _rules(text):
    prot, store = protect(text)
    return restore(apply_rules(clean(prot)), store)


def process_units(units, skip, rewriter=None, on_progress=None):
    out = []
    total = len(units) or 1
    for i, u in enumerate(units):
        if i in skip or not u.strip():
            out.append(u)
        else:
            t = _rules(u)
            if rewriter and (getattr(rewriter, "scope", "flagged") == "all" or needs_rewrite(t)):
                t = rewriter(t)
            out.append(t)
        if on_progress:
            on_progress((i + 1) / total)
    return out


def _flags(flags, top=30):
    agg = {}
    for f in flags:
        k = f.text.lower()
        e = agg.setdefault(k, {"text": k, "weight": f.weight, "count": 0})
        e["count"] += 1
    return sorted(agg.values(), key=lambda e: -e["weight"] * e["count"])[:top]


def _same(a, b):
    return a.strip() == b.strip()


def _analyze(units):
    text = "\n\n".join(units)
    flags = detect(text)
    return {
        "style_score": score(text, flags),
        "style_flags": _flags(flags),
        "invisible_count": count_invisible(text),
        "self_attributions": [
            {"unit": i, "phrase": match[0]}
            for i, unit in enumerate(units) if (match := _SELF_ATTRIBUTION.search(unit))
        ][:30],
    }


def _report(old, new):
    before, after = _analyze(old), _analyze(new)
    return {
        "invisible_removed": sum(
            max(0, count_invisible(a) - count_invisible(b)) for a, b in zip(old, new) if a != b
        ),
        "score_before": before["style_score"],
        "score_after": after["style_score"],
        "units_changed": sum(not _same(a, b) for a, b in zip(old, new)),
        "flags": {"before": before["style_flags"], "after": after["style_flags"]},
        "analysis": {"before": before, "after": after},
        "changes": [
            {"unit": i, "ops": diff(a, b)}
            for i, (a, b) in enumerate(zip(old, new))
            if not _same(a, b)
        ],
    }


def inspect_file(src):
    src = Path(src)
    ext = src.suffix.lower()
    if ext in MEDIA_FORMATS:
        kind = MEDIA_FORMATS[ext]
        return {"format": kind, "c2pa": inspect_credentials(src), "model_signal": inspect_pixels(src, kind == "video")}
    doc = load(src)
    report = {
        "format": doc.kind,
        "text_status": "available" if any(u.strip() for u in doc.units) else "no_readable_text",
        "analysis": _analyze(doc.units),
    }
    if ext in {".pdf", ".pdfx", ".docx", ".xlsx"}:
        report["c2pa"] = inspect_credentials(src)
    if doc.kind == "pdf":
        report["pdf_pages"] = {key: doc.meta[key] for key in ("ocr_pages", "unreadable_pages")}
    if doc.kind not in {"python", "code"} and report["text_status"] == "available":
        report["writing_model"] = inspect_writing([unit for index, unit in enumerate(doc.units) if index not in doc.skip])
    return report


def inspect_text(text):
    doc = parse(text)
    prose = [unit for index, unit in enumerate(doc.units) if index not in doc.skip]
    return {"format": "text", "text_status": "available", "analysis": _analyze(doc.units), "writing_model": inspect_writing(prose)}


def run(src, dst=None, rewriter=None, on_progress=None):
    src = Path(src)
    doc = load(src)
    is_code = doc.kind in {"python", "code"}
    if is_code and rewriter is not None:
        raise ValueError("source code comments use rules mode")
    if doc.kind not in {"python", "code", "xlsx"} and not any(u.strip() for u in doc.units):
        if doc.meta.get("unreadable_pages"):
            raise ValueError("no readable text found on scanned PDF pages; verify the Tesseract installation and language data")
        raise ValueError("no readable text found")
    if doc.meta.get("unreadable_pages"):
        raise ValueError("some scanned pages could not be read; check OCR before rewriting the PDF")
    dst = Path(dst) if dst else src.with_name(f"{src.stem}.human{output_suffix(src)}")
    new = process_units(doc.units, doc.skip, rewriter, on_progress)
    if is_code:
        new = ["" if _GENERATOR_COMMENT.fullmatch(unit.strip()) else unit for unit in new]
    result = _report(doc.units, new)
    save(doc, new, dst)
    if locations := doc.meta.get("locations"):
        for change in result["changes"]:
            change["location"] = locations[change["unit"]]
    return {"out": str(dst), **result}


def run_text(text, rewriter=None, on_progress=None):
    doc = parse(text)
    new = process_units(doc.units, doc.skip, rewriter, on_progress)
    return {"text": render(doc, new), **_report(doc.units, new)}

from dataclasses import dataclass, field
from pathlib import Path

CODE_EXTS = {".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".go", ".rs", ".c", ".h", ".cpp", ".cs", ".rb", ".sh", ".swift", ".kt", ".php"}


def output_suffix(path):
    suffix = Path(path).suffix.lower()
    return ".pdf" if suffix == ".pdfx" else suffix


@dataclass(slots=True)
class Doc:
    units: list
    kind: str
    skip: set = field(default_factory=set)
    meta: dict = field(default_factory=dict)


def load(path):
    path = Path(path)
    ext = path.suffix.lower()
    if ext in (".txt", ".md", ".markdown"):
        from . import txt_md as m
    elif ext == ".py":
        from . import python_io as m
    elif ext in CODE_EXTS:
        from . import code_io as m
    elif ext == ".docx":
        from . import docx_io as m
    elif ext == ".xlsx":
        from . import xlsx_io as m
    elif ext in {".pdf", ".pdfx"}:
        from . import pdf_in as m
    else:
        raise ValueError(f"unsupported file type: {ext}")
    doc = m.read(path)
    doc.meta["src"] = str(path)
    return doc


def save(doc, units, out):
    out = Path(out)
    ext = out.suffix.lower()
    if doc.kind == "xlsx" or ext == ".xlsx":
        if doc.kind != "xlsx" or ext != ".xlsx":
            raise ValueError("Excel workbooks must be saved as .xlsx")
        from .xlsx_io import write

        write(doc, units, out)
        return out
    if doc.kind in {"python", "code"}:
        if doc.kind == "python":
            from .python_io import render
        else:
            from .code_io import render

        source = render(doc, units)
        if ext in (Path(doc.meta["src"]).suffix.lower(), ".txt"):
            out.write_bytes(source.encode(doc.meta["encoding"] if ext != ".txt" else "utf-8"))
            return out
        if ext in CODE_EXTS:
            raise ValueError("source code cannot be exported to a different language")
        doc, units = Doc([source], "txt"), [source]
    elif ext in CODE_EXTS:
        raise ValueError("source code output requires source code input")
    if ext == ".pdf":
        from .pdf_out import write
    elif ext == ".docx" and doc.kind == "docx":
        from .docx_io import write
    elif ext == ".docx":
        from .docx_io import write_new as write
    else:
        from .txt_md import write
    write(doc, units, out)
    return out
